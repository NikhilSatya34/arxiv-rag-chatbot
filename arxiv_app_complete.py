"""
arXiv Scientific Papers Expert Chatbot - COMPLETE VERSION
Features:
- Multi-paper selection (ignore duplicates)
- Counter in 3 locations (top, sidebar, all tabs)
- Keywords in Summarize tab
- Accordion Details tab
- Full commenting for understanding
"""

import streamlit as st
import os
from dotenv import load_dotenv
from arxiv_expert_chatbot import arXivExpertChatbot

load_dotenv()

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title="arXiv Expert Chatbot",
    page_icon="📚",
    layout="wide"
)

# ============================================================================
# INITIALIZE SESSION STATE
# ============================================================================
# This stores data that persists across page refreshes

if "chatbot_initialized" not in st.session_state:
    """Initialize the chatbot and session variables on first load"""
    with st.spinner("Initializing arXiv Expert Chatbot..."):
        try:
            API_KEY = os.getenv("GEMINI_API_KEY")
            if not API_KEY:
                st.error("GEMINI_API_KEY not found!")
                st.stop()
            
            # Initialize the chatbot
            st.session_state.chatbot = arXivExpertChatbot(API_KEY)
            st.session_state.chatbot_initialized = True
            
            # IMPORTANT: Initialize selected papers as a LIST (for multiple papers)
            st.session_state.selected_papers = []  # List to store multiple selected papers
            
        except Exception as e:
            st.error(f"Initialization failed: {str(e)}")
            st.stop()

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def add_paper_to_selection(paper):
    """
    Add a paper to the selected papers list
    Ignores duplicates (if paper already selected, don't add again)
    
    Args:
        paper: Dictionary containing paper data
    """
    # Check if paper already exists in selection by checking arxiv_id
    paper_ids = [p['arxiv_id'] for p in st.session_state.selected_papers]
    
    if paper['arxiv_id'] not in paper_ids:
        # Paper not in list, so add it
        st.session_state.selected_papers.append(paper)
        st.success(f"✅ Added: {paper['title'][:60]}...")
    else:
        # Paper already selected
        st.warning(f"⚠️ Already selected: {paper['title'][:60]}...")

def remove_selected_papers(indices_to_remove):
    """
    Remove papers by their indices
    
    Args:
        indices_to_remove: List of indices to remove
    """
    # Remove in reverse order to avoid index issues
    for idx in sorted(indices_to_remove, reverse=True):
        if 0 <= idx < len(st.session_state.selected_papers):
            removed = st.session_state.selected_papers.pop(idx)
            st.success(f"✅ Removed: {removed['title'][:60]}...")

def clear_all_papers():
    """Clear all selected papers"""
    st.session_state.selected_papers = []
    st.success("✅ All papers cleared!")

def display_selected_papers_counter():
    """
    Display the counter and list of selected papers
    Shows: Count + List with checkboxes
    """
    if not st.session_state.selected_papers:
        st.info("📌 No papers selected yet")
        return
    
    count = len(st.session_state.selected_papers)
    st.success(f"✅ {count} Paper(s) Selected")
    st.write("")
    
    # Display each paper with checkbox
    papers_to_remove = []
    
    for idx, paper in enumerate(st.session_state.selected_papers):
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            st.write(f"{idx + 1}. **{paper['title'][:70]}...**")
            st.caption(f"Authors: {', '.join(paper.get('authors', ['Unknown'])[:2])}")
            st.caption(f"ID: {paper['arxiv_id']}")
        
        with col2:
            # Checkbox for selection
            if st.checkbox("Select", key=f"checkbox_{idx}_{paper['arxiv_id']}"):
                papers_to_remove.append(idx)
        
        with col3:
            # Individual remove button
            if st.button("❌", key=f"remove_{idx}_{paper['arxiv_id']}"):
                remove_selected_papers([idx])
    
    st.write("")
    
    # Buttons for bulk operations
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🗑️ Delete Checked", use_container_width=True):
            if papers_to_remove:
                remove_selected_papers(papers_to_remove)
            else:
                st.warning("No papers selected for deletion")
    
    with col2:
        if st.button("🗑️ Clear All", use_container_width=True):
            clear_all_papers()
    
    with col3:
        st.write("")  # Placeholder

