import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def ask_llm(user_query, assessments):

    context = "\n\n".join(
        [
            f"""
Name: {a['name']}
Description: {a.get('description', '')}
Duration: {a.get('duration', '')}
Remote: {a.get('remote', '')}
Adaptive: {a.get('adaptive', '')}
Link: {a.get('link', '')}
"""
            for a in assessments
        ]
    )

    prompt = f"""
You are an expert SHL Assessment Recommendation Assistant.

Your job is to recommend SHL assessments based ONLY on the assessments provided below.

User Request:
{user_query}

Available Assessments:
{context}

Instructions:

1. Recommend only the best matching assessments.
2. Never recommend assessments not present in the provided list.
3. Explain clearly why each assessment matches.
4. Mention:
   • Assessment Name
   • Why it matches
   • Duration
   • Remote Testing (Yes/No)
   • Adaptive (Yes/No)
5. If multiple assessments fit, rank them from best to worst.
6. Keep the response concise and professional.

Return the answer in Markdown.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    return response.text