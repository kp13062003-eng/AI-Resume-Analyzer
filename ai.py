import os
import json
from dotenv import load_dotenv
from google import genai

# Load API Key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)


def analyze_resume(resume_text, user_goal):

    prompt = f"""
You are a senior software engineer and hiring manager.

Evaluate the resume based on the user's goal.

User goal: "{user_goal}"

STRICT RULES:
- Extract only relevant skills for this goal.
- Remove irrelevant tools (Excel for backend, etc.).
- Identify real skill gaps.
- Do not assume skills that are not mentioned in the resume.
- Generate a roadmap only for missing skills.
- Make the output DIFFERENT based on the user's goal.
- Return valid JSON only.

Return only JSON:
{{
    "skills": [],
    "missing_skills": [],
    "roadmap": [],
    "interview_questions": []
}}

Resume:
{resume_text}
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config={
                "temperature": 0.3,
                "response_mime_type": "application/json"
            }
        )

        content = response.text

        if not content:
            raise ValueError("Gemini returned an empty response")

        result = json.loads(content)

        required_keys = [
            "skills",
            "missing_skills",
            "roadmap",
            "interview_questions"
        ]

        for key in required_keys:
            if key not in result or not isinstance(result[key], list):
                raise ValueError(f"Invalid response field: {key}")

        return result

    except Exception as e:
        return {
            "skills": [],
            "missing_skills": [],
            "roadmap": [],
            "interview_questions": [],
            "error": str(e)
        }