import json
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response

from services.exporter import to_csv, to_xlsx

router = APIRouter()

UPLOAD_DIR = Path("uploads")


@router.get("/export/{session_id}")
async def export_analysis(
    session_id: str,
    format: str = Query(default="csv", pattern="^(csv|xlsx)$"),
):
    result_path = UPLOAD_DIR / session_id / "result.json"
    if not result_path.exists():
        raise HTTPException(
            status_code=404,
            detail="No analysis result found. Run /analyze first.",
        )

    result = json.loads(result_path.read_text())

    if format == "csv":
        content = to_csv(result)
        media_type = "text/csv"
        filename = f"financial_analysis_{session_id[:8]}.csv"
    else:
        content = to_xlsx(result)
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        filename = f"financial_analysis_{session_id[:8]}.xlsx"

    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.delete("/session/{session_id}")
async def delete_session(session_id: str):
    import shutil
    session_dir = UPLOAD_DIR / session_id
    if session_dir.exists():
        shutil.rmtree(session_dir)
    return {"status": "deleted", "session_id": session_id}
