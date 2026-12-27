"""Aurex AI - a small Flask app that talks to Google's Gemini AI."""
import os
import re

import requests
from flask import Flask, jsonify, render_template, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Fast model. You can add more names here, they are tried in order.
MODELS = ["gemini-3.5-flash-lite"]
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"

SYSTEM_PROMPT = (
    "You are Aurex AI, a friendly assistant made by Ayush as a college "
    "project. You use Google's Gemini model. Answer in simple words and keep "
    "answers short unless the user asks for more detail."
)

# Backup answers, used when the internet or the API is not available.
# Each entry is (keywords, answer). More specific entries come first.
OFFLINE_ANSWERS = [
    (["who made you", "who created you", "your creator", "who are you", "your name"],
     "I am Aurex AI. Ayush made me as a college project using Python, Flask and the Gemini API."),
    (["how do you work", "how you work", "how are you made"],
     "Your message goes from the web page to a Flask server. The server sends it to the Gemini AI model and shows the reply here."),
    (["how are you"], "I am doing great, thank you! How can I help you?"),
    (["machine learning", "ml"],
     "Machine learning is a part of AI where a computer learns patterns from data instead of following only fixed rules. Example: spam email detection."),
    (["deep learning", "neural network"],
     "Deep learning is a type of machine learning that uses neural networks with many layers. It is used in image recognition, speech and chatbots."),
    (["chatbot", "chat bot"],
     "A chatbot is a program that talks with people using text or voice. It is used in customer support, education and more."),
    (["artificial intelligence", "ai"],
     "Artificial Intelligence (AI) means making computers do tasks that normally need human intelligence, like understanding language, recognising images and making decisions."),
    (["python"],
     "Python is a popular, easy to read programming language. It is used for web development, data science, automation and AI."),
    (["flask"], "Flask is a small and simple web framework for Python. This chatbot's server is made with Flask."),
    (["api"], "An API lets two programs talk to each other. This project uses the Gemini API to get AI answers."),
    (["html", "css", "javascript"],
     "HTML gives a web page its structure, CSS gives it design, and JavaScript makes it interactive."),
    (["joke"], "Why do programmers prefer dark mode? Because light attracts bugs!"),
    (["thanks", "thank you"], "You're welcome!"),
    (["bye", "goodbye"], "Goodbye! Have a nice day."),
    (["hello", "hi", "hey", "namaste"], "Hello! I am Aurex AI. Ask me anything."),
]

# Vercel serves files from "public" itself; locally Flask does the same.
app = Flask(__name__, static_folder="public", static_url_path="")


def get_api_key():
    """Read the key from Vercel's settings or the .env file, never from the code."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return key
    try:
        with open(os.path.join(BASE_DIR, ".env"), encoding="utf-8-sig") as file:
            for line in file:
                name, _, value = line.partition("=")
                if name.strip() == "GEMINI_API_KEY":
                    return value.strip().strip("\"'")
    except FileNotFoundError:
        pass
    return ""


def ask_gemini(history):
    """Send the conversation to Gemini. Returns None if it does not work."""
    api_key = get_api_key()
    if not api_key:
        return None

    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [
            {"role": message["role"], "parts": [{"text": message["text"]}]}
            for message in history
        ],
    }
    for model in MODELS:
        try:
            response = requests.post(
                API_URL.format(model),
                headers={"x-goog-api-key": api_key},
                json=body,
                timeout=15,
            )
            if response.ok:
                parts = response.json()["candidates"][0]["content"]["parts"]
                text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
                if text.strip():
                    return text.strip()
            print(f"{model} failed: {response.status_code} {response.text[:300]}")
        except requests.ConnectionError:
            print("No internet connection, using offline answers.")
            return None
        except (requests.RequestException, ValueError, LookupError) as error:
            print(f"{model} failed: {type(error).__name__}")
    return None


def offline_answer(message):
    """Find a backup answer by looking for keywords in the message."""
    text = message.lower()
    for keywords, answer in OFFLINE_ANSWERS:
        if any(re.search(rf"\b{re.escape(word)}\b", text) for word in keywords):
            return answer
    return (
        "I can't reach the AI service right now, so I can only answer basic "
        "questions. Try: What is AI? What is Python? How do you work?"
    )


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/chat")
def chat():
    data = request.get_json(silent=True)
    raw = data.get("history") if isinstance(data, dict) else None
    history = [
        {"role": m["role"], "text": m["text"][:4000]}
        for m in (raw if isinstance(raw, list) else [])
        if isinstance(m, dict)
        and m.get("role") in ("user", "model")
        and isinstance(m.get("text"), str)
        and m["text"].strip()
    ][-11:]  # the last few messages are enough for context

    if not history or history[-1]["role"] != "user":
        return jsonify(error="Please type a message."), 400

    reply = ask_gemini(history)
    if reply:
        return jsonify(reply=reply, source="gemini")
    return jsonify(reply=offline_answer(history[-1]["text"]), source="offline")


if __name__ == "__main__":
    print("Open http://127.0.0.1:5000 in your browser")
    app.run(host="127.0.0.1", port=5000)
