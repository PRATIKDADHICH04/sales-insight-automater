"""
AI Summarizer – Groq Llama3 integration.
Generates a professional executive summary from sales data.
"""

import os
import logging
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("sales-insight.summarizer")

# ---------------------------------------------------------------------------
# Groq configuration
# ---------------------------------------------------------------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL_NAME = "llama-3.3-70b-versatile"

# Lazy client – only created when actually needed (avoids crash at import)
_client = None


def _get_client():
    """Return a Groq client, creating it on first use."""
    global _client
    if _client is None:
        from groq import Groq
        _client = Groq(api_key=GROQ_API_KEY)
    return _client


def _build_prompt(df: pd.DataFrame, stats: dict) -> str:
    """Build a structured prompt for the LLM."""

    sample_rows = df.head(15).to_string(index=False)
    columns = ", ".join(df.columns.tolist())

    return f"""
You are a senior business analyst. Based on the sales dataset described below,
generate a professional executive summary suitable for C-level stakeholders.

### Dataset Overview
- Rows: {len(df)}
- Columns: {columns}

### Computed Statistics
- Total Revenue: {stats.get('total_revenue', 'N/A')}
- Total Units Sold: {stats.get('total_units_sold', 'N/A')}
- Best Performing Region: {stats.get('best_performing_region', 'N/A')}
- Best Product Category: {stats.get('best_product_category', 'N/A')}

### Sample Data
{sample_rows}

---

Your summary MUST include the following sections:

1. Revenue Trends – Highlight key revenue patterns.
2. Regional Performance – Identify best & worst performing regions.
3. Product Insights – Analyse top categories/products.
4. Actionable Recommendations – Provide 3–5 data-driven recommendations.

Write in a clear, concise, professional tone.
Use bullet points where appropriate.
Do NOT include raw data tables.
"""


async def generate_summary(df: pd.DataFrame, stats: dict) -> str:
    """Call Groq Llama3 to generate an executive summary."""

    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is not set. Please add it to your .env file."
        )

    prompt = _build_prompt(df, stats)

    logger.info("Sending prompt to Groq model '%s'", MODEL_NAME)

    try:
        client = _get_client()
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": "You are an expert business data analyst."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.4
        )

        summary = response.choices[0].message.content

    except Exception as exc:
        logger.error("Groq API error: %s", exc)
        raise RuntimeError(f"Groq API call failed: {exc}") from exc

    return summary