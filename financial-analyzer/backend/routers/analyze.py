import time
from pathlib import Path

from fastapi import APIRouter, HTTPException

from models.schemas import AnalysisResult, DetectedMetric
from services.pdf_extractor import extract_from_pdf
from services.excel_extractor import extract_from_excel, extract_from_csv
from services.cleaner import clean_dataframes
from services.detector import detect_metrics
from services.normalizer import detect_unit, normalize_metrics, extract_tables_text

router = APIRouter()

UPLOAD_DIR = Path("uploads")


@router.post("/analyze/{session_id}", response_model=AnalysisResult)
async def analyze_file(session_id: str):
    session_dir = UPLOAD_DIR / session_id
    if not session_dir.exists():
        raise HTTPException(status_code=404, detail="Session not found. Please upload a file first.")

    # Find the uploaded file
    files = list(session_dir.glob("original.*"))
    if not files:
        raise HTTPException(status_code=404, detail="No file found for this session.")

    file_path = files[0]
    suffix = file_path.suffix.lower()

    start_time = time.time()

    # 1. Extract raw data
    if suffix == ".pdf":
        raw = extract_from_pdf(file_path)
    elif suffix in (".xlsx", ".xls"):
        raw = extract_from_excel(file_path)
    elif suffix == ".csv":
        raw = extract_from_csv(file_path)
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {suffix}")

    tables = raw["tables"]
    text_blocks = raw["text_blocks"]
    warning = raw.get("warning")

    # 2. Clean data
    clean_tables = clean_dataframes(tables)

    # 3. Detect unit scale (thousands/millions/billions)
    tables_text = extract_tables_text(clean_tables)
    unit = detect_unit(text_blocks, tables_text)

    # 4. Detect financial metrics
    detected_raw, unmatched_rows = detect_metrics(clean_tables, text_blocks)

    # 5. Normalize values (apply unit multiplier)
    detected_normalized = normalize_metrics(detected_raw, unit)

    elapsed_ms = int((time.time() - start_time) * 1000)

    # Build typed metrics dict
    metrics = {
        key: DetectedMetric(**data)
        for key, data in detected_normalized.items()
    }

    # Cache the result to disk for the export endpoint
    import json
    result_dict = {
        "session_id": session_id,
        "filename": file_path.name,
        "unit": unit,
        "metrics": {k: v.model_dump() for k, v in metrics.items()},
        "unmatched_rows": unmatched_rows,
        "processing_time_ms": elapsed_ms,
        "warning": warning,
    }
    (session_dir / "result.json").write_text(json.dumps(result_dict))

    return AnalysisResult(
        session_id=session_id,
        filename=file_path.name,
        unit=unit,
        metrics=metrics,
        unmatched_rows=unmatched_rows,
        processing_time_ms=elapsed_ms,
        warning=warning,
    )
