import os
import re
import sys
import tempfile
import subprocess
from typing import TypedDict, Optional, Tuple
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

load_dotenv()
console = Console()

# 1. State Definition
class AgentState(TypedDict):
    task: str
    signature: str
    tests: str
    current_code: Optional[str]
    error: Optional[str]
    iteration: int
    max_iterations: int
    is_success: bool

# 2. Execution Sandbox
def execute_code_safely(code: str, test_code: str, timeout: int = 5) -> Tuple[bool, str]:
    full_script = f"{code}\n\n# --- Test Cases ---\n{test_code}"
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as temp_file:
        temp_file.write(full_script)
        temp_file_path = temp_file.name

    try:
        result = subprocess.run([sys.executable, temp_file_path], capture_output=True, text=True, timeout=timeout)
        if result.returncode == 0:
            return True, "All tests passed successfully!"
        return False, result.stderr
    except subprocess.TimeoutExpired:
        return False, f"Execution timed out after {timeout} seconds."
    except Exception as e:
        return False, str(e)

# 3. Prompts & LLM Setup
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.0)

CODER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You are an expert Python engineer. Return ONLY executable Python code inside a single ```python block."),
    ("user", "Task:\n{task}\n\nSignature:\n{signature}")
])

REFLECTOR_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You are an AI code reviewer. Fix the failing code using the traceback. Return ONLY code inside ```python block."),
    ("user", "Task:\n{task}\n\nFailing Code:\n{code}\n\nError:\n{error}\n\nProvide fixed code:")
])

def extract_code(text: str) -> str:
    match = re.search(r"```python(.*?)```", text, re.DOTALL)
    return match.group(1).strip() if match else text.strip()

# 4. Graph Nodes
def generate_code_node(state: AgentState):
    resp = (CODER_PROMPT | llm).invoke({"task": state["task"], "signature": state["signature"]})
    return {"current_code": extract_code(resp.content), "iteration": 1}

def execute_test_node(state: AgentState):
    success, output = execute_code_safely(state["current_code"], state["tests"])
    return {"is_success": success, "error": None if success else output}

def reflect_and_fix_node(state: AgentState):
    resp = (REFLECTOR_PROMPT | llm).invoke({
        "task": state["task"],
        "code": state["current_code"],
        "error": state["error"]
    })
    return {"current_code": extract_code(resp.content), "iteration": state["iteration"] + 1}

def should_continue(state: AgentState):
    if state["is_success"] or state["iteration"] >= state["max_iterations"]:
        return "end"
    return "reflect"

# 5. Build Graph
builder = StateGraph(AgentState)
builder.add_node("generator", generate_code_node)
builder.add_node("sandbox", execute_test_node)
builder.add_node("reflect", reflect_and_fix_node)

builder.set_entry_point("generator")
builder.add_edge("generator", "sandbox")
builder.add_conditional_edges("sandbox", should_continue, {"end": END, "reflect": "reflect"})
builder.add_edge("reflect", "sandbox")

workflow = builder.compile()

# 6. Main Runner
if __name__ == "__main__":
    console.print(Panel("[bold green]Agentic Self-Healing Code Assistant (LangGraph)[/bold green]", expand=False))
    
    problem = {
        "task": "Merge overlapping intervals.",
        "signature": "def merge(intervals: list[list[int]]) -> list[list[int]]:",
        "tests": """assert merge([[1,3],[2,6],[8,10],[15,18]]) == [[1,6],[8,10],[15,18]]
assert merge([[1,4],[4,5]]) == [[1,5]]
assert merge([]) == []
assert merge([[1,4],[0,4]]) == [[0,4]]
print('Tests Verified!')"""
    }

    state = {
        "task": problem["task"], "signature": problem["signature"], "tests": problem["tests"],
        "current_code": None, "error": None, "iteration": 0, "max_iterations": 3, "is_success": False
    }

    final_result = workflow.invoke(state)
    console.print(Panel(Syntax(final_result["current_code"], "python", theme="monokai", line_numbers=True), title="Final Verified Code"))
