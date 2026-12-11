"""
Voice Studio: your own ElevenLabs, running on your PC.

whisper.cpp (speech to text) + Argos Translate (offline translation) + Chatterbox (voice cloning TTS).
Nothing leaves your machine.
"""
import os
import time
import json
import wave
import uuid
import shutil
import threading
import subprocess
import webbrowser
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse

ROOT = Path(__file__).parent
OUT = ROOT / "out"
TMP = ROOT / "tmp"
OUT.mkdir(exist_ok=True)
TMP.mkdir(exist_ok=True)

VOICE = Path(os.environ.get("VOICE_WAV", ROOT / "voice.wav"))
WHISPER_MODEL = os.environ.get("WHISPER_MODEL", "small")
HISTORY_FILE = OUT / "history.json"
PORT = int(os.environ.get("PORT", 7860))

# Languages supported by Chatterbox Multilingual
LANGS = {
    "en": "English", "zh": "Chinese", "es": "Spanish", "pl": "Polish", "de": "German",
    "fr": "French", "it": "Italian", "pt": "Portuguese", "ja": "Japanese", "ko": "Korean",
    "ru": "Russian", "tr": "Turkish", "nl": "Dutch", "sv": "Swedish", "da": "Danish",
    "fi": "Finnish", "no": "Norwegian", "el": "Greek", "he": "Hebrew", "hi": "Hindi",
    "ar": "Arabic", "ms": "Malay", "sw": "Swahili",
}
# Argos uses a few different language codes
ARGOS_CODE = {"no": "nb"}

_state = {"tts": None, "stt": None, "device": None, "loading": None}
_lock = threading.Lock()


def pick_device():
    import torch
    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def tts():
    with _lock:
        if _state["tts"] is None:
            from chatterbox.mtl_tts import ChatterboxMultilingualTTS
            _state["device"] = pick_device()
            _state["loading"] = "voice model"
            print(f"[voice-studio] loading Chatterbox Multilingual on {_state['device']} ...")
            _state["tts"] = ChatterboxMultilingualTTS.from_pretrained(device=_state["device"])
            _state["loading"] = None
    return _state["tts"]


def stt():
    with _lock:
        if _state["stt"] is None:
            from pywhispercpp.model import Model
            _state["loading"] = "speech model"
            print(f"[voice-studio] loading whisper.cpp model '{WHISPER_MODEL}' ...")
            _state["stt"] = Model(WHISPER_MODEL, print_progress=False, print_realtime=False)
            _state["loading"] = None
    return _state["stt"]


def wav_seconds(path: Path) -> float:
    try:
        with wave.open(str(path), "rb") as w:
            return round(w.getnframes() / float(w.getframerate()), 1)
    except Exception:
        return 0.0


def ensure_wav16k(src: Path) -> Path:
    """The page already records 16 kHz mono WAV. Other formats need ffmpeg."""
    if src.suffix.lower() == ".wav":
        return src
    if shutil.which("ffmpeg") is None:
        raise HTTPException(400, "Only WAV audio is supported without ffmpeg.")
    dst = src.with_suffix(".16k.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
                    "-ar", "16000", "-ac", "1", str(dst)], check=True)
    return dst


def translate(text: str, src: str, dst: str):
    """Translate offline with Argos. Returns (text, translated)."""
    if src == dst or not text.strip():
        return text, False
    try:
        import argostranslate.translate as at
        out = at.translate(text, ARGOS_CODE.get(src, src), ARGOS_CODE.get(dst, dst))
        return out, out.strip() != text.strip()
    except Exception as e:  # missing language pack etc.
        print(f"[voice-studio] translation {src}->{dst} skipped: {e}")
        return text, False


def load_history():
    if HISTORY_FILE.exists():
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            return []
    return []


def save_history(items):
    HISTORY_FILE.write_text(json.dumps(items[-50:], ensure_ascii=False, indent=1), encoding="utf-8")


app = FastAPI(title="Voice Studio")


@app.get("/")
def index():
    return FileResponse(ROOT / "index.html")


@app.get("/api/info")
def info():
    try:
        dev = _state["device"] or pick_device()
    except Exception:
        dev = "cpu"
    return {
        "voice": VOICE.name, "voice_ok": VOICE.exists(), "voice_seconds": wav_seconds(VOICE),
        "device": dev.upper(), "langs": LANGS, "whisper": WHISPER_MODEL,
        "loading": _state["loading"], "port": PORT,
    }


@app.post("/api/voice")
async def set_voice(audio: UploadFile = File(...)):
    """Save a new reference voice (recorded in the page)."""
    tmp = TMP / f"voice-{uuid.uuid4().hex}.wav"
    tmp.write_bytes(await audio.read())
    secs = wav_seconds(tmp)
    if secs < 3:
        tmp.unlink(missing_ok=True)
        raise HTTPException(400, "Too short. Record at least 5 seconds of normal speech.")
    shutil.move(str(tmp), VOICE)
    return {"voice": VOICE.name, "voice_seconds": secs}


@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...)):
    suffix = Path(audio.filename or "rec.wav").suffix or ".wav"
    raw = TMP / f"{uuid.uuid4().hex}{suffix}"
    raw.write_bytes(await audio.read())
    wav = ensure_wav16k(raw)
    segments = stt().transcribe(str(wav))
    text = " ".join(s.text.strip() for s in segments).strip()
    return {"text": text}


@app.post("/api/speak")
def speak(text: str = Form(...), lang: str = Form("en"), source: str = Form("en"),
          emotion: float = Form(0.5)):
    if not VOICE.exists():
        raise HTTPException(400, "Record your voice first (button in card 1).")
    if lang not in LANGS:
        raise HTTPException(400, f"Unknown language: {lang}")
    text = text.strip()
    if not text:
        raise HTTPException(400, "Nothing to say.")
    spoken, translated = translate(text, source, lang)
    t0 = time.time()
    model = tts()
    wav = model.generate(spoken, language_id=lang, audio_prompt_path=str(VOICE),
                         exaggeration=max(0.25, min(2.0, emotion)))
    import torchaudio as ta
    name = f"{time.strftime('%Y%m%d-%H%M%S')}-{lang}.wav"
    ta.save(str(OUT / name), wav, model.sr)
    item = {"file": name, "lang": lang, "text": spoken, "source_text": text,
            "translated": translated, "seconds": round(wav.shape[-1] / model.sr, 1),
            "took": round(time.time() - t0, 1)}
    hist = load_history()
    hist.append(item)
    save_history(hist)
    return item


@app.get("/api/history")
def history():
    return list(reversed(load_history()))


@app.get("/out/{name}")
def get_out(name: str):
    p = OUT / Path(name).name
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(p, media_type="audio/wav", filename=p.name)


if __name__ == "__main__":
    import uvicorn
    url = f"http://localhost:{PORT}"
    print(f"\n  Voice Studio -> {url}\n  (first click loads the models, give it a minute)\n")
    if not os.environ.get("NO_BROWSER"):
        threading.Timer(1.5, lambda: webbrowser.open(url)).start()
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")
