from pydantic import BaseModel
from typing import Optional


class UploadResponse(BaseModel):
    session_id: str
    filename: str
    file_type: str
    size_bytes: int
    status: str


class DetectedMetric(BaseModel):
    value: Optional[float]
    confidence: float          # 0.0 – 1.0
    raw_label: str             # Original label as found in the document
    unit: str = "units"        # units | thousands | millions | billions


class AnalysisResult(BaseModel):
    session_id: str
    filename: str
    currency: Optional[str] = None
    unit: str = "units"
    metrics: dict[str, DetectedMetric]
    unmatched_rows: list[str]
    processing_time_ms: int
    warning: Optional[str] = None  # e.g. "No tables found, used text fallback"


class ExportRequest(BaseModel):
    format: str = "csv"  # csv | xlsx
