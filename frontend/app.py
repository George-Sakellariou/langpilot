import streamlit as st
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

st.set_page_config(
    page_title="WorkFlow Copilot", 
    page_icon="🤖",
    layout="wide"
)

# Main header
st.title("🤖 WorkFlow Copilot MVP")
st.markdown("*Multi-agent system for daily digital workflow automation*")

# Sidebar navigation
st.sidebar.title("🧭 Navigation")
page = st.sidebar.selectbox(
    "Choose Agent", 
    ["🏠 Dashboard", "📧 Email Assistant", "📅 Calendar Assistant", "📋 Task Manager", "📄 Document Assistant"]
)

# Check backend status
try:
    backend_url = f"http://localhost:{os.getenv('BACKEND_PORT', 8000)}"
    response = requests.get(f"{backend_url}/health", timeout=5)
    if response.status_code == 200:
        st.sidebar.success("✅ Backend Connected")
    else:
        st.sidebar.error("❌ Backend Error")
except:
    st.sidebar.error("❌ Backend Offline")

# Check LangFlow status
try:
    langflow_url = f"http://localhost:{os.getenv('LANGFLOW_PORT', 7860)}"
    response = requests.get(f"{langflow_url}/api/v1/monitor/health", timeout=5)
    if response.status_code == 200:
        st.sidebar.success("✅ LangFlow Connected")
    else:
        st.sidebar.error("❌ LangFlow Error")
except:
    st.sidebar.error("❌ LangFlow Offline")

# Dashboard page
if page == "🏠 Dashboard":
    st.header("📊 System Dashboard")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("📧 Unread Emails", "0", "No new emails")
    
    with col2:
        st.metric("📅 Today's Meetings", "0", "No meetings scheduled")
    
    with col3:
        st.metric("📋 Pending Tasks", "0", "All caught up!")
    
    st.subheader("🚀 Quick Actions")
    if st.button("🔄 Refresh All Agents"):
        st.success("All agents refreshed!")

# Email Assistant page
elif page == "📧 Email Assistant":
    st.header("📧 Email Assistant")
    st.info("Connect your Gmail account to get started")
    
    if st.button("🔗 Connect Gmail"):
        st.warning("Gmail integration coming soon!")

# Calendar Assistant page
elif page == "📅 Calendar Assistant":
    st.header("📅 Calendar Assistant")
    st.info("Connect your Google Calendar to get started")
    
    if st.button("🔗 Connect Calendar"):
        st.warning("Calendar integration coming soon!")

# Task Manager page
elif page == "📋 Task Manager":
    st.header("📋 Task Manager")
    
    task_input = st.text_area("📝 Describe your task:", placeholder="Plan marketing campaign for Q2...")
    
    if st.button("🤖 Break Down Task"):
        if task_input:
            st.success("Task breakdown coming soon!")
        else:
            st.error("Please enter a task description")

# Document Assistant page
elif page == "📄 Document Assistant":
    st.header("📄 Document Assistant")
    
    uploaded_file = st.file_uploader("📎 Upload Document", type=['pdf', 'txt', 'docx'])
    
    if uploaded_file:
        st.success(f"File uploaded: {uploaded_file.name}")
        
        question = st.text_input("❓ Ask a question about your document:")
        
        if st.button("🔍 Get Answer"):
            st.warning("Document Q&A coming soon!")

# Chat interface at bottom
st.divider()
st.subheader("💬 Chat with All Agents")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask any agent a question..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.chat_message("assistant"):
        response = "I'm ready to help! Agent integrations coming soon."
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})