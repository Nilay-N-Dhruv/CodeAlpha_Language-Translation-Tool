from app import app

client = app.test_client()


def check(title, body):
    response = client.post("/translate", json=body)
    print(f"\n{title}")
    print("Status:", response.status_code)
    print("Reply: ", response.get_json())


check("1. English to Hindi",
      {"text": "Hello, how are you?", "source": "en", "target": "hi"})

check("2. Auto Detect (French to English)",
      {"text": "Bonjour tout le monde", "source": "auto", "target": "en"})

check("3. Empty text (should fail)",
      {"text": "   ", "source": "en", "target": "hi"})

check("4. Fake language (should fail)",
      {"text": "Hello", "source": "en", "target": "xyz"})