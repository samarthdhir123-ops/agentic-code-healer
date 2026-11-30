# Agentic Code Healer 🩺

An experimental Python coding assistant with a browser interface. Describe a function, provide tests, and the LangGraph workflow generates code, runs the tests, then asks the model to revise failures.

## Run the web interface

Requirements: Python 3.10+ and an OpenAI API key.

```bash
git clone https://github.com/samarthdhir123-ops/agentic-code-healer.git
cd agentic-code-healer
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` and copy the template with `Copy-Item .env.example .env`.

Open `.env` and replace the placeholder with your own API key, then start the app:

```bash
python -m streamlit run web_app.py
```

Streamlit opens the interface in your browser, usually at `http://localhost:8501`. Edit the task, function signature, tests, and maximum attempts on the page. The original terminal demo still runs with `python agentic_healer.py`.

## How it works

The app sends your task and function signature to `gpt-4o-mini`, runs the generated Python against your assertions, and uses failures as feedback for up to five attempts. The result page shows the latest code and test output.

## Safety and privacy

- Your task and tests are sent to OpenAI; API usage may incur charges.
- Your API key stays in the local `.env` file, which is ignored by Git. During generated-code execution, the app temporarily removes `OPENAI_API_KEY` from the child process environment.
- Generated Python still runs on your computer and may access other files or network resources available to your account. This is not a secure sandbox. Use trusted, non-sensitive tasks and review the code before using it.