# ============================================================================
# MAIN APP HEADER
# ============================================================================

st.title("arXiv Expert Chatbot")
st.write("Search, select, summarize, and discuss scientific papers")
st.divider()

# ============================================================================
# COUNTER AT TOP (LOCATION 1: TOP OF APP)
# ============================================================================

st.subheader("📊 Selected Papers Counter")
display_selected_papers_counter()

st.divider()

# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
    st.header("⚙️ Settings")
    
    # Category selection
    category = st.selectbox(
        "Select Category:",
        options={
            'cs': '💻 Computer Science',
            'physics': '⚛️ Physics',
            'math': '📐 Mathematics',
            'bio': '🧬 Biology'
        },
        format_func=lambda x: {
            'cs': '💻 Computer Science',
            'physics': '⚛️ Physics',
            'math': '📐 Mathematics',
            'bio': '🧬 Biology'
        }[x]
    )
    
    # Papers to load slider
    max_papers = st.slider("Papers to load:", 10, 100, 20, step=10)
    
    # Load papers button
    if st.button("📥 Load Papers", use_container_width=True):
        with st.spinner("Loading papers from arXiv..."):
            papers = st.session_state.chatbot.load_papers(
                category=category,
                max_results=max_papers
            )
            st.success(f"✅ Loaded {len(papers)} papers!")
    
    st.divider()
    
    # ========================================================================
    # COUNTER AT SIDEBAR (LOCATION 2: SIDEBAR)
    # ========================================================================
    
    st.subheader("📋 Selected Papers")
    
    if st.session_state.selected_papers:
        count = len(st.session_state.selected_papers)
        st.metric("Total Selected", count)
        
        st.write("")
        
        # List papers in sidebar
        for idx, paper in enumerate(st.session_state.selected_papers):
            with st.expander(f"#{idx + 1} {paper['title'][:40]}..."):
                st.write(f"**Title:** {paper['title']}")
                st.write(f"**Authors:** {', '.join(paper.get('authors', ['Unknown'])[:3])}")
                st.write(f"**ID:** {paper['arxiv_id']}")
                
                if st.button(f"❌ Remove", key=f"sidebar_remove_{idx}"):
                    remove_selected_papers([idx])
        
        st.write("")
        
        if st.button("🗑️ Clear All", use_container_width=True):
            clear_all_papers()
    else:
        st.info("No papers selected")

# ============================================================================
# TABS
# ============================================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["🔍 Search", "📄 Details", "📚 Summarize", "💬 Discuss", "📊 Analytics"]
)

# ========================================================================
# TAB 1: SEARCH
# ========================================================================

with tab1:
    st.header("🔍 Search Papers")
    
    # Counter in Search tab (LOCATION 3: ALL TABS)
    if st.session_state.selected_papers:
        st.success(f"✅ {len(st.session_state.selected_papers)} Paper(s) Selected")
    
    st.write("")
    
    # Search input
    col1, col2 = st.columns([4, 1])
    with col1:
        search_query = st.text_input(
            "Search query:",
            placeholder="e.g., machine learning, gravity, neural networks",
            label_visibility="collapsed"
        )
    with col2:
        search_button = st.button("🔍 Search", use_container_width=True)
    
    # Search results
    if search_button and search_query:
        with st.spinner("Searching arXiv..."):
            results = st.session_state.chatbot.search_papers(search_query, top_k=10)
            # Persist results so they remain available after reruns
            st.session_state.search_results = results
            st.session_state.last_search_query = search_query
        
    # Use persisted results if available
    results = st.session_state.get('search_results', None)
    if results:
        st.success(f"✅ Found {len(results)} papers!")
        st.write("")
        
        # Display each result
        for i, paper in enumerate(results, 1):
            st.markdown(f"### {i}. {paper['title']}")
            st.write(f"**Authors:** {', '.join(paper.get('authors', ['Unknown'])[:3])}")
            st.write(f"**arXiv ID:** {paper['arxiv_id']}")
            st.write(f"**Published:** {paper.get('published', 'N/A')[:10]}")
            
            st.write("")  # Spacing
            
            # ⭐ BIG SELECT BUTTON ⭐
            if st.button(
                f"✅ SELECT PAPER #{i}",
                key=f"select_{paper['arxiv_id']}_{i}",
                use_container_width=True
            ):
                try:
                    add_paper_to_selection(paper)
                except Exception as e:
                    st.error(f"Failed to add paper: {e}")
                # no explicit rerun; session_state change will reflect on next render
            
            st.write("")  # Spacing
            
            # Links
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"[📄 View on arXiv](https://arxiv.org/abs/{paper['arxiv_id']})")
            with col2:
                st.markdown(f"[📥 Download PDF]({paper.get('pdf_url', '#')})")
            
            st.divider()
    else:
        # If a search was attempted but returned no results, show warning
        if 'last_search_query' in st.session_state and st.session_state.get('search_results') == []:
            st.warning("No papers found. Try different keywords.")

