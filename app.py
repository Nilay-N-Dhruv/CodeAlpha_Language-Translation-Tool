import html
import os
import re

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()

MYMEMORY_EMAIL = os.getenv("MYMEMORY_EMAIL", "").strip()

# MyMemory translation API address
API_URL = "https://api.mymemory.translated.net/get"
CHUNK_BYTES = 450
MAX_CHARS = 5000
LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "gu": "Gujarati",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "ja": "Japanese",
    "zh-CN": "Chinese",
    "ar": "Arabic",
    "pt": "Portuguese",
    "ru": "Russian",
    "ko": "Korean",
    "it": "Italian",
    "bn": "Bengali",
    "mr": "Marathi",
    "ur": "Urdu",
}

app = Flask(__name__)

class TranslationError(Exception):
    """Our own error type, carrying a friendly message and an HTTP status."""

    def __init__(self, message, status):
        super().__init__(message)
        self.message = message
        self.status = status

def error_response(message, status):
    """Build a JSON error message to send back to the browser."""
    return jsonify({"error": message}), status


def byte_len(text):
    """Length in bytes. Hindi/Gujarati letters take 3 bytes each."""
    return len(text.encode("utf-8"))


def split_long_sentence(sentence, limit):
    """Split one very long sentence by words (and by letters if needed)."""
    pieces, current = [], ""
    for word in sentence.split(" "):
        candidate = f"{current} {word}".strip()
        if byte_len(candidate) <= limit:
            current = candidate
            continue
        if current:
            pieces.append(current)
        current = ""
        for letter in word:
            if byte_len(current + letter) > limit:
                pieces.append(current)
                current = letter
            else:
                current += letter
    if current:
        pieces.append(current)
    return pieces


def split_line(line, limit):
    """Cut one line into pieces, each under the byte limit."""
    sentences = [s for s in re.split(r"(?<=[.!?।۔。！？])\s*", line) if s]
    chunks, current = [], ""
    for sentence in sentences:
        if byte_len(sentence) > limit:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(split_long_sentence(sentence, limit))
            continue
        candidate = f"{current} {sentence}".strip()
        if byte_len(candidate) <= limit:
            current = candidate
        else:
            chunks.append(current)
            current = sentence
    if current:
        chunks.append(current)
    return chunks


def translate_chunk(chunk, source, target):
    """Translate one small piece of text using MyMemory."""
    source_code = "Autodetect" if source == "auto" else source
    params = {"q": chunk, "langpair": f"{source_code}|{target}"}
    if MYMEMORY_EMAIL:
        params["de"] = MYMEMORY_EMAIL

    try:
        response = requests.get(API_URL, params=params, timeout=10)
    except requests.exceptions.Timeout:
        raise TranslationError("The translation service took too long. Try again.", 504)
    except requests.exceptions.ConnectionError:
        raise TranslationError(
            "Network error. Please check your internet connection.", 503
        )
    except requests.exceptions.RequestException:
        raise TranslationError("Something went wrong contacting the translation service.", 502)

    if response.status_code != 200:
        print(f"MyMemory HTTP error {response.status_code}")
        raise TranslationError("The translation service returned an error.", 502)

    try:
        data = response.json()
        status = int(data.get("responseStatus", 0))
        translated = data["responseData"]["translatedText"]
    except (ValueError, KeyError, TypeError):
        raise TranslationError("Unexpected response from the translation service.", 502)

    if status != 200 or "MYMEMORY WARNING" in str(translated).upper():
        print(f"MyMemory error {status}: {translated}")
        if status == 429 or "MYMEMORY WARNING" in str(translated).upper():
            raise TranslationError(
                "Daily free translation limit reached. Try again tomorrow, "
                "or add MYMEMORY_EMAIL to your .env file for a higher limit.",
                429,
            )
        if status == 403:
            raise TranslationError("The translation service refused the request.", 403)
        raise TranslationError("Could not translate this text.", 400)

    return html.unescape(translated)


def translate_text(text, source, target):
    """Translate text of any length, keeping line breaks."""
    translated_lines = []
    for line in text.split("\n"):
        if not line.strip():
            translated_lines.append("")  
            continue
        parts = [translate_chunk(c, source, target) for c in split_line(line, CHUNK_BYTES)]
        translated_lines.append(" ".join(parts))
    return "\n".join(translated_lines)


# ---------- ROUTE 1: HOME PAGE ----------

@app.route("/")
def home():
    return render_template("index.html")


# ---------- ROUTE 2: TRANSLATE ----------

@app.route("/translate", methods=["POST"])
def translate():
    # 1. Read the JSON sent by the browser
    data = request.get_json(silent=True)
    if not data:
        return error_response("Invalid request. Please send JSON data.", 400)

    text = data.get("text", "")
    source = data.get("source", "auto")
    target = data.get("target", "")

    # 2. Validate the text
    if not isinstance(text, str) or not text.strip():
        return error_response("Please enter some text to translate.", 400)

    if len(text) > MAX_CHARS:
        return error_response(
            f"Text is too long. Maximum is {MAX_CHARS} characters.", 400
        )

    # 3. Validate the languages
    if source != "auto" and source not in LANGUAGES:
        return error_response("Invalid source language selected.", 400)

    if target not in LANGUAGES:
        return error_response("Invalid target language selected.", 400)

    if source == target:
        return error_response(
            "Source and target languages are the same. Please choose different languages.",
            400,
        )

    # 4. Translate and handle problems
    try:
        translated = translate_text(text, source, target)
    except TranslationError as error:
        return error_response(error.message, error.status)

    return jsonify({"translatedText": translated})


# ---------- START THE SERVER ----------

if __name__ == "__main__":
    # debug=True auto-reloads when you edit code. Only for local development.
    app.run(debug=True)