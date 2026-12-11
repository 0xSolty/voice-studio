"""
Voice Studio: a local ElevenLabs-style voice studio.
whisper.cpp (speech to text) + Argos Translate (local translation) + Chatterbox (voice cloning TTS).
Everything runs on your machine.
"""
import os
import time
import uuid
import json
import shutil
import subprocess
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse

ROOT = Path(__file__).parent
OUT = ROOT / "out"
TMP = ROOT / "tmp"
OUT.mkdir(exist_ok=True)
TMP.mkdir(exist_ok=True)

VOICE = Path(os.environ.get("VOICE_WAV", ROOT / "voice.wav"))
WHISPER_MODEL = os.environ.get("WHISPER_MODEL", "small")
HISTORY_FILE = OUT / "history.json"

# Languages supported by Chatterbox Multilingual
LANGS = {
    "en": "English", "zh": "Chinese", "es": "Spanish", "pl": "Polish", "de": "German",
    "fr": "French", "it": "Italian", "pt": "Portuguese", "ja": "Japanese", "ko": "Korean",
    "ru": "Russian", "tr": "Turkish", "nl": "Dutch", "sv": "Swedish", "da": "Danish",
    "fi": "Finnish", "no": "Norwegian", "el": "Greek", "he": "Hebrew", "hi": "Hindi",
    "ar": "Arabic", "ms": "Malay", "sw": "Swahili",
}
# Argos uses a few different codes
ARGOS_CODE = {"no": "nb"}


def pick_device():
    import torch
    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


_state = {"tts": None, "stt": None, "device": None}


def tts():
    if _state["tts"] is None:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        _state["device"] = pick_device()
        print(f"[voice-studio] loading Chatterbox Multilingual on {_state['device']} ...")
        _state["tts"] = ChatterboxMultilingualTTS.from_pretrained(device=_state["device"])
    return _state["tts"]


def stt():
    if _state["stt"] is None:
        from pywhispercpp.model import Model
        print(f"[voice-studio] loading whisper.cpp model '{WHISPER_MODEL}' ...")
        _state["stt"] = Model(WHISPER_MODEL, print_progress=False, print_realtime=False)
    return _state["stt"]


def to_wav16k(src: Path) -> Path:
    dst = src.with_suffix(".16k.wav")
    if shutil.which("ffmpeg") is None:
        raise HTTPException(500, "ffmpeg not found. Install it and restart (see README).")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
                    "-ar", "16000", "-ac", "1", str(dst)], check=True)
    return dst


def translate(text: str, src: str, dst: str):
    """Translate locally with Argos. Returns (text, translated: bool)."""
    if src == dst or not text.strip():
        return text, False
    try:
        import argostranslate.translate as at
        out = at.translate(text, ARGOS_CODE.get(src, src), ARGOS_CODE.get(dst, dst))
        return out, out != text
    except Exception as e:  # missing language pack etc.
        print(f"[voice-studio] translation {src}->{dst} skipped: {e}")
        return text, False


def load_history():
    if HISTORY_FILE.exists():
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    return []


def save_history(items):
    HISTORY_FILE.write_text(json.dumps(items[-50:], ensure_ascii=False, indent=1), encoding="utf-8")


app = FastAPI(title="Voice Studio")


@app.get("/api/info")
def info():
    try:
        dev = _state["device"] or pick_device()
    except Exception:
        dev = "cpu"
    return {"voice": VOICE.name, "voice_ok": VOICE.exists(), "device": dev.upper(),
            "langs": LANGS, "whisper": WHISPER_MODEL}


@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...)):
    raw = TMP / f"{uuid.uuid4().hex}{Path(audio.filename or 'rec.webm').suffix or '.webm'}"
    raw.write_bytes(await audio.read())
    wav = to_wav16k(raw)
    segments = stt().transcribe(str(wav))
    text = " ".join(s.text.strip() for s in segments).strip()
    return {"text": text}


@app.post("/api/speak")
def speak(text: str = Form(...), lang: str = Form("en"), source: str = Form("en"),
          emotion: float = Form(0.5)):
    if not VOICE.exists():
        raise HTTPException(400, f"Put a 5-10 second recording of your voice at {VOICE}")
    if lang not in LANGS:
        raise HTTPException(400, f"Unknown language: {lang}")
    spoken, translated = translate(text, source, lang)
    t0 = time.time()
    model = tts()
    wav = model.generate(spoken, language_id=lang, audio_prompt_path=str(VOICE),
                         exaggeration=max(0.25, min(2.0, emotion)))
    import torchaudio as ta
    name = f"{time.strftime('%Y%m%d-%H%M%S')}-{lang}.wav"
    ta.save(str(OUT / name), wav, model.sr)
    seconds = round(wav.shape[-1] / model.sr, 1)
    item = {"file": name, "lang": lang, "text": spoken, "source_text": text,
            "translated": translated, "seconds": seconds, "took": round(time.time() - t0, 1)}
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


@app.get("/")
def index():
    return FileResponse(ROOT / "index.html")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 7860))
    print(f"\n  Voice Studio -> http://localhost:{port}\n")
    uvicorn.run(app, host="127.0.0.1", port=port)
