from pptx import Presentation
from pptx.util import Pt
from pptx.enum.text import PP_ALIGN
from io import BytesIO

def create_ppt(slides_content: dict, template_path: str) -> BytesIO:
    # Load template
    prs = Presentation(template_path)

    # Use the first slide layout for new slides
    title_layout = prs.slide_layouts[0]  # or pick the layout index you want
    bullet_layout = prs.slide_layouts[1]

    for idx, slide_data in enumerate(slides_content.get("slides", [])):
        slide_title = slide_data.get("title", "")
        bullets = slide_data.get("bullet_points", [])

        # Add a new slide
        if idx == 0:
            slide = prs.slides.add_slide(title_layout)
            slide.shapes.title.text = slide_title
            if bullets:
                slide.placeholders[1].text = "\n".join(bullets)
        else:
            slide = prs.slides.add_slide(bullet_layout)
            slide.shapes.title.text = slide_title
            content = slide.placeholders[1].text_frame
            content.clear()
            for point in bullets:
                p = content.add_paragraph()
                p.text = point
                p.font.size = Pt(18)

    # Save to BytesIO
    ppt_buffer = BytesIO()
    prs.save(ppt_buffer)
    ppt_buffer.seek(0)
    return ppt_buffer
