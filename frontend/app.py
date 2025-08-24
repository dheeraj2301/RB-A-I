import streamlit as st
import requests
import json
import os
from dotenv import load_dotenv
import pandas as pd
import plotly.express as px
from datetime import datetime

# Load environment variables
load_dotenv()

# API settings
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

# Page configuration
st.set_page_config(
    page_title="RBI Circular Chatbot",
    page_icon="📚",
    layout="wide"
)

# Custom CSS with enhanced styling
st.markdown("""
<style>
    /* Global styles */
    .stApp {
        background-color: #f8fafc;
    }
    
    /* Header styles */
    .main-header {
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(90deg, #1E3A8A, #3B82F6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1.5rem;
        padding: 1rem 0;
        border-bottom: 2px solid #e2e8f0;
    }
    
    .sub-header {
        font-size: 1.8rem;
        color: #1E3A8A;
        margin-bottom: 1.5rem;
        font-weight: 600;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid #e2e8f0;
    }
    
    /* Team tag styles */
    .team-tag {
        background-color: #dbeafe;
        color: #1e40af;
        padding: 0.3rem 0.6rem;
        border-radius: 0.375rem;
        font-size: 0.875rem;
        font-weight: 600;
        display: inline-block;
        margin-right: 0.5rem;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
    }
    
    /* Source box styles */
    .source-box {
        background-color: #f8fafc;
        padding: 1.25rem;
        border-radius: 0.75rem;
        margin-bottom: 1.25rem;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        transition: all 0.2s ease;
    }
    
    .source-box:hover {
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        border-color: #cbd5e1;
    }
    
    /* Chat message styles */
    .chat-message {
        padding: 1.25rem;
        border-radius: 0.75rem;
        margin-bottom: 1.5rem;
        display: flex;
        flex-direction: column;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        transition: all 0.2s ease;
        animation: fadeIn 0.5s ease;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .user-message {
        background-color: #eff6ff;
        border-left: 5px solid #3b82f6;
    }
    
    .bot-message {
        background-color: #f0fdf4;
        border-left: 5px solid #10b981;
    }
    
    /* Button styles */
    .stButton > button {
        background-color: #2563eb;
        color: white;
        border-radius: 0.5rem;
        padding: 0.5rem 1rem;
        font-weight: 600;
        border: none;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        background-color: #1d4ed8;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transform: translateY(-2px);
    }
    
    /* Card styles */
    .stat-card {
        background-color: white;
        border-radius: 0.75rem;
        padding: 1.5rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        text-align: center;
        transition: all 0.2s ease;
    }
    
    .stat-card:hover {
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transform: translateY(-2px);
    }
    
    .stat-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1e40af;
    }
    
    .stat-label {
        font-size: 1rem;
        color: #64748b;
        font-weight: 500;
    }
    
    /* Tab styles */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #f1f5f9;
        border-radius: 0.5rem 0.5rem 0 0;
        padding: 0.5rem 1rem;
        border: 1px solid #e2e8f0;
        border-bottom: none;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: white;
        border-bottom: 2px solid #3b82f6;
        font-weight: 600;
    }
    
    /* Dataframe styles */
    .dataframe-container {
        border-radius: 0.75rem;
        overflow: hidden;
        border: 1px solid #e2e8f0;
    }
    
    /* Upload area styles */
    [data-testid="stFileUploader"] {
        border: 2px dashed #cbd5e1;
        border-radius: 0.75rem;
        padding: 1rem;
        background-color: #f8fafc;
    }
    
    [data-testid="stFileUploader"]:hover {
        border-color: #93c5fd;
    }
    
    /* Expander styles */
    .streamlit-expanderHeader {
        font-weight: 600;
        color: #1e40af;
        background-color: #f1f5f9;
        border-radius: 0.5rem;
    }
    
    /* Metric styles */
    [data-testid="stMetric"] {
        background-color: white;
        border-radius: 0.75rem;
        padding: 1rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    }
    
    [data-testid="stMetricValue"] {
        color: #1e40af;
        font-weight: 700;
    }
    
    /* Footer styles */
    .footer {
        margin-top: 2rem;
        padding-top: 1rem;
        border-top: 1px solid #e2e8f0;
        text-align: center;
        color: #64748b;
        font-size: 0.875rem;
    }
    
    /* Loading animation */
    @keyframes pulse {
        0% { opacity: 0.6; }
        50% { opacity: 1; }
        100% { opacity: 0.6; }
    }
    
    .loading {
        animation: pulse 1.5s infinite;
        background-color: #f1f5f9;
        border-radius: 0.5rem;
        padding: 1rem;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "circulars" not in st.session_state:
    st.session_state.circulars = []
if "selected_team" not in st.session_state:
    st.session_state.selected_team = "risk"
if "current_tab" not in st.session_state:
    st.session_state.current_tab = "Chat"

# Function to fetch circulars status
def fetch_circulars_status():
    try:
        response = requests.get(f"{API_URL}/api/v1/circulars/status")
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error fetching circulars: {response.status_code} - {response.text}")
            return {"total_files": 0, "processed_files": 0, "failed_files": 0, "details": []}
    except Exception as e:
        st.error(f"Error connecting to API: {str(e)}")
        return {"total_files": 0, "processed_files": 0, "failed_files": 0, "details": []}

# Function to fetch latest circular summary
def fetch_latest_summary():
    try:
        response = requests.get(f"{API_URL}/api/v1/circulars/latest/summary")
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error fetching summary: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        st.error(f"Error connecting to API: {str(e)}")
        return None

# Function to upload circular
def upload_circular(file):
    try:
        files = {"file": file}
        response = requests.post(f"{API_URL}/api/v1/circulars/upload", files=files)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error uploading circular: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        st.error(f"Error connecting to API: {str(e)}")
        return None

# Function to send chat query
def send_chat_query(query, team):
    try:
        payload = {
            "query": query,
            "team": team
        }
        response = requests.post(f"{API_URL}/api/v1/chat/query", json=payload)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error sending query: {response.status_code} - {response.text}")
            return {
                "response": f"Error: {response.status_code} - {response.text}",
                "sources": [],
                "team_context": team
            }
    except Exception as e:
        st.error(f"Error connecting to API: {str(e)}")
        return {
            "response": f"Error connecting to API: {str(e)}",
            "sources": [],
            "team_context": team
        }

# Function to get available teams
def get_available_teams():
    try:
        response = requests.get(f"{API_URL}/api/v1/chat/teams")
        if response.status_code == 200:
            return response.json().get("teams", ["risk", "credit", "operations", "treasury"])
        else:
            return ["risk", "credit", "operations", "treasury"]
    except Exception:
        return ["risk", "credit", "operations", "treasury"]

# Header with logo and title
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("""
    <div style="display: flex; align-items: center; justify-content: center;">
        <div style="font-size: 3rem; margin-right: 1rem;">📚</div>
        <h1 class="main-header">RBI Circular Chatbot</h1>
    </div>
    """, unsafe_allow_html=True)

# Animated intro text
st.markdown("""
<div style="text-align: center; margin-bottom: 2rem; animation: fadeIn 1s ease;">
    <p style="font-size: 1.2rem; color: #475569;">
        Your intelligent assistant for understanding RBI circulars for NBFCs
    </p>
</div>
""", unsafe_allow_html=True)

# Tabs with icons
st.markdown("""
<style>
    .tab-icon {
        margin-right: 0.5rem;
        font-size: 1.2rem;
    }
</style>
""", unsafe_allow_html=True)

tabs = [
    "💬 Chat", 
    "📤 Upload", 
    "📋 Circulars", 
    "📝 Latest Summary"
]
selected_tab = st.radio("Navigation", tabs, horizontal=True, key="tab_selector")
st.session_state.current_tab = selected_tab.split(" ", 1)[1]  # Remove the emoji

# Chat Tab
if st.session_state.current_tab == "Chat":
    st.markdown('<h2 class="sub-header">Chat with RBI Circulars</h2>', unsafe_allow_html=True)
    
    # Team selection with enhanced UI
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("""
        <div style="margin-bottom: 1rem;">
            <p>Ask questions about RBI circulars and get instant answers based on the content.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        teams = get_available_teams()
        team_icons = {
            "risk": "🛡️",
            "credit": "💰",
            "operations": "⚙️",
            "treasury": "💼"
        }
        
        selected_team = st.selectbox(
            "Select your team",
            teams,
            index=teams.index(st.session_state.selected_team) if st.session_state.selected_team in teams else 0,
            format_func=lambda x: f"{team_icons.get(x, '👥')} {x.capitalize()}"
        )
        st.session_state.selected_team = selected_team
    
    # Display team context badge
    st.markdown(f"""
    <div style="margin-bottom: 1.5rem;">
        <span class="team-tag">{team_icons.get(st.session_state.selected_team, '👥')} {st.session_state.selected_team.capitalize()} Team</span>
        <span style="color: #64748b; font-size: 0.9rem;">Responses will be tailored to your team's context</span>
    </div>
    """, unsafe_allow_html=True)
    
    # Chat container with better styling
    chat_container = st.container()
    
    with chat_container:
        # Welcome message if no messages yet
        if not st.session_state.messages:
            st.markdown("""
            <div style="text-align: center; padding: 3rem 1rem; background-color: #f8fafc; border-radius: 0.75rem; margin-bottom: 1.5rem; border: 1px dashed #cbd5e1;">
                <div style="font-size: 3rem; margin-bottom: 1rem;">👋</div>
                <h3 style="margin-bottom: 1rem; color: #1e40af;">Welcome to RBI Circular Chatbot!</h3>
                <p style="color: #64748b;">Ask me anything about RBI circulars for NBFCs.</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Display chat messages with enhanced styling
        for message in st.session_state.messages:
            if message["role"] == "user":
                st.markdown(f"""
                <div class="chat-message user-message">
                    <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                        <div style="background-color: #3b82f6; color: white; width: 2rem; height: 2rem; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin-right: 0.5rem;">👤</div>
                        <div style="font-weight: 600; color: #1e40af;">You</div>
                    </div>
                    <div>{message["content"]}</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="chat-message bot-message">
                    <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                        <div style="background-color: #10b981; color: white; width: 2rem; height: 2rem; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin-right: 0.5rem;">🤖</div>
                        <div style="font-weight: 600; color: #047857;">Bot</div>
                        <div style="margin-left: auto;">
                            <span class="team-tag">{team_icons.get(message.get("team_context", "general"), '👥')} {message.get("team_context", "General").capitalize()}</span>
                        </div>
                    </div>
                    <div>{message["content"]}</div>
                </div>
                """, unsafe_allow_html=True)
                
                # Display sources if available with enhanced styling
                if "sources" in message and message["sources"]:
                    with st.expander("📚 View Sources"):
                        for i, source in enumerate(message["sources"]):
                            similarity = source.get("similarity", 0)
                            similarity_percentage = int(similarity * 100)
                            similarity_color = "#047857" if similarity > 0.8 else "#0369a1" if similarity > 0.6 else "#b45309"
                            
                            st.markdown(f"""
                            <div class="source-box">
                                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                                    <div style="font-weight: 600; color: #1e40af;">Source {i+1}</div>
                                    <div style="background-color: {similarity_color}; color: white; padding: 0.2rem 0.5rem; border-radius: 0.25rem; font-size: 0.8rem;">
                                        {similarity_percentage}% Match
                                    </div>
                                </div>
                                <div style="color: #334155;">{source["content"]}</div>
                            </div>
                            """, unsafe_allow_html=True)
    
    # Chat input with enhanced styling
    st.markdown("""
    <div style="margin-top: 2rem;">
        <div style="height: 1px; background-color: #e2e8f0; margin-bottom: 1.5rem;"></div>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_area("Your question:", height=100, placeholder="Ask me anything about RBI circulars...")
        
        col1, col2 = st.columns([4, 1])
        with col2:
            submitted = st.form_submit_button("Send Message")
        
        if submitted and user_input:
            # Add user message to chat
            st.session_state.messages.append({"role": "user", "content": user_input})
            
            # Get bot response with animated loading
            with st.spinner(""):
                st.markdown("""
                <div class="loading">
                    <div style="display: flex; align-items: center; justify-content: center;">
                        <div style="font-size: 1.5rem; margin-right: 0.5rem;">🤖</div>
                        <div>Analyzing RBI circulars...</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                response = send_chat_query(user_input, st.session_state.selected_team)
                
            # Add bot response to chat
            st.session_state.messages.append({
                "role": "assistant", 
                "content": response["response"],
                "sources": response.get("sources", []),
                "team_context": response.get("team_context", st.session_state.selected_team)
            })
            
            # Rerun to display the new messages
            st.experimental_rerun()

# Upload Tab
elif st.session_state.current_tab == "Upload":
    st.markdown('<h2 class="sub-header">Upload RBI Circular</h2>', unsafe_allow_html=True)
    
    # Instructions and info
    st.markdown("""
    <div style="margin-bottom: 2rem; padding: 1.5rem; background-color: #f0f9ff; border-radius: 0.75rem; border-left: 4px solid #3b82f6;">
        <h3 style="color: #1e40af; margin-bottom: 1rem;">📋 Instructions</h3>
        <ul style="margin-bottom: 0;">
            <li style="margin-bottom: 0.5rem;">Upload RBI circulars in PDF format</li>
            <li style="margin-bottom: 0.5rem;">The system will process the document and extract relevant information</li>
            <li style="margin-bottom: 0.5rem;">Once processed, you can ask questions about the circular in the Chat tab</li>
            <li>The system will automatically detect duplicate circulars</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    # Upload area with enhanced styling
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        <div style="margin-bottom: 1rem;">
            <h3 style="color: #1e40af; font-size: 1.2rem;">Upload New Circular</h3>
        </div>
        """, unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")
    
    with col2:
        st.markdown("""
        <div style="background-color: #f8fafc; padding: 1rem; border-radius: 0.75rem; height: 100%;">
            <h3 style="color: #1e40af; font-size: 1.2rem; margin-bottom: 1rem;">Supported Format</h3>
            <div style="display: flex; align-items: center;">
                <div style="background-color: #ef4444; color: white; padding: 0.5rem; border-radius: 0.5rem; font-weight: 600; margin-right: 1rem;">PDF</div>
                <div>RBI Circular documents</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Process button and result
    if uploaded_file is not None:
        st.markdown("""
        <div style="margin: 2rem 0; height: 1px; background-color: #e2e8f0;"></div>
        <h3 style="color: #1e40af; font-size: 1.2rem; margin-bottom: 1rem;">File Details</h3>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown(f"""
            <div style="background-color: white; padding: 1rem; border-radius: 0.75rem; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);">
                <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                    <div style="background-color: #ef4444; color: white; padding: 0.5rem; border-radius: 0.5rem; font-weight: 600; margin-right: 1rem;">PDF</div>
                    <div style="font-weight: 600; overflow: hidden; text-overflow: ellipsis;">{uploaded_file.name}</div>
                </div>
                <div style="color: #64748b; font-size: 0.875rem;">
                    Size: {uploaded_file.size / 1024:.2f} KB
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            if st.button("Process Circular", key="process_btn"):
                with st.spinner(""):
                    # Show animated processing
                    progress_bar = st.progress(0)
                    
                    for i in range(100):
                        # Simulate processing steps
                        if i < 30:
                            status_text = st.empty()
                            status_text.markdown("""
                            <div class="loading" style="margin-top: 1rem;">
                                <div style="display: flex; align-items: center;">
                                    <div style="font-size: 1.2rem; margin-right: 0.5rem;">📄</div>
                                    <div>Extracting text from PDF...</div>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                        elif i < 60:
                            status_text.markdown("""
                            <div class="loading" style="margin-top: 1rem;">
                                <div style="display: flex; align-items: center;">
                                    <div style="font-size: 1.2rem; margin-right: 0.5rem;">🔍</div>
                                    <div>Analyzing content...</div>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                        elif i < 90:
                            status_text.markdown("""
                            <div class="loading" style="margin-top: 1rem;">
                                <div style="display: flex; align-items: center;">
                                    <div style="font-size: 1.2rem; margin-right: 0.5rem;">🧠</div>
                                    <div>Generating embeddings...</div>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            status_text.markdown("""
                            <div class="loading" style="margin-top: 1rem;">
                                <div style="display: flex; align-items: center;">
                                    <div style="font-size: 1.2rem; margin-right: 0.5rem;">💾</div>
                                    <div>Storing in vector database...</div>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                        # Update progress bar
                        progress_bar.progress(i + 1)
                        
                        # Only do actual processing at the end
                        if i == 99:
                            result = upload_circular(uploaded_file)
                    
                    # Clear progress indicators
                    progress_bar.empty()
                    status_text.empty()
                    
                    if result:
                        # Show success message
                        st.markdown(f"""
                        <div style="background-color: #ecfdf5; padding: 1rem; border-radius: 0.75rem; margin-top: 1rem; border-left: 4px solid #10b981;">
                            <div style="display: flex; align-items: center;">
                                <div style="background-color: #10b981; color: white; width: 2rem; height: 2rem; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin-right: 0.75rem;">✓</div>
                                <div>
                                    <div style="font-weight: 600; color: #047857;">Circular processed successfully!</div>
                                    <div style="color: #064e3b; font-size: 0.875rem;">ID: {result['circular_id']}</div>
                                </div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Show processing details
                        with st.expander("View Processing Details"):
                            st.json(result)
                        
                        # Refresh circulars list
                        st.session_state.circulars = fetch_circulars_status()
                    else:
                        # Show error message
                        st.markdown("""
                        <div style="background-color: #fef2f2; padding: 1rem; border-radius: 0.75rem; margin-top: 1rem; border-left: 4px solid #ef4444;">
                            <div style="display: flex; align-items: center;">
                                <div style="background-color: #ef4444; color: white; width: 2rem; height: 2rem; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin-right: 0.75rem;">✕</div>
                                <div>
                                    <div style="font-weight: 600; color: #b91c1c;">Processing failed</div>
                                    <div style="color: #991b1b; font-size: 0.875rem;">Please try again or check the file format</div>
                                </div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

# Circulars Tab
elif st.session_state.current_tab == "Circulars":
    st.markdown('<h2 class="sub-header">Processed Circulars</h2>', unsafe_allow_html=True)
    
    # Fetch circulars status
    with st.spinner(""):
        st.markdown("""
        <div class="loading" style="margin-bottom: 1.5rem;">
            <div style="display: flex; align-items: center; justify-content: center;">
                <div style="font-size: 1.5rem; margin-right: 0.5rem;">📋</div>
                <div>Loading circulars...</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        circulars_status = fetch_circulars_status()
        st.session_state.circulars = circulars_status
    
    # Display stats with enhanced cards
    st.markdown("""
    <h3 style="color: #1e40af; font-size: 1.2rem; margin-bottom: 1rem;">Overview</h3>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">{circulars_status.get("total_files", 0)}</div>
            <div class="stat-label">Total Circulars</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value" style="color: #10b981;">{circulars_status.get("processed_files", 0)}</div>
            <div class="stat-label">Processed</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value" style="color: #ef4444;">{circulars_status.get("failed_files", 0)}</div>
            <div class="stat-label">Failed</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Display circulars with enhanced styling
    st.markdown("""
    <div style="margin: 2rem 0 1rem 0;">
        <h3 style="color: #1e40af; font-size: 1.2rem; margin-bottom: 1rem;">Processed Circulars</h3>
    </div>
    """, unsafe_allow_html=True)
    
    if circulars_status.get("details"):
        # Create a nicer table
        circulars = circulars_status["details"]
        
        # Sort by status (processed first)
        circulars.sort(key=lambda x: x["status"] != "processed")
        
        for i, circular in enumerate(circulars):
            status_color = "#10b981" if circular["status"] == "processed" else "#f59e0b"
            status_icon = "✓" if circular["status"] == "processed" else "⚠️"
            
            st.markdown(f"""
            <div style="background-color: white; padding: 1rem; border-radius: 0.75rem; margin-bottom: 1rem; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1); transition: all 0.2s ease;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div style="display: flex; align-items: center;">
                        <div style="background-color: {status_color}; color: white; width: 2rem; height: 2rem; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin-right: 0.75rem;">{status_icon}</div>
                        <div>
                            <div style="font-weight: 600; font-size: 1.1rem;">{circular["circular_id"]}</div>
                            <div style="color: #64748b; font-size: 0.875rem;">Status: {circular["status"].replace("_", " ").title()}</div>
                        </div>
                    </div>
                    <div>
                        <div style="display: flex; gap: 1rem;">
                            <div style="background-color: #f1f5f9; padding: 0.5rem; border-radius: 0.5rem; font-size: 0.875rem;">
                                <span style="font-weight: 600; color: #475569;">Sections:</span> {circular.get("num_sections", 0)}
                            </div>
                            <div style="background-color: #f1f5f9; padding: 0.5rem; border-radius: 0.5rem; font-size: 0.875rem;">
                                <span style="font-weight: 600; color: #475569;">Chunks:</span> {circular.get("num_chunks", 0)}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        # Add a download CSV option
        df = pd.DataFrame(circulars_status["details"])
        
        st.markdown("""
        <div style="margin-top: 2rem;">
            <h3 style="color: #1e40af; font-size: 1.2rem; margin-bottom: 1rem;">Export Data</h3>
        </div>
        """, unsafe_allow_html=True)
        
        csv = df.to_csv(index=False)
        st.download_button(
            label="Download as CSV",
            data=csv,
            file_name="rbi_circulars.csv",
            mime="text/csv"
        )
        
    else:
        st.markdown("""
        <div style="text-align: center; padding: 3rem 1rem; background-color: #f8fafc; border-radius: 0.75rem; border: 1px dashed #cbd5e1;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📭</div>
            <h3 style="margin-bottom: 1rem; color: #1e40af;">No Circulars Found</h3>
            <p style="color: #64748b;">Upload some circulars to get started.</p>
        </div>
        """, unsafe_allow_html=True)

# Latest Summary Tab
elif st.session_state.current_tab == "Latest Summary":
    st.markdown('<h2 class="sub-header">Latest Circular Summary</h2>', unsafe_allow_html=True)
    
    # Fetch latest summary with loading animation
    with st.spinner(""):
        st.markdown("""
        <div class="loading" style="margin-bottom: 1.5rem;">
            <div style="display: flex; align-items: center; justify-content: center;">
                <div style="font-size: 1.5rem; margin-right: 0.5rem;">📝</div>
                <div>Generating summary...</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        summary = fetch_latest_summary()
    
    if summary:
        # Display circular info with nice styling
        st.markdown(f"""
        <div style="background-color: #eff6ff; padding: 1.5rem; border-radius: 0.75rem; margin-bottom: 2rem; border-left: 4px solid #3b82f6;">
            <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                <div style="background-color: #3b82f6; color: white; padding: 0.5rem; border-radius: 0.5rem; font-weight: 600; margin-right: 1rem;">PDF</div>
                <div style="font-size: 1.5rem; font-weight: 600; color: #1e40af;">{summary['circular_id']}</div>
            </div>
            <div style="color: #1e3a8a; font-size: 0.9rem; margin-bottom: 0.5rem;">
                <span style="font-weight: 600;">Processed at:</span> {summary['metadata'].get('processed_at', 'Unknown')}
            </div>
            <div style="display: flex; gap: 1rem;">
                <div style="background-color: white; padding: 0.5rem 1rem; border-radius: 0.5rem; font-size: 0.9rem;">
                    <span style="font-weight: 600; color: #475569;">Sections:</span> {summary['metadata'].get('num_sections', 0)}
                </div>
                <div style="background-color: white; padding: 0.5rem 1rem; border-radius: 0.5rem; font-size: 0.9rem;">
                    <span style="font-weight: 600; color: #475569;">Chunks:</span> {summary['metadata'].get('num_chunks', 0)}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Display summary sections
        st.markdown("""
        <div style="margin-bottom: 1.5rem;">
            <h3 style="color: #1e40af; font-size: 1.3rem; margin-bottom: 1rem;">Executive Summary</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Format the summary with better styling
        summary_text = summary["summary"]
        
        # Check if summary has sections with numbers (1., 2., etc.)
        import re
        sections = re.split(r'\n\s*(\d+\.|\*)\s+', summary_text)
        
        if len(sections) > 1:
            # If we have structured sections, format them nicely
            formatted_sections = []
            current_section = ""
            
            for i, section in enumerate(sections):
                if i == 0:  # Introduction text before any numbered sections
                    if section.strip():
                        st.markdown(f"""
                        <div style="background-color: white; padding: 1.5rem; border-radius: 0.75rem; margin-bottom: 1.5rem; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);">
                            {section}
                        </div>
                        """, unsafe_allow_html=True)
                elif i % 2 == 1:  # Section number
                    current_section = section
                else:  # Section content
                    section_title = current_section.strip()
                    section_content = section.strip()
                    
                    # Choose icon based on section title/number
                    icon = "📌"
                    if "requirement" in section_content.lower() or "mandatory" in section_content.lower():
                        icon = "⚠️"
                    elif "deadline" in section_content.lower() or "date" in section_content.lower():
                        icon = "📅"
                    elif "objective" in section_content.lower() or "purpose" in section_content.lower():
                        icon = "🎯"
                        
                    st.markdown(f"""
                    <div style="background-color: white; padding: 1.5rem; border-radius: 0.75rem; margin-bottom: 1rem; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1); transition: all 0.2s ease;">
                        <div style="display: flex; margin-bottom: 0.5rem;">
                            <div style="font-size: 1.5rem; margin-right: 0.75rem;">{icon}</div>
                            <div style="font-weight: 600; font-size: 1.1rem; color: #1e40af;">{section_title}</div>
                        </div>
                        <div style="color: #334155; margin-left: 2.25rem;">
                            {section_content}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            # If no clear sections, display the whole summary
            st.markdown(f"""
            <div style="background-color: white; padding: 1.5rem; border-radius: 0.75rem; margin-bottom: 1.5rem; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);">
                {summary_text}
            </div>
            """, unsafe_allow_html=True)
        
        # Add action buttons
        st.markdown("""
        <div style="margin-top: 2rem;">
            <h3 style="color: #1e40af; font-size: 1.2rem; margin-bottom: 1rem;">Actions</h3>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            if st.button("Chat About This Circular"):
                # Set the chat tab as active and add a starter question
                st.session_state.current_tab = "Chat"
                st.session_state.messages.append({
                    "role": "user",
                    "content": f"What are the key requirements in the {summary['circular_id']} circular?"
                })
                st.experimental_rerun()
                
        with col2:
            if st.button("Download Summary as Text"):
                # Prepare the summary text for download
                download_text = f"# Summary of {summary['circular_id']}\n\n{summary_text}"
                st.download_button(
                    label="Download Summary",
                    data=download_text,
                    file_name=f"{summary['circular_id']}_summary.txt",
                    mime="text/plain",
                    key="download_summary"
                )
                
    else:
        # Show empty state
        st.markdown("""
        <div style="text-align: center; padding: 3rem 1rem; background-color: #f8fafc; border-radius: 0.75rem; border: 1px dashed #cbd5e1;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📭</div>
            <h3 style="margin-bottom: 1rem; color: #1e40af;">No Circulars Found</h3>
            <p style="color: #64748b;">Upload some circulars to see summaries.</p>
        </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("""
<div class="footer">
    <div style="display: flex; align-items: center; justify-content: center; margin-bottom: 0.5rem;">
        <div style="font-size: 1.5rem; margin-right: 0.5rem;">📚</div>
        <div style="font-weight: 600; color: #1e40af;">RBI Circular Chatbot</div>
    </div>
    <div style="margin-bottom: 0.5rem;">Powered by Mistral AI</div>
    <div style="font-size: 0.8rem; color: #94a3b8;">© 2024 - All rights reserved</div>
</div>
""", unsafe_allow_html=True)
