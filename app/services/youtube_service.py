import os
from fpdf import FPDF
from pptx import Presentation
from pytube import YouTube
import whisper
import json
import re
from dotenv import load_dotenv
from openai import OpenAI
from urllib.parse import urlparse, parse_qs
load_dotenv()
import subprocess
import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
os.environ["PATH"] += os.pathsep + r"D:\Alex\ffmpeg\bin"
model = whisper.load_model("base", device="cpu")


def sanitize_youtube_url(url: str) -> str:
    """Convert short/extra param URLs into clean format."""
    parsed = urlparse(url)

    # Case 1: youtu.be short link -> expand
    if "youtu.be" in parsed.netloc:
        video_id = parsed.path.lstrip("/")
        return f"https://www.youtube.com/watch?v={video_id}"

    # Case 2: full youtube URL -> strip extra params
    if "youtube.com" in parsed.netloc:
        query = parse_qs(parsed.query)
        video_id = query.get("v", [None])[0]
        if video_id:
            return f"https://www.youtube.com/watch?v={video_id}"

    return url 

# def download_youtube_video(url, output_path="downloads"):
#     os.makedirs(output_path, exist_ok=True)
#     try:
#         yt = YouTube(url)
#         stream = yt.streams.filter(only_audio=True).first()
#         file_path = stream.download(output_path=output_path)
#         return file_path
#     except Exception as e:
#         print("Error downloading YouTube video:", e)
#         raise

def download_youtube_video(url, output_path="downloads"):

    os.makedirs(output_path, exist_ok=True)
    try:
        yt = YouTube(url)
    except Exception as e:
        raise Exception(f"Cannot fetch YouTube video. Check the URL and network. Original error: {e}")

    try:
        stream = yt.streams.filter(only_audio=True).first()
        if not stream:
            raise Exception("No audio stream found for this video.")
        file_path = stream.download(output_path=output_path)
        return file_path
    except Exception as e:
        raise Exception(f"Failed to download audio stream. Original error: {e}")


def get_youtube_transcript(video_url):
    """
    Fetches the transcript of a YouTube video and returns it as a single string.
    
    Args:
        video_url (str): Full YouTube video URL.
        
    Returns:
        str: The transcript text.
    """
    try:
        # Extract video ID from URL
        parsed_url = urlparse(video_url)
        if 'youtube' in parsed_url.netloc:
            # Standard YouTube URL
            query = parse_qs(parsed_url.query)
            video_id = query.get('v', [None])[0]
        elif 'youtu.be' in parsed_url.netloc:
            # Short YouTube URL
            video_id = parsed_url.path.lstrip('/')
        else:
            return "Error: Not a valid YouTube URL"

        if not video_id:
            return "Error: Could not extract video ID" 

        # Fetch transcript
        ytt_api = YouTubeTranscriptApi()
        fetched_transcript =ytt_api.fetch(video_id)
        full_text = ''
        for item in fetched_transcript:
            full_text += item.text + ' '
        return full_text.strip()  
    

    except Exception as e:
        return f"Error fetching transcript: {e}"




def transcribe_audio(file_path):
    result = model.transcribe(file_path, verbose=False)
    grouped_segments = []
    current_group = []
    current_time = 0

    for segment in result["segments"]:
        start = segment["start"]
        text = segment["text"]

        if start >= current_time + 300:
            grouped_segments.append(" ".join(current_group))
            current_group = []
            current_time += 300

        current_group.append(text)

    if current_group:
        grouped_segments.append(" ".join(current_group))

    return grouped_segments


def generate_mcqs(text):
    prompt = f"""
You are an expert teacher. Generate multiple-choice questions from the following text. 
Each question must have 4 options (A, B, C, D) and one correct answer. 
Generate as many questions as possible to cover the content of the text.

Output format:

[
  {{
    "question": "Your question here?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "answer": "A"
  }},
  ...
]

Return ONLY valid JSON. No explanations or commentary.

Text:
\"\"\" 
{text}
\"\"\"
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5
        )

        reply = response.choices[0].message.content.strip()
        reply = re.sub(r"```(?:json)?", "", reply).strip("` \n")
        return json.loads(reply)

    except Exception as e:
        print("Error generating MCQs:", e)
        return []


def generate_summary(text):
    prompt = f"""
You are an expert teacher. Summarize the following text in a clear, concise way, 
highlighting the key points and main ideas. 

Output format:

{{
  "summary": "Your summarized text here."
}}

Return ONLY valid JSON. No explanations or commentary.

Text:
\"\"\" 
{text}
\"\"\"
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5
        )

        reply = response.choices[0].message.content.strip()
        reply = re.sub(r"```(?:json)?", "", reply).strip("` \n")
        return json.loads(reply)

    except Exception as e:
        print("Error generating summary:", e)
        return {"summary": ""}


