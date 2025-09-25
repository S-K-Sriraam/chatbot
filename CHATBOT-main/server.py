import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Get Gemini API key from .env
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("❌ GEMINI_API_KEY is not set. Please check your .env file.")

# Configure Gemini
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

# Flask app
app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app, resources={r"/*": {"origins": "*"}})

# Home route → serve UI
@app.route("/")
def home():
    return render_template("index.html")

# Chat API route
@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json(force=True)
        messages = data.get("messages", [])

        # Convert frontend messages to Gemini format
        history = []
        for m in messages:
            role = m.get("role")
            content = m.get("content")
            if not role or not content:
                continue

            # Map unsupported roles
            if role == "system":
                role = "user"  # treat as user instruction

            # Gemini expects roles: "user" or "model"
            if role in ["user", "model"]:
                history.append({"role": role, "parts": [content]})

        # Generate response
        response = model.generate_content(history)
        reply = response.text if response and response.text else "No reply from model."

        return jsonify({"reply": reply})
    except Exception as e:
        # Log error for debugging
        print("❌ Backend error:", e)
        return jsonify({"error": str(e)}), 500

# Health check (optional)
@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
