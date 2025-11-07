import pandas as pd
from app.core.logger import logger
import asyncio

def safe_get(row, key):
    value = row.get(key, "")
    if pd.isna(value) or str(value).strip().lower() in {"nan", "none"}:
        return ""
    return str(value).strip()

async def load_and_generate(path: str) -> list[dict]:
    return await asyncio.to_thread(_load_and_generate_sync, path)

def _load_and_generate_sync(path: str) -> list[dict]:
    try:
        # Handle both Excel and CSV files
        if path.endswith('.csv'):
            df = pd.read_csv(path, low_memory=False)
        else:
            df = pd.read_excel(path)

        # Replace NaN with None
        df = df.where(pd.notnull(df), None)

        # Replace NaT in datetime columns with None
        for col in df.select_dtypes(include=["datetime"]).columns:
            df[col] = df[col].where(df[col].notna(), None)

        docs = []

        for _, row in df.iterrows():
            # Create cleaned page content
            page_content = "\n".join([
                f"Issue Summary: {safe_get(row, 'Summary')}",
                f"Issue Description: {safe_get(row, 'Detailed Description')}",
                
            ]).strip()

            # Clean metadata
            full_metadata = row.to_dict()

            # Exclude the following fields from metadata
            exclude_fields = [
                "Summary",
                "Detailed Description",
                
            ]
            for field in exclude_fields:
                full_metadata.pop(field, None)

            metadata = {
                k.strip().replace(" ", "_").lower(): (
                    None if pd.isna(v) or str(v) == "NaT" else v
                )
                for k, v in full_metadata.items()
            }

            docs.append({
                "text": page_content,
                "metadata": metadata
            })

        return docs

    except Exception as e:
        logger.exception(f"Error loading file: {e}")
        return []
