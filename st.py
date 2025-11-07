import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage
from app.agent.agent_runner import run_agent

# Streamlit config
st.set_page_config(page_title="Issue Chatbot", layout="wide")
st.title(" Issue Diagnostic Assistant")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        AIMessage(content="Hello! I'm your issue assistant.\n\nYou can ask me about known problems in CMS, Ascent, or other systems.")
    ]

if "top_matches" not in st.session_state:
    st.session_state.top_matches = []

if "final_report" not in st.session_state:
    st.session_state.final_report = ""

if "selected_system_filter" not in st.session_state:
    st.session_state.selected_system_filter = "All"

if "selected_region_filter" not in st.session_state:
    st.session_state.selected_region_filter = "All"

if "selected_product_filter" not in st.session_state:
    st.session_state.selected_product_filter = "All"

if "selected_priority_filter" not in st.session_state:
    st.session_state.selected_priority_filter = "All"

# Show chat history
for msg in st.session_state.messages:
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.markdown(msg.content)

# Handle user input
user_input = st.chat_input("Ask about your issue...")

if user_input:
    st.session_state.messages.append(HumanMessage(content=user_input))

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.spinner("Thinking..."):
        response = run_agent(user_input, st.session_state.messages[:-1])

        # Unpack and store results
        st.session_state.messages.append(AIMessage(content=" Final Diagnostic Report generated. See below."))
        st.session_state.top_matches = response.get("top_matches", [])
        st.session_state.final_report = response.get("final_report", "")
        st.session_state.selected_system_filter = "All"
        st.session_state.selected_region_filter = "All"
        st.session_state.selected_product_filter = "All"
        st.session_state.selected_priority_filter = "All" 

        with st.chat_message("assistant"):
            st.markdown("Final Diagnostic Report generated. Please check below.")

