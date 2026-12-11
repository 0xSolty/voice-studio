<p align="center"><img src="assets/banner.png" alt="Voice Studio: your own ElevenLabs on your PC" width="100%"></p>

<p align="center">
  <b>Your own ElevenLabs, running on your PC.</b><br>
  Clone your voice from 10 seconds of audio. Talk in English, hear it back in 23 languages, in your voice.<br>
  No account. No credits. Nothing leaves your machine.
</p>

<p align="center">
  <img alt="Python 3.11" src="https://img.shields.io/badge/python-3.11-3776AB?logo=python&logoColor=white">
  <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-green">
  <img alt="Runs locally" src="https://img.shields.io/badge/runs-100%25%20local-ff7a45">
  <img alt="Built with Claude Code" src="https://img.shields.io/badge/built%20with-Claude%20Code-d97757">
</p>

---

## What it does

1. **Record your voice once.** Hit the button, read anything for 10 seconds. That clip is your whole clone.
2. **Talk or type.** whisper.cpp writes down what you said.
3. **Pick a language.** Argos translates it offline.
4. **Hear yourself.** Chatterbox speaks it in your voice, with an emotion slider from flat to dramatic.

Every clip is saved to `out/` and carries Chatterbox's built-in PerTh watermark, so it can always be identified as AI-generated.

## vs ElevenLabs

| | ElevenLabs Pro | Voice Studio |
|---|---|---|
| Price | $99 / month | $0 |
| Voice clone | yes | yes, from 10 s of audio |
| Monthly limit | credits | none |
| Your audio | uploaded to their servers | stays on your PC |
| Works offline | no | yes, after setup |

ElevenLabs still wins on polish and the very top end of voice quality. Voice Studio wins on price, privacy and limits.

## Quick start

### Windows

1. [Download the ZIP](https://github.com/0xSolty/voice-studio/archive/refs/heads/main.zip) and unzip it.
2. Double-click **`install.bat`**. It installs Python 3.11 if needed, then everything else. Grab a coffee: the first run downloads a few GB of models.
3. Double-click **`start.bat`**. The studio opens in your browser.

### macOS / Linux

```bash
git clone https://github.com/0xSolty/voice-studio
cd voice-studio
./install.sh
./start.sh
```

Needs Python 3.11 (`brew install python@3.11` or `sudo apt install python3.11 python3.11-venv`).

## Speed

| Hardware | One short sentence |
|---|---|
| NVIDIA GPU | a few seconds |
| Apple Silicon | around 10 s |
| CPU only | 10 s to a minute |

On an NVIDIA card, check `python -c "import torch; print(torch.cuda.is_available())"` inside the `.venv`. If it prints `False`, install the CUDA build of PyTorch from [pytorch.org](https://pytorch.org/get-started/locally/).

## Troubleshooting

- **Microphone does nothing:** allow mic access for `localhost` in your browser.
- **A language is spoken in English:** there is no offline translation pack for it yet. Type the text in that language instead.
- **First click is slow:** the models load on first use. After that it's much faster.
- **Install failed:** open an issue and paste the red text from the installer.

## FAQ

**Is it really free?**
Yes. Everything is open source and runs on your own hardware. No account, no API keys, no subscription.

**Does it work without internet?**
After `install.bat` has downloaded the models once, yes. Recording, translation and voice generation all run offline.

**How good is the clone?**
Close enough that people who know you will recognise it, especially with a clean 10-second recording. It's not studio-perfect, and accents can drift a little in some languages.

**Can I use it for YouTube, TikTok or podcasts?**
Yes, the code and the models are MIT licensed. Use your own voice, and keep the watermark in.

**Is cloning someone else's voice allowed?**
Only with their permission. Using someone's voice without consent can be illegal where you live, and it's against the rules of this project.

**Which languages?**
English, Chinese, Spanish, Polish, German, French, Italian, Portuguese, Japanese, Korean, Russian, Turkish, Dutch, Swedish, Danish, Finnish, Norwegian, Greek, Hebrew, Hindi, Arabic, Malay and Swahili.

## Roadmap

- [x] Voice clone from a 10-second recording in the browser
- [x] Speak → translate → hear it in your voice, 23 languages
- [x] One-click install on Windows
- [ ] Dub a whole video: drop an MP4, get it back in another language
- [ ] Several saved voices, switch between them
- [ ] Local API, so other apps and agents can talk in your voice
- [ ] Faster CPU mode

Ideas and pull requests are welcome.

## Built on

- [resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox): voice cloning TTS, 23 languages, MIT
- [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp) via [pywhispercpp](https://github.com/absadiki/pywhispercpp): speech to text
- [argosopentech/argos-translate](https://github.com/argosopentech/argos-translate): offline translation

All the heavy lifting is done by these projects. This repo is the glue and the UI, built with Claude Code.

## Rules

Clone only your own voice, or the voice of someone who said yes. Don't use it to impersonate anyone.

## License

MIT. Made by [@0xSolty](https://x.com/0xSolty).