def generate_seo_blog_post(text, keywords=None):
    """
    Generate a professional SEO-optimized blog post from given text.

    Args:
        text (str): The source text to base the blog on.
        keywords (list, optional): List of SEO keywords to include. Defaults to None.

    Returns:
        dict: {"blog_post": "Generated blog post text."}
    """
    keywords_str = ", ".join(keywords) if keywords else "relevant keywords"
    
    prompt = f"""
You are an expert content writer and SEO specialist. Create a professional blog post based on the following text. 
The blog post should be engaging, well-structured, and optimized for SEO.

Requirements:
- Include a catchy title.
- Use headings and subheadings.
- Naturally include these keywords: {keywords_str}
- Make it suitable for online publishing.
- Maintain a professional and readable tone.

Output format:

{{
  "blog_post": "Your professional SEO-optimized blog post here."
}}

Return ONLY valid JSON. Do not include explanations or commentary.

Text:
\"\"\" 
{text}
\"\"\"
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )

        reply = response.choices[0].message.content.strip()
        reply = re.sub(r"```(?:json)?", "", reply).strip("` \n")
        return json.loads(reply)

    except Exception as e:
        print("Error generating SEO blog post:", e)
        return {"blog_post": ""}


def generate_rephrase(text, style="professional"):
    """
    Rephrase the given text in a specified style.

    Args:
        text (str): The text to be rephrased.
        style (str): The style to rephrase in (e.g., professional, casual, concise). Default is "professional".

    Returns:
        dict: {"rephrased_text": "Your rephrased text here."}
    """
    prompt = f"""
You are an expert writer. Rephrase the following text in a {style} style. 
Keep the original meaning intact, but improve readability, grammar, and flow.

Output format:

{{
  "rephrased_text": "Your rephrased text here."
}}

Return ONLY valid JSON. Do not include explanations or commentary.

Text:
\"\"\" 
{text}
\"\"\"
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.6
        )

        reply = response.choices[0].message.content.strip()
        reply = re.sub(r"```(?:json)?", "", reply).strip("` \n")
        return json.loads(reply)

    except Exception as e:
        print("Error generating rephrased text:", e)
        return {"rephrased_text": ""}


def generate_ppt_content(text: str, num_slides: int):
    """
    Uses AI to generate structured slide content for a PPT.

    Args:
        text (str): The source text (blog, notes, transcript, etc.)
        num_slides (int): The number of slides to generate.

    Returns:
        dict: Slide content in JSON format (user can validate before creating PPT).
    """
    prompt = f"""
You are an expert presentation designer.
Generate structured slide content from the following text for a PowerPoint presentation.

- Create exactly {num_slides} slides.
- Each slide must have a "title" and "bullet_points" (list of short points).
- Bullet points should be clear, concise, and not long paragraphs.
- Cover the main ideas across all slides.
- Do NOT include explanations or commentary.

Output format:
{{
  "slides": [
    {{
      "title": "Slide title",
      "bullet_points": ["point 1", "point 2", "point 3"]
    }},
    ...
  ]
}}

Text:
\"\"\"
{text}
\"\"\"
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5
        )

        reply = response.choices[0].message.content.strip()
        reply = re.sub(r"```(?:json)?", "", reply).strip("` \n")
        return json.loads(reply)

    except Exception as e:
        print("Error generating PPT content:", e)
        return {"slides": []}




def process_youtube_video(url):
    print(f"Processing URL: {url}")
    # Download the video
    video_file = download_youtube_video(url)
    
    try:
     
        text = transcribe_audio(video_file)
      

        return {text}

    finally:
        # Delete the downloaded video/audio file
        if os.path.exists(video_file):
            os.remove(video_file)
            print(f"Deleted downloaded file: {video_file}")


def clean_youtube_url(url):
    # Remove query params like '?si='
    parsed = urlparse(url)
    clean_url = f"https://www.youtube.com/watch?v={parse_qs(parsed.query).get('v',[parsed.path.split('/')[-1]])[0]}"
    return clean_url




def download_youtube_audio(url, output_path="downloads"):
    os.makedirs(output_path, exist_ok=True)
    output_file = os.path.join(output_path, "%(title)s.%(ext)s")
    
    ydl_opts = {
        "format": "bestaudio",
        "outtmpl": output_file,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
        }],
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.download([url])
            # yt-dlp saves the file, now find the latest
            files = os.listdir(output_path)
            files.sort(key=lambda x: os.path.getmtime(os.path.join(output_path, x)), reverse=True)
            return os.path.join(output_path, files[0])
    except Exception as e:
        print("Error downloading YouTube audio:", e)
        return None

def export_transcript_from_text(text, output_type):
    output_dir = "exports"
    os.makedirs(output_dir, exist_ok=True)
    filename = os.path.join(output_dir, f"output.{output_type}")

    if output_type == "pdf":
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, text)
        pdf.output(filename)

    elif output_type == "ppt":
        prs = Presentation()
        for line in text.split("\n\n"):
            slide = prs.slides.add_slide(prs.slide_layouts[1])
            slide.shapes.title.text = "Transcript"
            slide.placeholders[1].text = line
        prs.save(filename)

    elif output_type in ["blog", "book"]:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(text)

    return filename