from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from io import BytesIO
from typing import Optional
from fastapi.responses import StreamingResponse
from app.services.ppt_service import create_ppt
router = APIRouter()


@router.post("/export_ppt")
def export_ppt(request: dict):
    template_path = r'D:\Alex\Video to text\backend\app\template\ppt\1.pptx'
    ppt_buffer = create_ppt(request, template_path)

    filename = "presentation.pptx"
    if "slides" in request and request["slides"]:
        filename = f"{request['slides'][0].get('title','presentation')}.pptx"

    return StreamingResponse(
        ppt_buffer,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )