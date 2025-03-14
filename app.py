import streamlit as st
from main import generate_response
from privacy_config import PrivacyManager
from api_manager import api_manager
from task_manager import task_manager
from local_models import local_model_manager
import datetime
import json
import os
import uuid
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Initialize privacy manager
if "privacy_manager" not in st.session_state:
    st.session_state.privacy_manager = PrivacyManager()

# Initialize privacy settings
if "privacy_settings" not in st.session_state:
    st.session_state.privacy_settings = {
        "local_only_mode": False,
        "encrypt_data": True,
        "anonymize_input": True
    }

# Page configuration
st.set_page_config(
    page_title="JesterGPT - Private Legal Operator" if st.session_state.privacy_settings["local_only_mode"] else "JesterGPT - The Legal System's Worst Nightmare",
    page_icon="⚖️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Apply custom CSS for enigmatic appearance
st.markdown("""
<style>
    .main-header {
        font-size: 2.8rem;
        color: #1a1a2e;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        font-weight: 700;
    }
    .sub-header {
        font-size: 1.3rem;
        color: #16213e;
        margin-bottom: 2rem;
        font-style: italic;
    }
    .disclaimer {
        background-color: #0f3460;
        padding: 1rem;
        border-radius: 5px;
        margin-top: 2rem;
        font-size: 0.85rem;
        color: #e94560;
        border-left: 4px solid #e94560;
    }
    .stTextInput > div > div > input {
        background-color: #f5f5f5;
        border: 2px solid #1a1a2e;
        color: #1a1a2e;
    }
    .stChatMessage {
        border-left: 3px solid #0f3460;
        padding-left: 1rem;
    }
    .stChatMessageContent {
        background-color: #f8f9fa;
        border-radius: 5px;
    }
    .stButton > button {
        background-color: #0f3460;
        color: white;
        border-radius: 5px;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        background-color: #e94560;
        transform: scale(1.05);
    }
    .usage-stats {
        margin-top: 1rem;
        padding: 1rem;
        background-color: #f0f2f5;
        border-radius: 5px;
        font-size: 0.8rem;
    }
    .cost-low {
        color: #2e7d32;
    }
    .cost-medium {
        color: #ff9800;
    }
    .cost-high {
        color: #e53935;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "show_task_panel" not in st.session_state:
    st.session_state.show_task_panel = False

if "current_task" not in st.session_state:
    st.session_state.current_task = None

# Header
st.markdown('<div class="main-header">JesterGPT</div>', unsafe_allow_html=True)

if st.session_state.privacy_settings["local_only_mode"]:
    st.markdown('<div class="sub-header">Private Legal Operator</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="sub-header">The Legal System\'s Worst Nightmare</div>', unsafe_allow_html=True)

# Sidebar with settings and information
with st.sidebar:
    st.title("JesterGPT Controls")
    
    # Privacy settings
    st.header("🔒 Privacy Settings")
    
    local_only_toggle = st.toggle(
        "Local-Only Mode",
        value=st.session_state.privacy_settings["local_only_mode"],
        help="When enabled, all processing happens locally without sending data to external APIs."
    )
    
    if local_only_toggle != st.session_state.privacy_settings["local_only_mode"]:
        st.session_state.privacy_settings["local_only_mode"] = local_only_toggle
        st.rerun()
    
    encrypt_data = st.toggle(
        "Encrypt Stored Data",
        value=st.session_state.privacy_settings["encrypt_data"],
        help="When enabled, all conversation data is encrypted before storage."
    )
    
    if encrypt_data != st.session_state.privacy_settings["encrypt_data"]:
        st.session_state.privacy_settings["encrypt_data"] = encrypt_data
    
    anonymize_input = st.toggle(
        "Anonymize Personal Information",
        value=st.session_state.privacy_settings["anonymize_input"],
        help="When enabled, personal information like emails, phone numbers, and addresses are automatically redacted."
    )
    
    if anonymize_input != st.session_state.privacy_settings["anonymize_input"]:
        st.session_state.privacy_settings["anonymize_input"] = anonymize_input
    
    # API and cost settings
    st.header("💰 API Settings")
    
    enable_cost_tracking = st.toggle(
        "Enable Cost Tracking",
        value=api_manager.enable_cost_tracking,
        help="Track API usage costs"
    )
    
    if enable_cost_tracking != api_manager.enable_cost_tracking:
        api_manager.enable_cost_tracking = enable_cost_tracking
    
    if api_manager.enable_cost_tracking:
        max_daily_budget = st.number_input(
            "Max Daily Budget ($)",
            min_value=0.1,
            max_value=10.0,
            value=api_manager.max_daily_budget,
            step=0.1,
            help="Maximum daily budget for API calls"
        )
        
        if max_daily_budget != api_manager.max_daily_budget:
            api_manager.max_daily_budget = max_daily_budget
    
    # Task management
    st.header("🔄 Task Management")
    
    show_task_panel = st.toggle(
        "Show Task Panel",
        value=st.session_state.show_task_panel,
        help="Show the task management panel"
    )
    
    if show_task_panel != st.session_state.show_task_panel:
        st.session_state.show_task_panel = show_task_panel
    
    # Data management
    st.header("🗄️ Data Management")
    
    if st.button("Purge All Stored Data"):
        st.session_state.privacy_manager.purge_data()
        api_manager.clear_expired_cache()
        st.success("All stored data has been permanently deleted.")
    
    # Usage statistics
    if api_manager.enable_cost_tracking:
        st.header("📊 Usage Statistics")
        usage_report = api_manager.get_usage_report()
        
        st.markdown("**Today's Usage:**")
        daily_cost = usage_report["daily"]["total"]["cost"]
        cost_class = "cost-low" if daily_cost < 0.5 else "cost-medium" if daily_cost < 1.0 else "cost-high"
        
        st.markdown(f"""
        <div class="usage-stats">
            <p>Requests: {usage_report["daily"]["total"]["requests"]}</p>
            <p>Tokens: {usage_report["daily"]["total"]["tokens"]}</p>
            <p>Cost: <span class="{cost_class}">${daily_cost:.2f}</span></p>
            <p>Budget remaining: ${usage_report["budget"]["remaining"]:.2f}</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Legal disclaimer
    st.markdown("""
    <div class="disclaimer">
    ⚠️ <b>Fair Warning:</b> The knowledge JesterGPT reveals is for illumination, not litigation. 
    This AI is NOT a substitute for professional legal counsel. No attorney-client relationship is created.
    </div>
    """, unsafe_allow_html=True)

# Main interface
tabs = st.tabs(["Chat", "Documents", "Tasks"])

with tabs[0]:  # Chat tab
    # Display mode indicator
    if st.session_state.privacy_settings["local_only_mode"]:
        st.info("🔒 Private Mode: All processing happens locally. No data leaves your system.")
    else:
        st.info("🌐 Connected Mode: Using external APIs for enhanced legal intelligence.")
    
    # Display chat messages from history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Accept user input
    if prompt := st.chat_input("What legal secrets are you dying to uncover?"):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message in chat message container
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.spinner("Unraveling the legal matrix..."):
            try:
                response = generate_response(
                    prompt,
                    st.session_state.messages,
                    privacy_settings=st.session_state.privacy_settings
                )
                
                # Add response to chat history
                st.session_state.messages.append({"role": "assistant", "content": response})
                
                # Save conversation
                if st.session_state.privacy_settings["encrypt_data"]:
                    st.session_state.privacy_manager.save_conversation(
                        st.session_state.session_id,
                        st.session_state.messages
                    )
            except Exception as e:
                logging.error(f"Error generating response: {e}")
                st.error(f"Error generating response: {str(e)}")
    
    # Add a button to clear chat history
    if st.session_state.messages and st.button("Clear Conversation"):
        st.session_state.messages = []
        st.rerun()

with tabs[1]:  # Documents tab
    st.subheader("Document Management")
    
    # Document upload
    uploaded_file = st.file_uploader("Upload a document for analysis", type=["txt", "pdf", "docx"])
    
    if uploaded_file is not None:
        try:
            # Read the file
            if uploaded_file.type == "application/pdf":
                try:
                    from pdf_processor import pdf_processor
                    
                    # Extract text from PDF
                    content = pdf_processor.extract_text(uploaded_file)
                    
                    # Extract metadata
                    metadata = pdf_processor.extract_metadata(uploaded_file)
                    
                    # Create a summary
                    if content:
                        summary = pdf_processor.summarize_document(content)
                        
                        # Display document info
                        with st.expander("Document Information", expanded=True):
                            st.write("### Document Summary")
                            st.write(summary)
                            
                            st.write("### Metadata")
                            for key, value in metadata.items():
                                if key != "error":
                                    st.write(f"**{key}:** {value}")
                except ImportError:
                    st.warning("PDF processing libraries not installed. Please install PyPDF2 to process PDF files.")
                    content = "PDF processing not available."
            elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                try:
                    import docx
                    doc = docx.Document(uploaded_file)
                    content = "\n".join([para.text for para in doc.paragraphs])
                except ImportError:
                    st.warning("python-docx not installed. Please install it to process DOCX files.")
                    content = "DOCX processing not available."
            else:
                # Assume it's a text file
                content = uploaded_file.getvalue().decode("utf-8")
            
            # Store the document
            doc_id = local_model_manager.store_document(content, {"filename": uploaded_file.name})
            
            st.success(f"Document uploaded and stored with ID: {doc_id}")
            
            # Show document preview
            with st.expander("Document Preview"):
                st.text(content[:1000] + "..." if len(content) > 1000 else content)
            
            # Offer document analysis
            if st.button("Analyze Document"):
                with st.spinner("Analyzing document..."):
                    # Extract entities
                    entities = local_model_manager.extract_entities(content)
                    
                    # Generate summary
                    summary = local_model_manager.summarize_text(content, max_length=500)
                    
                    # Analyze sentiment
                    sentiment = local_model_manager.analyze_sentiment(content)
                    
                    # Display results
                    st.subheader("Document Analysis")
                    
                    st.markdown("**Summary:**")
                    st.write(summary)
                    
                    st.markdown("**Entities Found:**")
                    for entity_type, entity_list in entities.items():
                        if entity_list:
                            st.write(f"**{entity_type}:** {', '.join(entity_list)}")
                    
                    st.markdown("**Sentiment Analysis:**")
                    sentiment_score = sentiment["compound"]
                    sentiment_label = "Positive" if sentiment_score > 0.05 else "Negative" if sentiment_score < -0.05 else "Neutral"
                    st.write(f"Overall sentiment: {sentiment_label} ({sentiment_score:.2f})")
        
        except Exception as e:
            st.error(f"Error processing document: {str(e)}")
    
    # Document search
    st.subheader("Document Search")
    search_query = st.text_input("Search your documents")
    
    if search_query:
        with st.spinner("Searching documents..."):
            search_results = local_model_manager.search_documents(search_query, top_k=5)
            
            if search_results:
                st.markdown("**Search Results:**")
                
                for result in search_results:
                    with st.expander(f"{result['metadata'].get('filename', 'Document')} (Score: {result['similarity']:.2f})"):
                        doc_content = local_model_manager.get_document(result['doc_id'])
                        st.text(doc_content[:500] + "..." if len(doc_content) > 500 else doc_content)
                        
                        if st.button("Use in Chat", key=f"use_{result['doc_id']}"):
                            # Add document context to chat
                            context_msg = f"I've loaded the document: {result['metadata'].get('filename', 'Document')}"
                            st.session_state.messages.append({"role": "assistant", "content": context_msg})
                            st.rerun()
            else:
                st.info("No matching documents found.")

with tabs[2]:  # Tasks tab
    if st.session_state.show_task_panel:
        st.subheader("Legal Task Management")
        
        # Task creation
        task_types = {
            "legal_research": "Legal Research",
            "document_generation": "Document Generation",
            "case_analysis": "Case Analysis",
            "startup_formation": "Startup Formation",
            "legal_filing": "Legal Filing",
            "market_research": "Market Research"
        }
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            selected_task_type = st.selectbox("Task Type", list(task_types.keys()), format_func=lambda x: task_types[x])
        
        with col2:
            task_description = st.text_input("Task Description")
        
        # Task parameters based on type
        task_parameters = {}
        
        if selected_task_type == "legal_research":
            task_parameters["jurisdiction"] = st.selectbox("Jurisdiction", ["US", "California", "New York", "Texas", "International"])
            task_parameters["depth"] = st.select_slider("Research Depth", options=["basic", "standard", "comprehensive"])
        
        elif selected_task_type == "document_generation":
            task_parameters["doc_type"] = st.selectbox("Document Type", ["contract", "agreement", "letter", "motion", "brief", "memo"])
            task_parameters["content"] = {"description": task_description}
        
        elif selected_task_type == "case_analysis":
            task_parameters["case_details"] = {
                "name": st.text_input("Case Name"),
                "description": task_description
            }
        
        elif selected_task_type == "startup_formation":
            task_parameters["business_details"] = {
                "name": st.text_input("Business Name"),
                "entity_type": st.selectbox("Entity Type", ["LLC", "Corporation", "Partnership", "Sole Proprietorship"]),
                "description": task_description
            }
        
        # Create task button
        if st.button("Create Task") and task_description:
            try:
                task = task_manager.create_task(selected_task_type, task_description, task_parameters)
                st.session_state.current_task = task.id
                st.success(f"Task created: {task.id}")
                st.rerun()
            except Exception as e:
                st.error(f"Error creating task: {str(e)}")
        
        # Task list
        st.subheader("Your Tasks")
        tasks = task_manager.get_tasks()
        
        if tasks:
            for task in tasks:
                with st.expander(f"{task.task_type.replace('_', ' ').title()}: {task.description[:50]}... ({task.status})"):
                    st.write(f"**ID:** {task.id}")
                    st.write(f"**Created:** {task.created_at}")
                    st.write(f"**Status:** {task.status}")
                    
                    if task.status == "pending":
                        if st.button("Execute Task", key=f"exec_{task.id}"):
                            with st.spinner("Executing task..."):
                                try:
                                    updated_task = task_manager.execute_task(task.id)
                                    st.session_state.current_task = updated_task.id
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error executing task: {str(e)}")
                    
                    if task.status == "completed" and task.result:
                        st.json(task.result)
                        
                        if st.button("Share in Chat", key=f"share_{task.id}"):
                            # Format task result for chat
                            from main import _format_task_result
                            formatted_result = _format_task_result(task)
                            
                            # Add to chat
                            st.session_state.messages.append({"role": "assistant", "content": formatted_result})
                            st.rerun()
                    
                    if task.status == "failed" and task.error:
                        st.error(f"Task failed: {task.error}")
        else:
            st.info("No tasks created yet.")
    else:
        st.info("Enable the Task Panel in the sidebar to manage legal tasks.")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: gray; font-size: small;">
        JesterGPT - Where legal knowledge meets chaos theory
    </div>
    """, 
    unsafe_allow_html=True
)

# Enforce data retention policy
st.session_state.privacy_manager.enforce_retention_policy()

if st.session_state.get("rerun_requested", False):
    st.session_state.rerun_requested = False
    st.rerun() 