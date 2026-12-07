import os
import subprocess
import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from langchain.agents import create_agent

# 1. Load API key from .env
load_dotenv()

# Page configuration
st.set_page_config(page_title="Autonomous Code Agent", page_icon="🤖", layout="centered")
st.title("🤖 Autonomous Code Execution Agent")
st.caption("Powered by LangGraph & Gemini 3.5 — Ask for any Python task, I'll write, run & verify it!")

# 2. Define the Code Execution Tool
@tool
def execute_python_code(code: str) -> str:
    """
    Executes a given Python script and returns the standard output or error message.
    Always include print() statements in the code so the output can be captured.
    """
    try:
        with open("temp_script.py", "w", encoding="utf-8") as f:
            f.write(code)
        
        result = subprocess.run(
            ["python", "temp_script.py"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            return f"Execution Success! Output:\n{result.stdout}"
        else:
            return f"Execution Error:\n{result.stderr}"
            
    except Exception as e:
        return f"System Error: {str(e)}"

# 3. Initialize Agent (Cached so it doesn't reload on every message)
@st.cache_resource
def get_agent():
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
    system_prompt = """
    You are an autonomous Python coding assistant. 
    When the user asks for code or a program:
    1. Write clean, complete Python code with hardcoded test inputs and print() statements.
    2. ALWAYS run the code using the 'execute_python_code' tool to verify it works.
    3. If there is an error, fix the code and run it again.
    4. Finally, present the verified code and the actual execution output clearly to the user.
    """
    return create_agent(llm, [execute_python_code], system_prompt=system_prompt)

agent_executor = get_agent()

# Helper function to extract clean text from Gemini 3.5 response
def extract_text(content):
    if isinstance(content, list):
        return "\n".join(
            block["text"] for block in content 
            if isinstance(block, dict) and block.get("type") == "text"
        )
    return str(content)

# 4. Sidebar Controls
with st.sidebar:
    st.header("⚙️ Controls")
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.markdown("---")
    st.markdown("**Try these prompts:**")
    st.markdown("- *Check if 'racecar' is a palindrome*")
    st.markdown("- *Generate first 15 prime numbers*")
    st.markdown("- *Create a dictionary of 5 fruits with prices and find the costliest one*")

# 5. Initialize Chat History in Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 6. Chat Input Box (Bottom of the screen)
if prompt := st.chat_input("Enna code ezhudhi run pannanum? (e.g., Armstrong number check)"):
    # User message-a UI-la kaati save panrom
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Assistant response
    with st.chat_message("assistant"):
        with st.status("🧠 Thinking, writing code & executing...", expanded=True) as status:
            response = agent_executor.invoke({"messages": [("user", prompt)]})
            
            # Background-la execute aana code-ayum status box ulla kaatrom
            if os.path.exists("temp_script.py"):
                with open("temp_script.py", "r", encoding="utf-8") as f:
                    executed_code = f.read()
                st.write("Executed Python Script (`temp_script.py`):")
                st.code(executed_code, language="python")
                
            status.update(label="✅ Code Verified & Executed!", state="complete", expanded=False)

        final_reply = extract_text(response["messages"][-1].content)
        st.markdown(final_reply)

    # Save assistant message to history
    st.session_state.messages.append({"role": "assistant", "content": final_reply})