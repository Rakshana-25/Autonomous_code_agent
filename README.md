# 🤖 Autonomous Code Execution AI Agent

An autonomous Python coding assistant built with "LangGraph", "Google Gemini", and "Streamlit". Instead of just generating code snippets, this agent writes, executes, verifies, and self-corrects Python scripts in real time before returning the verified output.

## ✨ Features
- Autonomous Execution: Uses a custom Python execution tool (`subprocess`) to run generated scripts automatically.
- Self-Correction Loop (ReAct): If a script throws a runtime or syntax error, the agent reads the `stderr` traceback, fixes the code, and re-runs it.
- Interactive Web UI: Clean ChatGPT-style interface built with Streamlit, including a live status tracker showing the exact executed script.

## 🛠️ Tech Stack
- Orchestration: LangGraph / LangChain
- LLM: Google Gemini (`gemini-3.5-flash-lite`)
- Frontend: Streamlit
- Language: Python 3.12+

## 🚀 Setup & Installation

1. Clone the repository:
   ```bash
   git clone [https://github.com/](https://github.com/)<your-username>/autonomous-code-agent.git
   cd autonomous-code-agent