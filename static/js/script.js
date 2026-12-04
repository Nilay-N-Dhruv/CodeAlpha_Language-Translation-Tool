const sourceLang   = document.getElementById("sourceLang");
const targetLang   = document.getElementById("targetLang");
const swapBtn      = document.getElementById("swapBtn");
const inputText    = document.getElementById("inputText");
const outputText   = document.getElementById("outputText");
const charCount    = document.getElementById("charCount");
const clearBtn     = document.getElementById("clearBtn");
const translateBtn = document.getElementById("translateBtn");
const copyBtn      = document.getElementById("copyBtn");
const speakBtn     = document.getElementById("speakBtn");
const loading      = document.getElementById("loading");
const toast        = document.getElementById("toast");

const MAX_CHARS = 5000;

const VOICE_CODES = {
    "en": "en-US", "hi": "hi-IN", "gu": "gu-IN", "es": "es-ES",
    "fr": "fr-FR", "de": "de-DE", "ja": "ja-JP", "zh-CN": "zh-CN",
    "ar": "ar-SA", "pt": "pt-BR", "ru": "ru-RU", "ko": "ko-KR",
    "it": "it-IT", "bn": "bn-IN", "mr": "mr-IN", "ur": "ur-PK"
};

let toastTimer;

function showToast(message, isError = false) {
    toast.textContent = message;
    toast.classList.toggle("error", isError);
    toast.classList.remove("hidden");

    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.add("hidden"), 3500);
}

function updateCharCount() {
    charCount.textContent = `${inputText.value.length} / ${MAX_CHARS}`;
}

inputText.addEventListener("input", updateCharCount);

async function translate() {
    const text = inputText.value.trim();
    const source = sourceLang.value;
    const target = targetLang.value;
    if (!text) {
        showToast("Please enter some text to translate.", true);
        inputText.focus();
        return;
    }
    if (source === target) {
        showToast("Source and target languages are the same.", true);
        return;
    }

    translateBtn.disabled = true;
    loading.classList.remove("hidden");
    outputText.textContent = "";

    try {
        const response = await fetch("/translate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text, source, target })
        });

        const data = await response.json();

        if (!response.ok) {
            showToast(data.error || "Something went wrong.", true);
        } else {
            outputText.textContent = data.translatedText;
        }
    } catch (error) {
        showToast("Cannot reach the server. Is app.py running?", true);
    } finally {
        translateBtn.disabled = false;
        loading.classList.add("hidden");
    }
}

translateBtn.addEventListener("click", translate);
inputText.addEventListener("keydown", (event) => {
    if (event.ctrlKey && event.key === "Enter") {
        translate();
    }
});

clearBtn.addEventListener("click", () => {
    inputText.value = "";
    outputText.textContent = "";
    updateCharCount();
    window.speechSynthesis.cancel();
    inputText.focus();
});

swapBtn.addEventListener("click", () => {
    if (sourceLang.value === "auto") {
        showToast("Choose a specific source language to swap.", true);
        return;
    }
    const oldSource = sourceLang.value;
    sourceLang.value = targetLang.value;
    targetLang.value = oldSource;

    const translated = outputText.textContent;
    if (translated) {
        outputText.textContent = inputText.value;
        inputText.value = translated;
        updateCharCount();
    }
});

//copy the text/output
copyBtn.addEventListener("click", async () => {
    const text = outputText.textContent;

    if (!text) {
        showToast("Nothing to copy yet.", true);
        return;
    }

    try {
        await navigator.clipboard.writeText(text);
        showToast("Translation copied!");
    } catch (error) {
        showToast("Could not copy. Please copy it manually.", true);
    }
});


// SPEAK the text/output
speakBtn.addEventListener("click", () => {
    const text = outputText.textContent;

    if (!text) {
        showToast("Nothing to read yet.", true);
        return;
    }

    if (!("speechSynthesis" in window)) {
        showToast("Your browser does not support text-to-speech.", true);
        return;
    }

    const langCode = VOICE_CODES[targetLang.value] || "en-US";

    window.speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(text);
    speech.lang = langCode;

    speech.onerror = () => {
        showToast("Could not read this aloud on your device.", true);
    };

    window.speechSynthesis.speak(speech);
});

updateCharCount();