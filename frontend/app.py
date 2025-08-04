import streamlit as st
import requests
import os
from dotenv import load_dotenv
import json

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

# Backend connection check
backend_url = f"http://localhost:{os.getenv('BACKEND_PORT', 8000)}"

try:
    response = requests.get(f"{backend_url}/health", timeout=5)
    if response.status_code == 200:
        st.sidebar.success("✅ Backend Connected")
    else:
        st.sidebar.error("❌ Backend Error")
except:
    st.sidebar.error("❌ Backend Offline")
    st.error("⚠️ Backend is not running. Please start it with: `uvicorn backend.main:app --reload --port 8000`")

# Dashboard page
if page == "🏠 Dashboard":
    st.header("📊 System Dashboard")
    
    col1, col2, col3 = st.columns(3)
    
    # Try to get real data from backend
    try:
        email_response = requests.get(f"{backend_url}/agent/email/unread", timeout=10)
        if email_response.status_code == 200:
            email_data = email_response.json()
            email_count = email_data.get('count', 0)
            
            # Calculate metrics
            urgent_count = sum(1 for email in email_data.get('emails', []) if email.get('classification') == 'urgent')
            
            with col1:
                st.metric("📧 Unread Emails", email_count, f"{urgent_count} urgent")
        else:
            with col1:
                st.metric("📧 Unread Emails", "Error", "Check backend")
    except:
        with col1:
            st.metric("📧 Unread Emails", "N/A", "Backend offline")
    
    with col2:
        st.metric("📅 Today's Meetings", "0", "Coming soon")
    
    with col3:
        st.metric("📋 Pending Tasks", "0", "Coming soon")
    
    st.subheader("🚀 Quick Actions")
    if st.button("🔄 Refresh All Agents"):
        st.rerun()

# Email Assistant page
elif page == "📧 Email Assistant":
    st.header("📧 Email Assistant")
    st.markdown("*Powered by LangChain + OpenAI*")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📥 Unread Emails")
        
        if st.button("🔄 Refresh Emails", type="primary"):
            with st.spinner("Processing emails with AI..."):
                try:
                    response = requests.get(f"{backend_url}/agent/email/unread", timeout=30)
                    if response.status_code == 200:
                        data = response.json()
                        st.success(f"✅ Processed {data['count']} emails")
                        
                        for email in data['emails']:
                            with st.expander(f"📧 {email['sender']} - {email['subject']}", expanded=False):
                                
                                # Classification badge
                                classification = email['classification']
                                confidence = email['confidence']
                                
                                if classification == 'urgent':
                                    st.error(f"🚨 {classification.upper()} (confidence: {confidence:.1f})")
                                elif classification == 'important':
                                    st.warning(f"⚠️ {classification.upper()} (confidence: {confidence:.1f})")
                                else:
                                    st.info(f"ℹ️ {classification.upper()} (confidence: {confidence:.1f})")
                                
                                # Summary
                                st.markdown(f"**📝 AI Summary:**")
                                st.write(email['summary'])
                                
                                # Response options
                                st.markdown(f"**💬 Suggested Responses:**")
                                for i, response in enumerate(email['responses'], 1):
                                    st.write(f"{i}. {response}")
                                
                                # Generate new response button
                                if st.button(f"🔄 Generate New Responses", key=f"regen_{email['id']}"):
                                    with st.spinner("Generating new responses..."):
                                        try:
                                            resp_response = requests.post(f"{backend_url}/agent/email/respond/{email['id']}")
                                            if resp_response.status_code == 200:
                                                new_data = resp_response.json()
                                                st.success("✅ New responses generated!")
                                                for j, resp in enumerate(new_data['responses'], 1):
                                                    st.write(f"{j}. {resp}")
                                        except Exception as e:
                                            st.error(f"❌ Error: {e}")
                    else:
                        st.error(f"❌ Error: {response.status_code}")
                except Exception as e:
                    st.error(f"❌ Connection error: {e}")
    
    with col2:
        st.subheader("🔍 Email Search")
        search_query = st.text_input("Search past emails...", placeholder="project deadline")
        
        if st.button("🔍 Search") and search_query:
            with st.spinner("Searching..."):
                try:
                    response = requests.get(f"{backend_url}/agent/email/search", params={"q": search_query})
                    if response.status_code == 200:
                        data = response.json()
                        st.success(f"Found {data['count']} results")
                        
                        for result in data['results']:
                            st.markdown(f"**{result['subject']}**")
                            st.write(f"From: {result['sender']}")
                            st.write(f"Summary: {result['summary']}")
                            st.divider()
                except Exception as e:
                    st.error(f"❌ Search error: {e}")

# Calendar Assistant page
elif page == "📅 Calendar Assistant":
    st.header("📅 Calendar Assistant")
    st.info("🚧 Calendar agent coming next!")
    
    if st.button("🔗 Connect Calendar"):
        st.warning("Google Calendar integration in development")

# Task Manager page
elif page == "📋 Task Manager":
    st.header("📋 Task Manager")
    st.info("🚧 Task agent coming next!")
    
    task_input = st.text_area("📝 Describe your task:", placeholder="Plan marketing campaign for Q2...")
    
    if st.button("🤖 Break Down Task"):
        if task_input:
            st.warning("Task breakdown agent in development")
        else:
            st.error("Please enter a task description")

# Document Assistant page
elif page == "📄 Document Assistant":
    st.header("📄 Document Assistant")
    st.info("🚧 Document agent coming next!")
    
    uploaded_file = st.file_uploader("📎 Upload Document", type=['pdf', 'txt', 'docx'])
    
    if uploaded_file:
        st.success(f"File uploaded: {uploaded_file.name}")
        
        question = st.text_input("❓ Ask a question about your document:")
        
        if st.button("🔍 Get Answer"):
            st.warning("Document Q&A agent in development")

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
        if "email" in prompt.lower():
            response = "📧 Email agent is ready! Try the Email Assistant page to see AI-powered email processing."
        else:
            response = "🤖 Hi! The Email Assistant is working. Other agents coming soon!"
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})