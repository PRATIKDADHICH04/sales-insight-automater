"""
Sales Insight Automator - Backend API
FastAPI application for processing sales data and generating AI-powered summaries.
"""

import logging
import os
from io import BytesIO

import pandas as pd
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from email_service import send_email
from summarizer import generate_summary

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("sales-insight")

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTENSIONS = {".csv", ".xlsx"}

# ---------------------------------------------------------------------------
# App initialisation
# ---------------------------------------------------------------------------
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="Sales Insight Automator API",
    description="Upload a CSV/XLSX sales dataset and receive an AI-generated executive summary via email.",
    version="1.0.0",
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _validate_file(file: UploadFile, contents: bytes) -> None:
    """Validate uploaded file type and size."""
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type '{ext}'. Only .csv and .xlsx are accepted.",
        )
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds the {MAX_FILE_SIZE // (1024 * 1024)} MB size limit.",
        )


def _parse_dataset(file: UploadFile, contents: bytes) -> pd.DataFrame:
    """Parse CSV or XLSX bytes into a DataFrame."""
    ext = os.path.splitext(file.filename or "")[1].lower()
    try:
        if ext == ".csv":
            df = pd.read_csv(BytesIO(contents))
        else:
            df = pd.read_excel(BytesIO(contents), engine="openpyxl")
    except Exception as exc:
        logger.error("Failed to parse file: %s", exc)
        raise HTTPException(status_code=400, detail=f"Unable to parse file: {exc}")
    return df


def _compute_statistics(df: pd.DataFrame) -> dict:
    """Compute basic sales statistics from the DataFrame."""
    stats: dict = {}

    # Revenue -----------------------------------------------------------
    revenue_col = _find_column(df, ["revenue", "total_revenue", "sales", "amount"])
    if revenue_col:
        stats["total_revenue"] = float(df[revenue_col].sum())
    else:
        stats["total_revenue"] = None

    # Units sold --------------------------------------------------------
    units_col = _find_column(df, ["units_sold", "units", "quantity", "qty"])
    if units_col:
        stats["total_units_sold"] = int(df[units_col].sum())
    else:
        stats["total_units_sold"] = None

    # Best region -------------------------------------------------------
    region_col = _find_column(df, ["region", "area", "territory", "location"])
    if region_col and revenue_col:
        best_region = df.groupby(region_col)[revenue_col].sum().idxmax()
        stats["best_performing_region"] = str(best_region)
    else:
        stats["best_performing_region"] = None

    # Best category -----------------------------------------------------
    cat_col = _find_column(df, ["category", "product_category", "product_type", "type"])
    if cat_col and revenue_col:
        best_cat = df.groupby(cat_col)[revenue_col].sum().idxmax()
        stats["best_product_category"] = str(best_cat)
    else:
        stats["best_product_category"] = None

    return stats


def _find_column(df: pd.DataFrame, candidates: list[str]) -> str | None:
    """Return the first matching column name (case-insensitive)."""
    lower_cols = {c.lower().strip(): c for c in df.columns}
    for candidate in candidates:
        if candidate in lower_cols:
            return lower_cols[candidate]
    return None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/health", tags=["Health"])
async def health_check():
    """Basic health-check endpoint."""
    return {"status": "healthy"}


@app.post("/upload", tags=["Upload"])
@limiter.limit("10/minute")
async def upload_file(
    request: Request,
    file: UploadFile = File(..., description="CSV or XLSX sales dataset"),
    email: str = Form(..., description="Recipient email address"),
):
    """
    Upload a sales dataset and receive an AI-generated executive summary via email.

    1. Validates file type & size
    2. Parses dataset with pandas
    3. Computes basic statistics
    4. Sends data to Gemini LLM for summary generation
    5. Emails the summary to the provided address
    6. Returns JSON response
    """
    logger.info("Received upload request – file=%s, email=%s", file.filename, email)

    # --- 1. Read & validate ---
    contents = await file.read()
    _validate_file(file, contents)

    # --- 2. Parse dataset ---
    df = _parse_dataset(file, contents)
    logger.info("Parsed dataset: %d rows × %d columns", len(df), len(df.columns))

    # --- 3. Compute statistics ---
    stats = _compute_statistics(df)
    logger.info("Computed statistics: %s", stats)

    # --- 4 & 5. Generate summary via LLM ---
    try:
        summary = await generate_summary(df, stats)
        logger.info("AI summary generated successfully (%d chars)", len(summary))
    except Exception as exc:
        logger.error("Summary generation failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"AI summary generation failed: {exc}")

    # --- 6. Send email ---
    try:
        send_email(recipient=email, subject="Sales Insight Summary", body=summary)
        logger.info("Email sent to %s", email)
    except Exception as exc:
        logger.error("Email dispatch failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Failed to send email: {exc}")

    # --- 7. Return response ---
    return {
        "status": "success",
        "message": f"Executive summary sent to {email}",
        "statistics": stats,
        "summary": summary,
    }
