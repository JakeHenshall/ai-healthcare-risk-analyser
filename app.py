"""
AI Healthcare Risk Analyser - AI-Built Healthcare Analytics Tool
Built in 30 minutes using AI assistance to demonstrate rapid prototyping capabilities.

This tool analyses healthcare claim patterns to identify risk hotspots across:
- Consultants, hospitals, and medical devices
- Consultant-hospital pairs
- Device-issue type correlations
"""

from __future__ import annotations
import io
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd
from dateutil.relativedelta import relativedelta
from fastapi import FastAPI, UploadFile, File, Query, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.trustedhost import TrustedHostMiddleware

# Configuration
BASE_DIR = Path(__file__).parent.resolve()
STATIC_DIR = BASE_DIR / "static"
REPORTS_DIR = BASE_DIR / "pattern_reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Security Configuration
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB limit
ALLOWED_FILE_EXTENSIONS = {".csv"}
MAX_ROWS_LIMIT = 50000  # Prevent memory exhaustion

# Analytics Configuration
TODAY = datetime(2025, 9, 23)  # Fixed for reproducibility
RECENT_WINDOW_MONTHS = 12
RECENT_SINCE = TODAY - relativedelta(months=RECENT_WINDOW_MONTHS)
ADVERSE_OUTCOMES = {"lost"}  # Outcomes considered adverse
SEVERITY_MIN, SEVERITY_MAX = 1.0, 5.0  # Expected severity range
TOP_N = 10  # Number of top results to return to UI

# Unknown value handling
ALLOW_UNKNOWN = True  # Keep rows with missing entities but label them
UNKNOWN_LABEL = "Unknown"

# Sample data for demonstration
SAMPLE_CSV = """claim_id,date,hospital,consultant,device,issue_type,outcome,severity
C-1001,2024-03-12,North West General,Dr Alice Smith,AcmeHip-Plus,Implant failure,settled,4
C-1002,2024-05-09,North West General,Dr Alice Smith,AcmeHip-Plus,Post-op infection,won,3
C-1003,2024-07-18,North West General,Dr Alice Smith,AcmeHip-Plus,Implant failure,lost,5
C-1004,2024-11-02,North West General,Dr Alice Smith,AcmeHip-Plus,Surgical error,settled,4
C-1005,2025-02-14,North West General,Dr Alice Smith,AcmeHip-Plus,Implant failure,settled,5

C-2001,2023-12-01,City Hospital,Dr Ben Zhao,MediPump-X,Device recall,won,2
C-2002,2024-02-22,City Hospital,Dr Ben Zhao,MediPump-X,Device recall,won,2
C-2003,2024-06-05,City Hospital,Dr Ben Zhao,MediPump-X,Device failure,settled,3
C-2004,2024-09-29,City Hospital,Dr Ben Zhao,MediPump-X,Device failure,settled,3
C-2005,2025-01-11,City Hospital,Dr Ben Zhao,MediPump-X,Device failure,ongoing,4

C-3001,2024-01-17,Riverbank Clinic,Dr Cara Leigh,StentLite,Stent migration,won,3
C-3002,2024-04-30,Riverbank Clinic,Dr Cara Leigh,StentLite,Stent migration,won,2
C-3003,2024-08-12,Riverbank Clinic,Dr Cara Leigh,StentLite,Stent fracture,settled,4
C-3004,2025-03-20,Riverbank Clinic,Dr Cara Leigh,StentLite,Stent fracture,ongoing,3

C-4001,2023-10-06,Midlands Trust,Dr Dan Patel,,Misdiagnosis,settled,4
C-4002,2024-03-19,Midlands Trust,Dr Dan Patel,,Delayed treatment,won,3
C-4003,2024-07-21,Midlands Trust,Dr Dan Patel,,Misdiagnosis,won,5
C-4004,2025-02-02,Midlands Trust,Dr Dan Patel,,Medication error,ongoing,4

C-5001,2024-02-10,North West General,Dr Eve Nolan,AcmeHip-Plus,Implant failure,settled,4
C-5002,2024-05-22,North West General,Dr Eve Nolan,AcmeHip-Plus,Surgical error,won,3
C-5003,2024-09-15,North West General,Dr Eve Nolan,AcmeHip-Plus,Post-op infection,settled,4
C-5004,2025-04-01,North West General,Dr Eve Nolan,AcmeHip-Plus,Implant failure,ongoing,5

C-6001,2024-06-02,City Hospital,Dr Ben Zhao,MediPump-X,Battery failure,settled,3
C-6002,2025-03-07,City Hospital,Dr Ben Zhao,MediPump-X,Battery failure,ongoing,4

C-7001,2024-10-03,City Hospital,,StentLite,Stent migration,settled,2
C-7002,2025-01-19,City Hospital,,StentLite,Stent migration,won,3
C-7003,2025-04-12,City Hospital,,StentLite,Stent migration,ongoing,3

C-8001,2024-02-04,Midlands Trust,Dr Fiona Rahman,AcmeHip-Plus,Implant failure,settled,2
C-8002,2024-02-20,Midlands Trust,Dr Fiona Rahman,AcmeHip-Plus,Implant failure,settled,2
C-8003,2024-03-03,Midlands Trust,Dr Fiona Rahman,AcmeHip-Plus,Implant failure,won,3
C-8004,2024-07-28,Midlands Trust,Dr Fiona Rahman,AcmeHip-Plus,Post-op infection,settled,3
C-8005,2025-02-21,Midlands Trust,Dr Fiona Rahman,AcmeHip-Plus,Implant failure,ongoing,4
"""

