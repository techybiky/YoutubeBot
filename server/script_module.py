import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = "gpt-4o-mini"  # fast + cheap + good

def generate_story_script(topic: str, approx_seconds: int = 60):
    prompt = f"""
You are a professional short-form cinematic storyteller.

Write a highly realistic, emotionally engaging YouTube Shorts story about:
"{topic}"

Requirements:
- Approx {approx_seconds} seconds total.
- Write it like a real human storyteller.
- Create vivid sensory details (sound, light, atmosphere).
- Add feelings, tension, subtle twists.
- Keep it grounded in real life (NO supernatural unless topic demands).
- Use natural, flowing language.
- Avoid clichés and generic statements.
- Make the story feel like it REALLY happened.
- Make every line powerful and visual.
- Write 1 scene per line (NO numbering, NO bullet points).
- Each line should be a self-contained visual storytelling moment.
- Keep it concise, cinematic, and emotionally gripping.
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=800,
        temperature=0.85,  # More creativity, more realism
    )

    return response.choices[0].message.content.strip()


def split_script_to_scenes(script_text: str):
    scenes = []
    lines = [l.strip() for l in script_text.split("\n") if l.strip()]
    for line in lines:
        wc = len(line.split())
        dur = max(2.0, round(wc / 3.3, 1))
        scenes.append({"text": line, "duration": dur})
    return scenes
