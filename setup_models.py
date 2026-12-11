"""
One-time setup: downloads the offline translation packs (English <-> every supported language)
and the speech + voice models, so the first click in the studio is fast.
Run:  python setup_models.py   (install.bat / install.sh run it for you)
"""
import argostranslate.package as ap

from app import LANGS, ARGOS_CODE, stt, tts

print("\n[1/3] Translation packs")
ap.update_package_index()
available = ap.get_available_packages()
installed = {(p.from_code, p.to_code) for p in ap.get_installed_packages()}
for code in LANGS:
    if code == "en":
        continue
    c = ARGOS_CODE.get(code, code)
    pair = ("en", c)
    if pair in installed:
        continue
    pkg = next((p for p in available if (p.from_code, p.to_code) == pair), None)
    if pkg is None:
        print(f"  - no offline pack for English -> {code} (that language is spoken without translation)")
        continue
    print(f"  - English -> {code}")
    ap.install_from_path(pkg.download())

print("\n[2/3] Speech model (whisper.cpp)")
stt()
print("\n[3/3] Voice model (Chatterbox Multilingual, a few GB the first time)")
tts()
print("\nAll set.")