# ========================================================================
# TAB 2: DETAILS (ACCORDION STYLE)
# ========================================================================

with tab2:
    st.header("📄 Paper Details")
    
    # Counter in Details tab
    if st.session_state.selected_papers:
        st.success(f"✅ {len(st.session_state.selected_papers)} Paper(s) Selected")
    
    st.write("")
    
    # Check if papers selected
    if st.session_state.selected_papers:
        # Display each paper in an expander (accordion)
        for idx, paper in enumerate(st.session_state.selected_papers, 1):
            with st.expander(f"📖 Paper {idx}: {paper['title'][:60]}..."):
                st.markdown(f"### {paper['title']}")
                st.write(f"**Authors:** {', '.join(paper.get('authors', ['Unknown']))}")
                st.write(f"**arXiv ID:** {paper['arxiv_id']}")
                st.write(f"**Published:** {paper.get('published', 'N/A')[:10]}")
                
                st.subheader("Abstract")
                st.write(paper['summary'])
                
                st.subheader("Links")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"[Full Info](https://arxiv.org/abs/{paper['arxiv_id']})")
                with col2:
                    st.markdown(f"[Download PDF]({paper['pdf_url']})")
                with col3:
                    st.markdown(f"[View on arXiv](https://arxiv.org/abs/{paper['arxiv_id']})")
    else:
        st.error("❌ No papers selected!")
        st.write("**Steps to view details:**")
        st.write("1. Go to Search tab")
        st.write("2. Enter search query")
        st.write("3. Click Search button")
        st.write("4. Click ✅ SELECT PAPER # button")
        st.write("5. Return to Details tab")

# ========================================================================
# TAB 3: SUMMARIZE (WITH KEYWORDS)
# ========================================================================

with tab3:
    st.header("📚 Summarize & Keywords")
    
    # Counter in Summarize tab
    if st.session_state.selected_papers:
        st.success(f"✅ {len(st.session_state.selected_papers)} Paper(s) Selected")
    
    st.write("")
    
    if st.session_state.selected_papers:
        # Process each selected paper
        for idx, paper in enumerate(st.session_state.selected_papers, 1):
            st.subheader(f"Paper {idx}: {paper['title'][:60]}...")
            
            # Create columns for buttons
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button(f"📝 Get Summary", key=f"summary_{idx}_{paper['arxiv_id']}"):
                    with st.spinner(f"Generating summary for Paper {idx}..."):
                        summary = st.session_state.chatbot.get_summary(paper)
                    st.info(summary)
            
            with col2:
                if st.button(f"🏷️ Get Keywords", key=f"keywords_{idx}_{paper['arxiv_id']}"):
                    with st.spinner(f"Extracting keywords for Paper {idx}..."):
                        keywords = st.session_state.chatbot.get_keywords(paper)
                    
                    st.write("**Keywords:**")
                    for keyword in keywords:
                        st.write(f"• {keyword}")
            
            st.divider()
        
        # Explain concept section (for all papers)
        st.subheader("💡 Explain a Concept")
        concept = st.text_input(
            "Enter concept to explain:",
            placeholder="e.g., Transformer, Neural Network, Gravity",
            key="concept_input"
        )
        
        if st.button("📖 Explain Concept", use_container_width=True):
            if concept:
                with st.spinner("Explaining concept..."):
                    # Use first selected paper as context
                    explanation = st.session_state.chatbot.explain_concept(
                        concept,
                        st.session_state.selected_papers[0]['summary']
                    )
                st.info(explanation)
            else:
                st.warning("Please enter a concept!")
    else:
        st.error("❌ No papers selected!")
        st.write("Go to Search tab and select papers first.")

