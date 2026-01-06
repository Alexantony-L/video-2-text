from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Literal
from app.services.youtube_service import process_youtube_video, download_youtube_audio, generate_mcqs,generate_summary,generate_seo_blog_post,generate_rephrase,generate_ppt_content, export_transcript_from_text,get_youtube_transcript

router = APIRouter()


class YouTubeRequest(BaseModel):
    url: str
class ProcessRequest(BaseModel):
    transcript: str
    output_type: Literal["qa", "pdf", "ppt", "blog", "book", "docx", "summary",'rephrase']
    slides_per_section: int = 2  

@router.post("/QA")
def transcribe_youtube(request: YouTubeRequest):
    try:
        video_file = process_youtube_video(request.url)
        transcript_segments = transcribe_audio(video_file)
        full_text = "\n\n".join(transcript_segments)

        # Delete video after transcription
        if os.path.exists(video_file):
            os.remove(video_file)

        return {"transcript": full_text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.post("/trnanscribe-yt")
def generate_qa(request: YouTubeRequest):
    try:
        # text = process_youtube_video(request.url)
        text = get_youtube_transcript(request.url)
        return {"text": text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

from fastapi import APIRouter, HTTPException


@router.post("/process")
def process_transcript(request: ProcessRequest):
    try:
        if request.output_type == "qa":
            mcqs = generate_mcqs(request.transcript)
            return mcqs
        elif request.output_type == "summary":
            summary = generate_summary(request.transcript)
            return summary
        elif request.output_type == "blog":
            blog_post = generate_seo_blog_post(request.transcript)
            return  blog_post
        elif request.output_type == "rephrase":
            rephrased_text = generate_rephrase(request.transcript)
            return rephrased_text
        elif request.output_type == "ppt":
            ppt_content = generate_ppt_content(request.transcript,request.slides_per_section)
            return ppt_content
        else:
            raise HTTPException(status_code=400, detail="Invalid output_type.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

