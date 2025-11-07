from typing import TypedDict, List, Dict
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langchain_core.runnables import RunnableLambda
from langgraph.graph import StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from app.prompts import SYSTEM_PROMPT
from app.search.hybrid import hybrid_search, search_related_issues

# --- Agent State ---
class AgentState(TypedDict):
    messages: List[BaseMessage]
    retrieved_issues: List[dict]

# --- LLM Setup ---
llm = ChatOpenAI(model="gpt-4o", temperature=0)

# --- Respond Node ---
def respond_fn(state: AgentState) -> AgentState:
    system_prompt = SystemMessage(content=SYSTEM_PROMPT)
    all_messages = [system_prompt] + state["messages"]

    print("======== Combined Input to LLM ========")
    for msg in all_messages:
        print(f"{msg.type.upper()}: {msg.content}")
    print("======== End of Input ========")

    response = llm.invoke(all_messages)
    print("LLM Response Content:", response.content)

    return {
        "messages": state["messages"] + [response],
        "retrieved_issues": state["retrieved_issues"]
    }

respond = RunnableLambda(respond_fn)

# --- Tool Node ---
tool_node = ToolNode(tools=[search_related_issues])

# --- Graph Builder ---
def build_agent():
    workflow = StateGraph(AgentState)
    workflow.add_node("respond", respond)
    workflow.add_node("tools", tool_node)
    workflow.set_entry_point("respond")
    workflow.add_conditional_edges("respond", tools_condition)
    workflow.add_edge("tools", "respond")
    workflow.set_finish_point("respond")
    return workflow.compile()

# Agent Runner 
def run_agent(user_query: str, history: List[BaseMessage]) -> Dict:
    graph = build_agent()

    # 1. Hybrid Search
    top_matches = hybrid_search(user_query, top_k=5)
    
    print("DEBUG: Top matches found:", len(top_matches))
    for i, match in enumerate(top_matches):
        print(f"Match {i+1}: {match.get('issue_key')} | Score: {match.get('score')}")


    similar_issues_text = "\n\n".join([
        f"""Issue ID: {match.get("issue_key", f"Issue-{i+1}")}\nSummary: {match.get("summary")}\nRoot Cause: {match.get("root_cause")}\nResolution: {match.get("resolution")}\nPermanent Solution: {match.get("solution")}\n---"""
        for i, match in enumerate(top_matches)
    ])

    # 2. Combine Input for LLM
    combined_input = f"""User Description: {user_query}

Top 5 Similar Issues:
{similar_issues_text}

Now, based on the above information, generate a concise  Final Diagnostic Report with possible root cause, recommendations, and resolution steps if applicable.
"""

    input_state = {
        "messages": history + [HumanMessage(content=combined_input)],
        "retrieved_issues": top_matches
    }

    # 3. Invoke Agent Graph
    result = graph.invoke(input_state)
    messages = result["messages"]

  
    final_prompt_index = next(
        (i for i, msg in reversed(list(enumerate(messages)))
         if isinstance(msg, HumanMessage) and "Top 5 Similar Issues" in msg.content),
        None
    )

    if final_prompt_index is not None:
        final_response = next(
            (msg.content for msg in messages[final_prompt_index + 1:]
             if isinstance(msg, AIMessage)),
            ""
        )
    else:
        final_response = ""

    return {
        "messages": messages,
        "final_report": final_response,
        "top_matches": top_matches
    }


