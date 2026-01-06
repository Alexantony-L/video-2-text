from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from typing import Optional, Union, Dict
from io import BytesIO
from fpdf import FPDF
from pptx import Presentation
from pptx.util import Inches, Pt

def generate_pdf(content: Union[str, Dict], title: str = "Generated Document") -> BytesIO:
    pdf = FPDF(format='A4')
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Unwrap if 'text' contains 'blog_post'
    if isinstance(content, dict) and "blog_post" in content:
        content = content["blog_post"]

    # If dict is blog_post structure
    if isinstance(content, dict):
        blog_title = content.get("title", title)
        pdf.set_font("Arial", "B", 20)
        pdf.set_text_color(0, 0, 128)
        pdf.multi_cell(0, 12, blog_title, align='C')
        pdf.ln(10)

        intro = content.get("introduction", "")
        if intro:
            pdf.set_font("Times", "I", 12)
            pdf.set_text_color(0, 0, 0)
            pdf.multi_cell(0, 8, intro, align='J')
            pdf.ln(5)

        for i in range(1, 5):
            section = content.get(f"section{i}")
            if section:
                heading = section.get("heading", "")
                section_text = section.get("content", "")

                pdf.set_font("Arial", "B", 14)
                pdf.multi_cell(0, 10, heading)
                pdf.ln(2)

                pdf.set_font("Times", "", 12)
                pdf.multi_cell(0, 8, section_text)
                pdf.ln(5)

        conclusion = content.get("conclusion")
        if conclusion:
            heading = conclusion.get("heading", "Conclusion")
            section_text = conclusion.get("content", "")
            pdf.set_font("Arial", "B", 14)
            pdf.multi_cell(0, 10, heading)
            pdf.ln(2)
            pdf.set_font("Times", "", 12)
            pdf.multi_cell(0, 8, section_text)
            pdf.ln(5)

    else:
        # Raw text
        pdf.set_font("Arial", "B", 16)
        pdf.multi_cell(0, 10, title)
        pdf.ln(5)
        pdf.set_font("Times", "", 12)
        pdf.multi_cell(0, 8, str(content))

    # Footer
    pdf.alias_nb_pages()
    pdf.set_y(-15)
    pdf.set_font("Arial", "I", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, f"Page {pdf.page_no()}/{{nb}}", 0, 0, 'C')

    pdf_bytes = pdf.output(dest='S').encode('latin1')
    pdf_buffer = BytesIO(pdf_bytes)
    pdf_buffer.seek(0)
    return pdf_buffer


def download(text: str, title: str = "Generated Document", filename: str = "output.pdf"):
    pdf_bytes = generate_pdf(text, title)
    return StreamingResponse(
        pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
    
    

    