from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

try:
    resp = client.images.generate(
        model="gpt-image-1",
        prompt="a beautiful cinematic sunset over mountains",
        size="1024x1024"
    )
    print("SUCCESS: You now have access!")
except Exception as e:
    print("FAIL:", e)
