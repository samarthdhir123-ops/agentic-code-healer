# Agentic Code Healer: Self-Correcting LLM Architecture

An autonomous multi-agent system built using **LangGraph** that generates Python code, executes deterministic unit tests in an isolated sandbox, and self-corrects using reflection loops upon failures.

## 🚀 Key Features
- **Cyclic LangGraph Architecture:** State machine controlling Generator, Sandbox, and Reflector loops.
- **Isolated Execution Sandbox:** Executes untrusted generated code safely via subprocesses with timeouts.
- **Autonomous Self-Reflection:** Parses error tracebacks to iteratively fix edge-cases and logical bugs.

## 🛠️ Tech Stack
- LangGraph & LangChain
- OpenAI API (or local models via vLLM/Ollama)
- Python 3.10+

## 📦 Setup & Run
1. Install dependencies:
```bash
pip install -r requirements.txt
```
2. Set API key:
```bash
export OPENAI_API_KEY="your-key-here"
```
3. Run the Agent:
```bash
python agentic_healer.py
```


5. Upar **`Commit changes...`** button par click kar dein
Ab Project 1 aur Project 2 dono ki README complete, visually clean aur ready ho gayi hain! 🚀