# FastAPI Application Setup
app = FastAPI(
    title="AI Healthcare Risk Analyser",
    description="Healthcare claims analytics tool for risk pattern identification",
    version="1.0.0"
)

# CORS Configuration - Restrict in production!
ALLOWED_ORIGINS = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    # Add your production domains here
]

# Security middleware
app.add_middleware(
    TrustedHostMiddleware, 
    allowed_hosts=["localhost", "127.0.0.1"]  # Add your production domains when deploying
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,  # Never use ["*"] in production!
    allow_credentials=False,  # Only enable if you need authentication
    allow_methods=["GET", "POST"],  # Only allow needed methods
    allow_headers=["Content-Type"],  # Restrict headers
)

# Security headers middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "connect-src 'self'"
    )
    return response
app.mount("/reports", StaticFiles(directory=REPORTS_DIR, html=False), name="reports")
app.mount("/static", StaticFiles(directory=STATIC_DIR, html=True), name="static")


# Data Processing Functions
def validate_file_upload(file: UploadFile) -> None:
    """Validate uploaded file for security and size constraints."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Please select a file to upload")
    
    # Check file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_FILE_EXTENSIONS:
        raise HTTPException(
            status_code=400, 
            detail=f"Please upload a CSV file only. Your file type '{file_ext}' is not supported"
        )
    
    # Check file size (FastAPI doesn't provide this directly, so we'll check during read)
    if file.size and file.size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413, 
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024*1024)}MB"
        )

def load_claims_from_bytes(data: bytes) -> pd.DataFrame:
    """Load and validate claims data from uploaded bytes."""
    if len(data) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413, 
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024*1024)}MB"
        )
    
    try:
        df = pd.read_csv(io.BytesIO(data))
    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    except pd.errors.ParserError as e:
        raise HTTPException(status_code=400, detail="The CSV file format is invalid. Please check your file structure and try again")
    except Exception as e:
        raise HTTPException(status_code=400, detail="Unable to read the CSV file. Please ensure it's a valid CSV format")
    
    if len(df) > MAX_ROWS_LIMIT:
        raise HTTPException(
            status_code=413, 
            detail=f"Too many rows. Maximum allowed: {MAX_ROWS_LIMIT:,}"
        )
    
    return clean_df(df)

def load_sample_claims() -> pd.DataFrame:
    df = pd.read_csv(io.StringIO(SAMPLE_CSV))
    return clean_df(df)

def clean_df(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate the input DataFrame."""
    required_columns = [
        "claim_id", "date", "hospital", "consultant", 
        "device", "issue_type", "outcome", "severity"
    ]
    
    # Validate required columns exist
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise HTTPException(
            status_code=400, 
            detail=f"Missing required columns: {', '.join(missing)}"
        )
    
    # Check for completely empty DataFrame
    if df.empty:
        raise HTTPException(status_code=400, detail="The CSV file appears to be empty. Please upload a file with data")
    
    # Clean and convert data types with validation
    try:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        
        # Check for invalid dates
        invalid_dates = df["date"].isna().sum()
        if invalid_dates > 0:
            raise HTTPException(
                status_code=400, 
                detail=f"Found {invalid_dates} row(s) with invalid dates. Please use YYYY-MM-DD format (e.g., 2024-03-15)"
            )
        
        # Clean string columns
        for col in ["hospital", "consultant", "device", "issue_type", "outcome"]:
            df[col] = df[col].fillna("").astype(str).str.strip()
        
        # Validate and clean severity
        df["severity"] = pd.to_numeric(df["severity"], errors="coerce")
        invalid_severity = df["severity"].isna().sum()
        if invalid_severity > 0:
            raise HTTPException(
                status_code=400, 
                detail=f"Found {invalid_severity} row(s) with invalid severity scores. Severity must be a number between 1 and 5"
            )
        
        # Clamp severity to valid range
        df["severity"] = df["severity"].clip(SEVERITY_MIN, SEVERITY_MAX)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail="There was an error validating your data. Please check your CSV file format and try again")
    
    return df

