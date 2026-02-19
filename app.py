from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

user_data = {}

@app.route("/whatsapp", methods=["POST"])
def whatsapp_reply():
    incoming_msg = request.form.get("Body")
    user_number = request.form.get("From")

    resp = MessagingResponse()
    msg = resp.message()

    # Create user if new
    if user_number not in user_data:
        user_data[user_number] = {"level": None}

    # If level not selected yet
    if user_data[user_number]["level"] is None:

        if incoming_msg.lower() in ["1", "beginner"]:
            user_data[user_number]["level"] = "Beginner"
            msg.body("✅ Beginner mode activated! 👩‍🍳\n\nTell me what ingredients you have.")
            return str(resp)

        elif incoming_msg.lower() in ["2", "intermediate"]:
            user_data[user_number]["level"] = "Intermediate"
            msg.body("✅ Intermediate mode activated! 👨‍🍳\n\nTell me what ingredients you have.")
            return str(resp)

        elif incoming_msg.lower() in ["3", "pro"]:
            user_data[user_number]["level"] = "Pro"
            msg.body("✅ Pro mode activated! 🔥\n\nTell me what ingredients you have.")
            return str(resp)

        else:
            msg.body(
                "👋 Welcome to ChefMate AI 🍳\n\n"
                "Before we start, tell me your cooking level:\n\n"
                "1️⃣ Beginner\n"
                "2️⃣ Intermediate\n"
                "3️⃣ Pro\n\n"
                "Reply with 1, 2, or 3."
            )
            return str(resp)

    # Level already selected
    level = user_data[user_number]["level"]

    system_prompt = f"""
You are ChefMate AI, a professional cooking assistant.

User cooking level: {level}

Adjust explanation style:
- Beginner: Very simple words, step-by-step, friendly emojis.
- Intermediate: Moderate explanation.
- Pro: Short professional kitchen instructions.

If user gives ingredients:
- Suggest suitable dishes.
- Structure response clearly.

Always format recipe like:

🍳 Title  
⏱ Time  
🛒 Ingredients  
👨‍🍳 Steps  
📊 Calories estimate
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": incoming_msg}
        ]
    )

    ai_reply = response.choices[0].message.content

    msg.body(ai_reply)

    return str(resp)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
