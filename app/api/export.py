from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from fastapi.responses import StreamingResponse
from app.services.export_service import download  ,generate_pdf
router = APIRouter()

class PDFExport(BaseModel):
    text: str
    filename: Optional[str] = "output.pdf"
    title: Optional[str] = "Generated Text"

@router.post("/export_pdf")
def export_pdf(request: dict):
    try:
        # Pull out the actual content (raw text or blog structure)
        content = request.get("text", request)

        # Generate PDF
        pdf_buffer = generate_pdf(content, title=request.get("title", "Generated Document"))

        # Pick filename
        filename = request.get("filename", "document.pdf")
        if isinstance(content, dict) and "blog_post" in content:
            filename = f"{content['blog_post'].get('title', 'blog')}.pdf"

        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))