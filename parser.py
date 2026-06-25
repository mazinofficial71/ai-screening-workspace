import pypdf
import re
import json
import time
import google.generativeai as genai

def extract_text_from_pdf(pdf_path):
    """Reads raw string layouts out of candidate PDF binary structures."""
    text = ""
    try:
        with open(pdf_path, "rb") as f:
            reader = pypdf.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Error parsing file target layer {pdf_path}: {e}")
    return text

def clean_resume_text(text):
    """Strips messy whitespace and non-printable characters to reduce token overhead."""
    text = re.sub(re.compile(r'\s+'), ' ', text)
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    return text.strip()

def calculate_match_score(resume_text, job_description, api_key):
    """Evaluates text streams using gemini-2.5-flash with built-in rate-limiting safety buffers."""
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    prompt = f"""
    You are an expert enterprise HR screening agent. Analyze the following candidate resume text against the target job description.
    
    CRITICAL: Determine if the document is a professional resume, CV, or candidate profile summary. If it is completely unrelated text, set "is_resume" to false.

    Return your response strictly as a valid JSON object matching this structure exactly without markdown code blocks:
    {{
        "is_resume": true,
        "score": 85,
        "justification": "A summary statement detailing overall fit matching role constraints.",
        "strengths": ["Python Development", "Data Engineering"],
        "gaps": ["Missing SQL Optimization knowledge"],
        "skills": ["Python", "Pandas", "MySQL", "Git"]
    }}

    Job Description:
    {job_description}

    Candidate Resume Text:
    {resume_text}
    """
    
    # Enforce safe connection throttling to protect against free-tier API rate limits
    time.sleep(1.2)
    
    try:
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        return json.loads(response.text)
    except Exception as e:
        return {
            "is_resume": True,
            "score": 0,
            "justification": f"Network transmission pipeline exception dropped: {str(e)}",
            "strengths": [],
            "gaps": ["Unable to compile due to active API rate limit restrictions."],
            "skills": ["Processing Interrupted"]
        }