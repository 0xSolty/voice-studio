# Voice Studio

Your own ElevenLabs, running on your PC. Clone your voice from 5 seconds of audio, talk in English and hear it back in 23 languages, in your voice. No credits, no monthly cap, nothing gets uploaded.

Built with Claude Code on top of 3 free open-source projects:

- [resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox): voice cloning text-to-speech, 23 languages, MIT
- [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp): speech to text (via `pywhispercpp`)
- [argosopentech/argos-translate](https://github.com/argosopentech/argos-translate): offline translation

## What it does

1. Click the mic and talk (or type).
2. whisper.cpp writes down what you said.
3. Argos translates it to the language you pick.
4. Chatterbox reads it back in your voice, with an emotion slider from flat to dramatic.

Every clip is saved to `out/` and carries Chatterbox's built-in PerTh watermark, so it can be identified as AI-generated.

## Install

You need **Python 3.11** and **ffmpeg**. An NVIDIA GPU makes it fast; it also runs on CPU and Apple Silicon, just slower.

```bash
git clone https://github.com/0xSolty/voice-studio
cd voice-studio
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

ffmpeg: `winget install ffmpeg` (Windows), `brew install ffmpeg` (macOS), `sudo apt install ffmpeg` (Linux).

GPU (NVIDIA): if `python -c "import torch; print(torch.cuda.is_available())"` prints `False`, install the CUDA build of PyTorch from pytorch.org.

## Your voice

Record 5 to 10 seconds of yourself talking normally, in a quiet room, and save it as `voice.wav` in this folder.

## Run

```bash
python setup_models.py   # once: downloads translation packs and models (a few GB)
python app.py            # then open http://localhost:7860
```

## Rules

Clone only your own voice, or the voice of someone who said yes. Don't use it to impersonate people.

## Credits

All the heavy lifting is done by the projects above. This repo is the glue and the UI.

MIT license.
