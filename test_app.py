#!/usr/bin/env python3
"""
Test version of the Streamlit app for testing filtering functionality
without requiring MongoDB or OpenAI API keys
"""

import streamlit as st
import pandas as pd
import random

# Streamlit config
st.set_page_config(page_title="Issue Chatbot - Test Mode", layout="wide")
st.title("🔧 Issue Diagnostic Assistant - Test Mode")

# Load the enhanced dataset for testing
@st.cache_data
def load_test_data():
    try:
        df = pd.read_csv('enhanced_data_summary.csv', low_memory=False)
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I'm your issue assistant in test mode.\n\nYou can test the filtering functionality with the enhanced dataset."}
    ]

if "top_matches" not in st.session_state:
    st.session_state.top_matches = []

if "selected_system_filter" not in st.session_state:
    st.session_state.selected_system_filter = "All"

if "selected_region_filter" not in st.session_state:
    st.session_state.selected_region_filter = "All"

if "selected_product_filter" not in st.session_state:
    st.session_state.selected_product_filter = "All"

# Load data
df = load_test_data()

if df is not None:
    st.success(f"✅ Loaded {len(df):,} issues from enhanced dataset")
    
    # Show chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    
    # Test search functionality
    user_input = st.chat_input("Test search functionality...")
    
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        with st.chat_message("user"):
            st.markdown(user_input)
        
        # Simulate search results
        with st.spinner("Searching..."):
            # Filter data based on search query
            search_results = df[
                df['Summary'].str.contains(user_input, case=False, na=False) |
                df['Detailed Description'].str.contains(user_input, case=False, na=False)
            ].head(10)
            
            # Convert to match format
            matches = []
            for idx, row in search_results.iterrows():
                matches.append({
                    "issue_key": row.get('Issue Key', f'Issue-{idx}'),
                    "summary": row.get('Summary', 'N/A'),
                    "description": row.get('Detailed Description', 'N/A'),
                    "root_cause": row.get('Root Cause', 'N/A'),
                    "resolution": row.get('Resolution Steps', 'N/A'),
                    "customer_reference_number": row.get('Customer Reference Number', 'N/A'),
                    "region": row.get('Region', 'Unknown'),
                    "product": row.get('Product', 'Unknown'),
                    "system": "CMS" if "CMS" in str(row.get('Summary', '')).upper() else "Other",
                    "score": round(random.uniform(0.7, 0.95), 4)
                })
            
            st.session_state.top_matches = matches
            
            response = f"Found {len(matches)} matching issues for '{user_input}'"
            st.session_state.messages.append({"role": "assistant", "content": response})
            
            with st.chat_message("assistant"):
                st.markdown(response)
    
    # Sidebar: Filters + Top Matches
    with st.sidebar:
        st.markdown("<h3 style='margin-bottom: 15px;'>🔍 Filter Testing</h3>", unsafe_allow_html=True)
        
        # Enhanced Filter Selection
        st.markdown("**Test Filters:**")
        
        # System Filter
        system_options = ["All", "CMS", "WFS", "Ascent", "Other"]
        system_filter = st.selectbox(
            "Filter by System", 
            system_options, 
            index=system_options.index(st.session_state.selected_system_filter)
        )
        st.session_state.selected_system_filter = system_filter
        
        # Region Filter - Updated based on enhanced dataset
        region_options = ["All", "BMW China", "DFS India", "MB Malaysia", "MB Thailand", "MB Japan", "MB Singapore", 
                         "MB Hong Kong", "MB China", "GSAFC China", "MB Korea", "MB AU", "Ford China", "OTO Indonesia", 
                         "Kubota NZ", "Maple AU", "Other"]
        region_filter = st.selectbox(
            "Filter by Region", 
            region_options, 
            index=region_options.index(st.session_state.selected_region_filter)
        )
        st.session_state.selected_region_filter = region_filter
        
        # Product Filter - Updated based on enhanced dataset (simplified to 3 main categories)
        product_options = ["All", "Retail", "Wholesale", "Complete Suite"]
        product_filter = st.selectbox(
            "Filter by Product", 
            product_options, 
            index=product_options.index(st.session_state.selected_product_filter)
        )
        st.session_state.selected_product_filter = product_filter
        
        # Apply multiple filters
        filtered_matches = st.session_state.top_matches
        
        if system_filter != "All":
            filtered_matches = [m for m in filtered_matches if m.get("system", "").upper() == system_filter.upper()]
        
        if region_filter != "All":
            filtered_matches = [m for m in filtered_matches if m.get("region", "").upper() == region_filter.upper()]
        
        if product_filter != "All":
            filtered_matches = [m for m in filtered_matches if m.get("product", "").upper() == product_filter.upper()]
        
        # Display filtered results
        st.markdown(f"**Filtered Results: {len(filtered_matches)} issues**")
        
        if filtered_matches:
            for idx, match in enumerate(filtered_matches):
                if isinstance(match, dict):
                    score = match.get("score", "N/A")
                    try:
                        score = f"{float(score):.4f}"
                    except:
                        score = "N/A"
                    
                    issue_id = match.get("issue_key", f"Issue-{idx+1}")
                    summary = match.get("summary", "N/A")
                    root_cause = match.get("root_cause", "N/A")
                    resolution = match.get("resolution", "N/A")
                    customer_ref = match.get("customer_reference_number", "N/A")
                    system = match.get("system", "Unknown")
                    region = match.get("region", "Unknown")
                    product = match.get("product", "Unknown")
                    
                    st.markdown(
                    f"""
                    <div style='font-size: 12px; line-height: 1.4; margin-bottom: 8px; font-family: monospace; border: 1px solid #ddd; padding: 8px; border-radius: 4px;'>
                        <strong>Issue ID:</strong> {issue_id}<br>
                        <strong>Customer Ref:</strong> {customer_ref}<br>
                        <strong>System:</strong> {system}<br>
                        <strong>Region:</strong> {region}<br>
                        <strong>Product:</strong> {product}<br>
                        <strong>Score:</strong> {score}<br>
                        <strong>Summary:</strong> {summary[:50]}...<br>
                        <strong>Root Cause:</strong> {root_cause[:30]}...<br>
                        <strong>Resolution:</strong> {resolution[:30]}...
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        
        else:
            st.markdown("No matches found for current filters.")
    
    # Main content area - show dataset statistics
    st.markdown("### 📊 Dataset Statistics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Issues", f"{len(df):,}")
        st.metric("Unique Regions", df['Region'].nunique())
    
    with col2:
        st.metric("Unique Products", df['Product'].nunique())
        st.metric("Unique Customers", df['Customer Reference Number'].nunique())
    
    with col3:
        st.metric("Date Range", "2016-2025")
        st.metric("CMS Issues", len(df[df['Summary'].str.contains('CMS', case=False, na=False)]))
    
    # Show sample data
    st.markdown("### 📋 Sample Data")
    st.dataframe(df[['Issue Key', 'Summary', 'Region', 'Product', 'Customer Reference Number']].head(10))
    
    # Test instructions
    st.markdown("### 🧪 Testing Instructions")
    st.markdown("""
    1. **Test Search**: Try searching for terms like "CMS", "credit", "authentication"
    2. **Test Filters**: Use the sidebar filters to narrow down results
    3. **Test Combinations**: Try different filter combinations
    4. **Verify Data**: Check that regions, products, and customer references are correct
    """)

else:
    st.error("❌ Could not load the enhanced dataset. Please ensure 'enhanced_data_summary.csv' is in the project directory.")
