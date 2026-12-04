# Language Translator

**Break Language Barriers with Smart Translation**

A simple web-based Language Translation Tool built with **Python Flask** and a **real translation API (MyMemory)**.

- **Internship:** CodeAlpha, Artificial Intelligence Internship
- **Task:** Task 1, Language Translation Tool
- **Author:** Nilay Dhruv

---

## Project Description

Language Translator is a web application where a user types text, chooses a source and a target language, and gets the translated text instantly. The browser never talks to the translation service directly. It sends the text to a Flask backend, which validates the input, calls the translation API, and returns the result as JSON.

## Project Objectives

1. Create a user interface where users can enter text and select source and target languages.
2. Integrate a translation API.
3. Send the input text to the API and receive the translated response.
4. Display the translated text clearly.
5. Add copy and text-to-speech functionality.

## Features

- Translate text between **16 languages**
- **Auto Detect** source language option
- Default languages: English to Hindi
- **Swap** button to exchange languages (and texts)
- Live **character counter** (up to 5000 characters)
- **Clear** button
- **Copy** the translation to the clipboard
- **Speak** the translation aloud (browser text-to-speech)
- Loading spinner while translating
- Success and error notifications
- Long text support: the backend splits text into small pieces automatically
- Input validation and friendly error messages (empty text, invalid language, network errors, daily limit reached)
- Responsive design for mobile, tablet, and desktop
- `Ctrl + Enter` shortcut to translate

### Supported Languages

English, Hindi, Gujarati, Spanish, French, German, Japanese, Chinese, Arabic, Portuguese, Russian, Korean, Italian, Bengali, Marathi, Urdu

## Technology Stack

|        Part       |              Technology                  |
|-------------------|------------------------------------------|
| Frontend          | HTML5, CSS3, JavaScript                  |
| Backend           | Python, Flask                            |
| Translation       | MyMemory Translation API                 |
| Server to API     | Python `requests`                        |
| Browser to server | Fetch API, JSON                          |
| Text-to-speech    | Browser Web Speech API (SpeechSynthesis) |
| Copy              | Browser Clipboard API                    |
| Configuration     | `python-dotenv` (`.env` file)            |

## Project Folder Structure

```
CodeAlpha_LanguageTranslationTool/
├── app.py                 # Flask backend
├── test_backend.py        # Simple script to test the backend
├── requirements.txt       # Python packages
├── .env                   # Local settings (never uploaded)
├── .gitignore             # Files Git should ignore
├── README.md              # Project documentation
├── templates/
│   └── index.html         # The web page
└── static/
    ├── css/
    │   └── style.css      # Styling
    ├── js/
    │   └── script.js      # Button logic
    └── images/            # Screenshots
```

## How It Works

```
Browser (HTML, CSS, JS)
        |  1. Fetch POST /translate (JSON)
        v
Flask backend (app.py)
   - validates text and languages
   - splits long text into small pieces
        |  2. HTTPS GET request (requests)
        v
MyMemory Translation API
        |  3. JSON response
        v
Flask  ->  Browser  ->  Screen
```

## API Integration Details

- **API used:** [MyMemory Translation API](https://mymemory.translated.net/doc/spec.php)
- **Endpoint:** `https://api.mymemory.translated.net/get`
- **Request:** `GET` with parameters `q` (text) and `langpair` (for example `en|hi`)
- **Auto Detect:** the backend sends `Autodetect` as the source language
- **Request limit:** MyMemory accepts about 500 bytes per request, so the backend splits long text into pieces and joins the translated results
- **Free limit:** MyMemory allows a limited number of free characters per day. Adding an email in `.env` raises the limit. Check the MyMemory website for current limits.
- **Security:** no API key is needed, and the browser only talks to the Flask backend, never directly to the translation service.

The backend is written so the translation function can be replaced with another provider, such as Google Cloud Translation or Microsoft Translator, for production use.

## Installation

### Requirements

- Python 3.9 or newer
- A web browser (Chrome or Edge recommended for text-to-speech)

### Steps

1. **Download the project**

   ```
   git clone https://github.com/YOUR_USERNAME/CodeAlpha_LanguageTranslationTool.git
   cd CodeAlpha_LanguageTranslationTool
   ```

2. **Create a virtual environment**

   ```
   python -m venv venv
   ```

3. **Activate it**

   Windows:
   ```
   venv\Scripts\activate
   ```
   Mac / Linux:
   ```
   source venv/bin/activate
   ```

4. **Install dependencies**

   ```
   pip install -r requirements.txt
   ```

5. **Create a `.env` file** in the project folder and add (optional, raises the free daily limit):

   ```
   MYMEMORY_EMAIL=your_email@example.com
   ```

## How to Run

```
python app.py
```

Then open your browser and go to:

```
http://127.0.0.1:5000
```

Press `Ctrl + C` in the terminal to stop the server.

## Testing the Backend

```
python test_backend.py
```

This sends sample requests (English to Hindi, Auto Detect, empty text, invalid language) and prints the status and reply.

## Screenshots

Add your screenshots to `static/images/` and update the file names below.

|            Home page            |           Translation result        |
|---------------------------------|-------------------------------------|
| ![Home](static/images/home.png) | ![Result](static/images/result.png) |

## Future Improvements

- Translation history saved in the browser (localStorage)
- Dark mode toggle
- Stop-speaking button
- Switch to Google Cloud Translation or Microsoft Translator for higher quality and limits
- Show the detected language when using Auto Detect
- Deploy online (for example on Render or PythonAnywhere)
- Support for more languages

## Author

**Nilay Dhruv**
CodeAlpha Artificial Intelligence Intern

- GitHub: https://github.com/Nilay-Dhruv
- LinkedIn: https://www.linkedin.com/in/nilay-dhruv-89837b295

## Acknowledgements

- [CodeAlpha](https://www.codealpha.tech/) for the internship opportunity
- [MyMemory](https://mymemory.translated.net/) for the free translation API