# Helper Functions for Data Preparation
def _prep_entity_frame(df: pd.DataFrame, col: str) -> pd.DataFrame:
    d = df.copy()
    d[col] = d[col].fillna("").astype(str).str.strip()
    if ALLOW_UNKNOWN:
        d.loc[d[col] == "", col] = UNKNOWN_LABEL
    else:
        d = d[d[col] != ""]
    return d

def _prep_pair_frame(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    for col in ["consultant", "hospital"]:
        d[col] = d[col].fillna("").astype(str).str.strip()
    if ALLOW_UNKNOWN:
        d.loc[d["consultant"] == "", "consultant"] = UNKNOWN_LABEL
        d.loc[d["hospital"] == "", "hospital"] = UNKNOWN_LABEL
    else:
        d = d[(d["consultant"] != "") & (d["hospital"] != "")]
    return d

# Analytics Functions
def _normalize_series(x: pd.Series) -> pd.Series:
    mn = x.min()
    mx = x.max()
    if pd.isna(mn) or pd.isna(mx) or mx == mn:
        return pd.Series([0.0]*len(x), index=x.index)
    return (x - mn) / (mx - mn)

def entity_report(df: pd.DataFrame, entity_col: str, min_count: int = 3) -> pd.DataFrame:
    """Generate risk analysis report for a specific entity type (consultant, hospital, device)."""
    df = _prep_entity_frame(df, entity_col)
    grp = df.groupby(entity_col, dropna=False)
    
    # Calculate aggregated metrics
    agg = grp.agg(
        total_claims=("claim_id", "count"),
        avg_severity=("severity", "mean"),
        adverse_count=("outcome", lambda s: (s.astype(str).str.lower().isin(ADVERSE_OUTCOMES)).sum()),
        unique_issue_types=("issue_type", lambda s: s.replace("", pd.NA).dropna().nunique()),
        hospitals=("hospital", lambda s: s.replace("", pd.NA).dropna().nunique()),
        consultants=("consultant", lambda s: s.replace("", pd.NA).dropna().nunique()),
        devices=("device", lambda s: s.replace("", pd.NA).dropna().nunique()),
    ).reset_index().rename(columns={entity_col: "entity"})

    recent_mask = df["date"] >= RECENT_SINCE
    recent_counts = df[recent_mask].groupby(entity_col)["claim_id"].count().reindex(agg["entity"]).fillna(0).astype(int)
    agg["recent_12m"] = recent_counts.values

    agg["adverse_rate"] = (agg["adverse_count"] / agg["total_claims"]).fillna(0.0)

    n_total = _normalize_series(agg["total_claims"])
    n_recent = _normalize_series(agg["recent_12m"])
    clamped_sev = agg["avg_severity"].clip(SEVERITY_MIN, SEVERITY_MAX)
    n_sev = _normalize_series(clamped_sev)
    n_adv = _normalize_series(agg["adverse_rate"])
    agg["risk_score"] = (0.35 * n_total) + (0.30 * n_recent) + (0.20 * n_sev) + (0.15 * n_adv)

    out = agg[agg["total_claims"] >= min_count].sort_values("risk_score", ascending=False).reset_index(drop=True)
    return out[[ "entity","total_claims","recent_12m","avg_severity","adverse_count","adverse_rate",
                 "unique_issue_types","hospitals","consultants","devices","risk_score" ]]

def pair_report(df: pd.DataFrame, min_count: int = 3) -> pd.DataFrame:
    """Generate risk analysis for consultant-hospital pairs."""
    df_pair = _prep_pair_frame(df)
    df_pair["pair"] = df_pair["consultant"] + " @ " + df_pair["hospital"]
    grp = df_pair.groupby("pair", dropna=False)
    
    agg = grp.agg(
        total_claims=("claim_id", "count"),
        avg_severity=("severity", "mean"),
        adverse_count=("outcome", lambda s: (s.astype(str).str.lower().isin(ADVERSE_OUTCOMES)).sum()),
        unique_issue_types=("issue_type", lambda s: s.replace("", pd.NA).dropna().nunique()),
        devices=("device", lambda s: s.replace("", pd.NA).dropna().nunique()),
    ).reset_index().rename(columns={"pair": "entity"})

    recent_mask = df_pair["date"] >= RECENT_SINCE
    recent_counts = df_pair[recent_mask].groupby("pair")["claim_id"].count().reindex(agg["entity"]).fillna(0).astype(int)
    agg["recent_12m"] = recent_counts.values

    agg["adverse_rate"] = (agg["adverse_count"] / agg["total_claims"]).fillna(0.0)

    n_total = _normalize_series(agg["total_claims"])
    n_recent = _normalize_series(agg["recent_12m"])
    clamped_sev = agg["avg_severity"].clip(SEVERITY_MIN, SEVERITY_MAX)
    n_sev = _normalize_series(clamped_sev)
    n_adv = _normalize_series(agg["adverse_rate"])
    agg["risk_score"] = (0.35 * n_total) + (0.30 * n_recent) + (0.20 * n_sev) + (0.15 * n_adv)

    out = agg[agg["total_claims"] >= min_count].sort_values("risk_score", ascending=False).reset_index(drop=True)
    return out[[ "entity","total_claims","recent_12m","avg_severity","adverse_count","adverse_rate","unique_issue_types","devices","risk_score" ]]

def device_issue_matrix(df: pd.DataFrame, min_count: int = 2) -> pd.DataFrame:
    """Create a matrix showing device vs issue type correlations."""
    mat = pd.pivot_table(
        df, index="device", columns="issue_type", 
        values="claim_id", aggfunc="count", fill_value=0
    ).sort_index()
    
    # Filter out empty device names and apply minimum count threshold
    mat = mat[mat.index.str.len() > 0]
    mat["__row_total__"] = mat.sum(axis=1)
    mat = mat[mat["__row_total__"] >= min_count].drop(columns="__row_total__")
    return mat

# Output Formatting Functions
def round_for_ui(df: pd.DataFrame, percent_adverse: bool = True, nd: int = 2) -> pd.DataFrame:
    df = df.copy()
    for col in ["avg_severity","risk_score"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").round(nd)
    if "adverse_rate" in df.columns:
        if percent_adverse:
            df["adverse_rate"] = (pd.to_numeric(df["adverse_rate"], errors="coerce") * 100).round(1)
        else:
            df["adverse_rate"] = pd.to_numeric(df["adverse_rate"], errors="coerce").round(nd)
    return df

def _prep_for_csv(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    # adverse_rate → percent with 1dp
    if "adverse_rate" in out.columns:
        out["adverse_rate"] = (pd.to_numeric(out["adverse_rate"], errors="coerce") * 100).round(1)
        out.rename(columns={"adverse_rate": "adverse_rate (%)"}, inplace=True)
    # round any floats to 2dp
    for c in out.columns:
        if pd.api.types.is_float_dtype(out[c]):
            out[c] = out[c].round(2)
    return out

def _save_csv_pretty(df: pd.DataFrame, path: Path):
    df.to_csv(path, index=False, float_format="%.2f")

# API Routes
@app.get("/", response_class=HTMLResponse)
def home():
    return FileResponse(STATIC_DIR / "index.html")

@app.post("/analyse")
async def analyse(
    file: Optional[UploadFile] = File(default=None),
    use_sample: bool = Query(False),
    min_count: int = Query(3, ge=1, le=1000, description="Minimum claims threshold (1-1000)"),
):
    """
    Analyse healthcare claims data for risk patterns.
    
    Upload a CSV with columns: claim_id, date, hospital, consultant, 
    device, issue_type, outcome, severity.
    Alternatively, use sample data for demonstration purposes.
    """
    if not use_sample and file is None:
        raise HTTPException(status_code=400, detail="Please upload a CSV file or select 'Use sample data'")

    if use_sample:
        df = load_sample_claims()
    else:
        if not file:
            raise HTTPException(status_code=400, detail="Please select a CSV file to upload")
        
        # Validate file before processing
        validate_file_upload(file)
        
        try:
            data = await file.read()
            df = load_claims_from_bytes(data)
        except HTTPException:
            raise  # Re-raise our custom HTTP exceptions
        except Exception as e:
            raise HTTPException(status_code=500, detail="An unexpected error occurred while processing your file. Please try again")

    # Run analytics
    consultants = entity_report(df, "consultant", min_count=min_count)
    hospitals   = entity_report(df, "hospital",   min_count=min_count)
    devices     = entity_report(df, "device",     min_count=min_count)
    pairs       = pair_report(df, min_count=min_count)
    matrix      = device_issue_matrix(df)

    # Generate secure run ID and create output directory
    try:
        run_id = datetime.utcnow().strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:8]
        outdir = REPORTS_DIR / run_id
        outdir.mkdir(parents=True, exist_ok=True)
    except (OSError, ValueError) as e:
        raise HTTPException(status_code=500, detail="Unable to save the analysis results. Please try again")

    # Save CSV reports with error handling
    try:
        _save_csv_pretty(_prep_for_csv(consultants), outdir / "consultant_hotspots.csv")
        _save_csv_pretty(_prep_for_csv(hospitals),   outdir / "hospital_hotspots.csv")
        _save_csv_pretty(_prep_for_csv(devices),     outdir / "device_hotspots.csv")
        _save_csv_pretty(_prep_for_csv(pairs),       outdir / "consultant_hospital_pairs.csv")
        matrix.to_csv(outdir / "device_issue_matrix.csv", index=True)
    except (OSError, ValueError, PermissionError) as e:
        raise HTTPException(status_code=500, detail="Unable to generate the reports. Please try again")

    # Prepare UI JSON (rounded + top N)
    payload = {
        "run_id": run_id,
        "report_base_url": f"/reports/{run_id}/",
        "consultants": round_for_ui(consultants).head(TOP_N).to_dict(orient="records"),
        "hospitals":   round_for_ui(hospitals).head(TOP_N).to_dict(orient="records"),
        "devices":     round_for_ui(devices).head(TOP_N).to_dict(orient="records"),
        "pairs":       round_for_ui(pairs).head(TOP_N).to_dict(orient="records"),
        "matrix_url":  f"/reports/{run_id}/device_issue_matrix.csv",
        "files": [
            "consultant_hotspots.csv",
            "hospital_hotspots.csv",
            "device_hotspots.csv",
            "consultant_hospital_pairs.csv",
            "device_issue_matrix.csv",
        ],
        "meta": {
            "claims_loaded": int(len(df)),
            "recent_since": str(RECENT_SINCE.date()),
            "recent_window_months": RECENT_WINDOW_MONTHS,
        }
    }
    return JSONResponse(payload)

@app.get("/download/{run_id}/{filename}")
def download(run_id: str, filename: str):
    """Download a generated report file with path traversal protection."""
    # Validate inputs to prevent path traversal attacks
    if not run_id.replace("-", "").replace("_", "").isalnum():
        raise HTTPException(status_code=400, detail="Invalid run ID format")
    
    if not filename.replace("-", "").replace("_", "").replace(".", "").isalnum():
        raise HTTPException(status_code=400, detail="Invalid filename format")
    
    # Ensure filename has safe extension
    if not filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files can be downloaded")
    
    # Construct and validate path
    report_dir = REPORTS_DIR / run_id
    file_path = report_dir / filename
    
    # Ensure the resolved path is within our reports directory (prevent path traversal)
    try:
        file_path = file_path.resolve()
        REPORTS_DIR.resolve()
        if not str(file_path).startswith(str(REPORTS_DIR.resolve())):
            raise HTTPException(status_code=403, detail="Access denied")
    except (OSError, ValueError):
        raise HTTPException(status_code=400, detail="Invalid path")
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    
    if not file_path.is_file():
        raise HTTPException(status_code=400, detail="Invalid file")
    
    return FileResponse(
        file_path, 
        filename=filename,
        media_type='text/csv',
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
