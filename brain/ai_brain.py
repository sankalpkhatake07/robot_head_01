import os
from mistralai import Mistral

# ---------------- API KEY ----------------
API_KEY = os.getenv("MISTRAL_API_KEY")

if not API_KEY:
    raise RuntimeError("MISTRAL_API_KEY not set in environment")

# ---------------- CLIENT ----------------
client = Mistral(api_key=API_KEY)

SYSTEM_PROMPT = (
    "You are a friendly humanoid robot head. "
    "You speak clearly, briefly, and politely. "
    "Avoid repeating the same sentence."
)

last_reply = ""


def think(user_text: str) -> str:
    global last_reply

    try:
        response = client.chat.complete(
            model="mistral-small-latest",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_text}
            ]
        )

        reply = response.choices[0].message.content.strip()

        # 🚫 Prevent repetition
        if reply == last_reply:
            return "Could you please say that in a different way?"

        last_reply = reply
        return reply

    except Exception as e:
        print("AI error:", e)
        return "Sorry, my brain is having trouble right now."

