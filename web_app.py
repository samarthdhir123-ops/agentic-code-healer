import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
from agentic_healer import workflow

st.set_page_config(page_title="Code Healer", page_icon="🩺", layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
.stApp{background:radial-gradient(ellipse at 70% 0%,#183848 0,transparent 42%),#08131d;color:#edf5ee}.block-container{max-width:1180px;padding-top:2rem}h1,h2,h3,p,label{font-family:Manrope,sans-serif}.hero{padding:1rem 0 1.5rem;border-bottom:1px solid #263b43;margin-bottom:1.5rem}.eyebrow{font:11px 'DM Mono',monospace;color:#a3bab2;letter-spacing:.16em;text-transform:uppercase}.hero h1{font-size:clamp(2.5rem,5vw,4.5rem);letter-spacing:-.065em;margin:.55rem 0 .35rem;color:#edf5ee}.hero h1 span{color:#c4f36a}.hero p,.note{color:#9bb0b0}.note{font-size:.83rem;line-height:1.5}[data-testid=stSidebar]{background:#0b1922;border-right:1px solid #263b43}.stButton button[kind=primary]{background:linear-gradient(100deg,#51dfba,#c4f36a);border:0;color:#07111b;font-weight:800}.stButton button[kind=primary]:hover{border:0;color:#07111b;filter:brightness(1.06)}code,pre{font-family:'DM Mono',monospace!important}
</style><div class="hero"><div class="eyebrow">LangGraph · Python · self-correcting code</div><h1>Code <span>Healer.</span></h1><p>Describe a function, add tests, and let the agent draft and refine an implementation.</p></div>""",unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### Run settings")
    max_iterations=st.slider("Maximum attempts",1,5,3)
    st.caption("Model: gpt-4o-mini")
    st.divider()
    st.markdown("<div class='note'>Your prompt is sent to OpenAI. Generated code runs on this computer; this demo is not a secure sandbox.</div>",unsafe_allow_html=True)

left,right=st.columns(2,gap="large")
with left:
    st.markdown("### 01 · Describe the function")
    task=st.text_area("What should the code do?",value="Merge overlapping intervals. Treat intervals that touch as overlapping.",height=125)
    signature=st.text_input("Python function signature",value="def merge(intervals: list[list[int]]) -> list[list[int]]:")
with right:
    st.markdown("### 02 · Add your checks")
    tests=st.text_area("Python assertions",value="""assert merge([[1,3],[2,6],[8,10],[15,18]]) == [[1,6],[8,10],[15,18]]
assert merge([[1,4],[4,5]]) == [[1,5]]
assert merge([]) == []
assert merge([[1,4],[0,4]]) == [[0,4]]
print('Examples passed')""",height=220)

if st.button("Generate & test code  →",type="primary",use_container_width=True):
    if not task.strip() or not signature.strip() or not tests.strip():
        st.error("Fill in the task, function signature, and tests.")
    elif not os.getenv("OPENAI_API_KEY"):
        st.error("Add OPENAI_API_KEY to your local .env file, then restart the app.")
    else:
        state={"task":task,"signature":signature,"tests":tests,"current_code":None,"error":None,"iteration":0,"max_iterations":max_iterations,"is_success":False}
        try:
            api_key=os.environ.pop("OPENAI_API_KEY",None)
            try:
                with st.spinner("Generating code and checking your examples…"):
                    result=workflow.invoke(state)
            finally:
                if api_key is not None:
                    os.environ["OPENAI_API_KEY"]=api_key
            st.markdown("### 03 · Agent result")
            if result["is_success"]:
                st.success(f"All tests passed · {result['iteration']} attempt(s)")
            else:
                st.warning(f"The agent reached {result['iteration']} attempt(s); some tests still fail.")
            st.code(result["current_code"] or "No code was returned.",language="python",line_numbers=True)
            if result["error"]:
                with st.expander("Last test output"):
                    st.code(result["error"],language="text")
        except Exception as exc:
            st.error(f"The run could not finish: {exc}")

st.markdown("<p class='note'>Review generated code before using it. The timeout does not isolate filesystem or network access.</p>",unsafe_allow_html=True)