# ========================================================================
# TAB 4: DISCUSS (CHOOSE PAPER, ASK QUESTIONS)
# ========================================================================

with tab4:
    st.header("💬 Ask Questions")
    
    # Counter in Discuss tab
    if st.session_state.selected_papers:
        st.success(f"✅ {len(st.session_state.selected_papers)} Paper(s) Selected")
    
    st.write("")
    
    if st.session_state.selected_papers:
        # Let user choose which paper to ask about
        st.subheader("Choose a paper to ask about:")
        
        paper_choices = {
            i: f"{paper['arxiv_id']} - {paper['title'][:50]}..."
            for i, paper in enumerate(st.session_state.selected_papers)
        }
        
        selected_idx = st.selectbox(
            "Select paper:",
            options=list(paper_choices.keys()),
            format_func=lambda x: paper_choices[x],
            label_visibility="collapsed"
        )
        
        selected_paper = st.session_state.selected_papers[selected_idx]
        
        st.write(f"**Selected:** {selected_paper['title'][:80]}...")
        st.write("")
        
        # Question input
        question = st.text_area(
            "Your question:",
            placeholder="Ask anything about this paper",
            height=120,
            label_visibility="collapsed"
        )
        
        # Get answer button
        if st.button("💭 Get Answer", use_container_width=True):
            if question:
                with st.spinner("Answering your question..."):
                    answer = st.session_state.chatbot.ask_about_paper(question)
                st.info(answer)
            else:
                st.warning("Please enter a question!")
        
        st.divider()
        
        # Generate Q&A
        st.subheader("📊 Auto-Generate Q&A")
        if st.button("🤖 Generate Key Questions & Answers", use_container_width=True):
            with st.spinner("Generating Q&A..."):
                qa = st.session_state.chatbot.get_qa(selected_paper)
            
            for q, a in qa.items():
                st.markdown(f"**{q}**")
                st.write(a)
                st.write("")
    else:
        st.error("❌ No papers selected!")
        st.write("Go to Search tab and select papers first.")

# ========================================================================
# TAB 5: ANALYTICS
# ========================================================================

with tab5:
    st.header("📊 Analytics & Statistics")
    
    # Counter in Analytics tab
    if st.session_state.selected_papers:
        st.success(f"✅ {len(st.session_state.selected_papers)} Paper(s) Selected")
    
    st.write("")
    
    # Get general statistics
    stats = st.session_state.chatbot.get_statistics()
    
    # Display metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Papers Loaded", stats['papers_loaded'])
    with col2:
        st.metric("Searches Done", stats['searches_performed'])
    with col3:
        st.metric("Conversations", stats['conversations'])
    
    st.divider()
    
    # Index statistics
    st.subheader("Index Statistics")
    index_stats = stats['index_stats']
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Papers in Index", index_stats['total_papers'])
    with col2:
        st.metric("Embedding Dimension", index_stats['embedding_dimension'])
    
    st.divider()
    
    # Selected papers summary
    if st.session_state.selected_papers:
        st.subheader("Selected Papers Summary")
        
        for idx, paper in enumerate(st.session_state.selected_papers, 1):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric(f"Paper {idx} Authors", len(paper.get('authors', [])))
            with col2:
                st.write(f"**{paper['arxiv_id']}**")
                st.caption(paper['title'][:50] + "...")
            with col3:
                st.write(f"Published: {paper.get('published', 'N/A')[:10]}")

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption("arXiv Expert Chatbot | Task 4 | Elevance Skills Internship")
