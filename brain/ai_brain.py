import os
from groq import Groq

API_KEY = os.getenv("GROQ_API_KEY")
if not API_KEY:
    raise RuntimeError("GROQ_API_KEY not set")

client = Groq(api_key=API_KEY)

import re

def clean_for_speech(text: str) -> str:
    # Remove *actions* like *BEEP BOOP*
    text = re.sub(r"\*.*?\*", "", text)

    # Remove emojis and non-text symbols
    text = re.sub(r"[^\w\s.,?!]", "", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


def think(text):
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a friendly humanoid robot head."},
                {"role": "user", "content": text}
            ],
            max_tokens=100
        )
        raw_text = response.choices[0].message.content
        return clean_for_speech(raw_text)
    except Exception as e:
        print("AI error:", e)
        return "Sorry, my brain is having trouble right now."