# Sidebar: Filters + Top Matches
with st.sidebar:
    st.markdown("<h3 style='margin-bottom: 15px;'>Top Matches</h3>", unsafe_allow_html=True)

    # Enhanced Filter Selection
    st.markdown("**Filters:**")
    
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
    
    # Priority Filter
    priority_options = ["All", "1 (Highest)", "2", "3", "4", "5", "6-10 (Lower)", "High Priority Only"]
    priority_filter = st.selectbox(
        "Filter by Priority", 
        priority_options, 
        index=priority_options.index(st.session_state.selected_priority_filter)
    )
    st.session_state.selected_priority_filter = priority_filter

    # Enhanced system detection logic
    for match in st.session_state.top_matches:
        if not match.get("system") or match["system"] == "Unknown":
            summary_text = match.get("summary", "").upper()
            description_text = match.get("description", "").upper()
            combined_text = f"{summary_text} {description_text}"
            
            if "CMS" in combined_text:
                match["system"] = "CMS"
            elif "WFS" in combined_text:
                match["system"] = "WFS"
            elif "ASCENT" in combined_text:
                match["system"] = "Ascent"
            else:
                match["system"] = "Other"
        
        # Enhanced region detection based on enhanced dataset
        if not match.get("region"):
            # Use explicit region from metadata if available
            explicit_region = match.get("region", "")
            if explicit_region and explicit_region.upper() not in ["NAN", "NONE", ""]:
                match["region"] = explicit_region
            else:
                # Fallback to keyword detection based on enhanced dataset patterns
                summary_text = match.get("summary", "").upper()
                customer_ref = match.get("customer_reference_number", "").upper()
                
                # Enhanced region detection based on your actual data patterns
                if any(region in summary_text for region in ["BMW CHINA", "BMW"]):
                    match["region"] = "BMW China"
                elif any(region in summary_text for region in ["DFS INDIA", "INDIA"]):
                    match["region"] = "DFS India"
                elif any(region in summary_text for region in ["MB MALAYSIA", "MALAYSIA"]):
                    match["region"] = "MB Malaysia"
                elif any(region in summary_text for region in ["MB THAILAND", "THAILAND"]):
                    match["region"] = "MB Thailand"
                elif any(region in summary_text for region in ["MB JAPAN", "JAPAN"]):
                    match["region"] = "MB Japan"
                elif any(region in summary_text for region in ["MB SINGAPORE", "SINGAPORE"]):
                    match["region"] = "MB Singapore"
                elif any(region in summary_text for region in ["MB HONG KONG", "HONG KONG"]):
                    match["region"] = "MB Hong Kong"
                elif any(region in summary_text for region in ["MB CHINA", "CHINA"]):
                    match["region"] = "MB China"
                elif any(region in summary_text for region in ["GSAFC CHINA"]):
                    match["region"] = "GSAFC China"
                elif any(region in summary_text for region in ["MB KOREA", "KOREA"]):
                    match["region"] = "MB Korea"
                elif any(region in summary_text for region in ["MB AU", "AUSTRALIA"]):
                    match["region"] = "MB AU"
                elif any(region in summary_text for region in ["FORD CHINA"]):
                    match["region"] = "Ford China"
                elif any(region in summary_text for region in ["OTO INDONESIA", "INDONESIA"]):
                    match["region"] = "OTO Indonesia"
                elif any(region in summary_text for region in ["KUBOTA NZ", "NEW ZEALAND"]):
                    match["region"] = "Kubota NZ"
                elif any(region in summary_text for region in ["MAPLE AU"]):
                    match["region"] = "Maple AU"
                else:
                    match["region"] = "Other"
        
        # Enhanced product detection based on enhanced dataset (simplified)
        if not match.get("product"):
            # Use explicit product from metadata if available
            explicit_product = match.get("product", "")
            if explicit_product and explicit_product.upper() not in ["NAN", "NONE", ""]:
                match["product"] = explicit_product
            else:
                # Fallback to keyword detection based on enhanced dataset patterns
                summary_text = match.get("summary", "").upper()
                description_text = match.get("description", "").upper()
                combined_text = f"{summary_text} {description_text}"
                
                # Simplified product detection based on your actual data patterns
                if any(product in combined_text for product in ["RETAIL"]):
                    match["product"] = "Retail"
                elif any(product in combined_text for product in ["WHOLESALE"]):
                    match["product"] = "Wholesale"
                elif any(product in combined_text for product in ["COMPLETE SUITE"]):
                    match["product"] = "Complete Suite"
                else:
                    match["product"] = "Retail"  # Default to Retail as it's the majority

    # Apply multiple filters
    filtered_matches = st.session_state.top_matches
    
    if system_filter != "All":
        filtered_matches = [m for m in filtered_matches if m.get("system", "").upper() == system_filter.upper()]
    
    if region_filter != "All":
        filtered_matches = [m for m in filtered_matches if m.get("region", "").upper() == region_filter.upper()]
    
    if product_filter != "All":
        filtered_matches = [m for m in filtered_matches if m.get("product", "").upper() == product_filter.upper()]
    
    # Apply priority filter
    if priority_filter != "All":
        if priority_filter == "High Priority Only":
            # Filter by is_high_priority flag
            filtered_matches = [m for m in filtered_matches if m.get("is_high_priority", False) is True]
        else:
            # Helper function to normalize priority value
            def normalize_priority(priority_val):
                if priority_val is None or priority_val == "":
                    return None
                try:
                    return float(priority_val)
                except (ValueError, TypeError):
                    return None
            
            if priority_filter == "1 (Highest)":
                filtered_matches = [m for m in filtered_matches if normalize_priority(m.get("priority")) == 1.0]
            elif priority_filter == "2":
                filtered_matches = [m for m in filtered_matches if normalize_priority(m.get("priority")) == 2.0]
            elif priority_filter == "3":
                filtered_matches = [m for m in filtered_matches if normalize_priority(m.get("priority")) == 3.0]
            elif priority_filter == "4":
                filtered_matches = [m for m in filtered_matches if normalize_priority(m.get("priority")) == 4.0]
            elif priority_filter == "5":
                filtered_matches = [m for m in filtered_matches if normalize_priority(m.get("priority")) == 5.0]
            elif priority_filter == "6-10 (Lower)":
                # Filter for priorities 6-10
                filtered_matches = [m for m in filtered_matches if normalize_priority(m.get("priority")) is not None and 6.0 <= normalize_priority(m.get("priority")) <= 10.0]

    if filtered_matches:
        for idx, match in enumerate(filtered_matches):
            if isinstance(match, dict):
                score = match.get("score", "N/A")
                try:
                    score = f"{float(score):.5f}"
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
                priority = match.get("priority")
                try:
                    if priority is not None and priority != "":
                        priority_display = f"{int(float(priority))}"
                    else:
                        priority_display = "N/A"
                except (ValueError, TypeError):
                    priority_display = "N/A"
                is_high_priority = match.get("is_high_priority", False)
                priority_indicator = " 🔴 HIGH" if is_high_priority else ""

                st.markdown(
                f"""
                <div style='font-size: 13px; line-height: 1.5; margin-bottom: 10px; font-family: monospace;'>
                    <strong>Issue ID:</strong> {issue_id}<br>
                    <strong>Customer Ref:</strong> <span style='font-weight: normal'>{customer_ref}</span><br>
                    <strong>System:</strong> <span style='font-weight: normal'>{system}</span><br>
                    <strong>Region:</strong> <span style='font-weight: normal'>{region}</span><br>
                    <strong>Product:</strong> <span style='font-weight: normal'>{product}</span><br>
                    <strong>Priority:</strong> <span style='font-weight: normal'>{priority_display}{priority_indicator}</span><br>
                    <strong>Score:</strong> <span style='font-weight: normal'>{score}</span><br>
                    <strong>Summary:</strong> <span style='font-weight: normal'>{summary.strip()}</span><br>
                    <strong>Root Cause:</strong> <span style='font-weight: normal'>{root_cause.strip()}</span><br>
                    <strong>Resolution:</strong> <span style='font-weight: normal'>{resolution.strip()}</span>
                </div>
                <hr style='margin: 8px 0;' />
                """,
                unsafe_allow_html=True
            )

    else:
        st.markdown("No matches found for this filter.")

# Final Diagnostic Report 
if st.session_state.final_report:
    st.markdown("###  Final Diagnostic Report")
    st.info(st.session_state.final_report)


