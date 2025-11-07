# mcp.py
import pandas as pd

def load_and_generate_mcp(file_path: str):
    df = pd.read_excel(file_path)

    # Fill NaNs with empty strings to avoid errors
    df = df.fillna("")

    mcp_data = []

    for _, row in df.iterrows():
        
        issue_id = row.get("Issue Key", "") 
        summary = row.get("Summary", "")
        description = row.get("Detailed Description", "")
        root_cause = row.get("Root Cause", "")
        steps = row.get("Steps To Reproduce", "")
        resolution = row.get("Resolution Steps", "")
        solution = row.get("Permanent Solution", "")
        patch = row.get("Patch Detail", "")
        mcp_string = f"""Issue Summary: {summary}

Issue Description: {description}

Root Cause: {root_cause}

Steps to Reproduce: {steps}

Resolution Steps: {resolution}

Permanent Solution: {solution}

Patch Detail: {patch}
"""

        mcp_data.append({
        "issue_id": issue_id,
        "summary": summary,
        "description": description,
        "root_cause": root_cause,
        "solution": solution,
        "mcp": mcp_string.strip()
    })

    return mcp_data
