"""
One-time setup: downloads the Argos translation packs (English <-> every supported language)
and warms up whisper.cpp and Chatterbox so the first click in the studio is fast.
Run:  python setup_models.py
"""
import argostranslate.package as ap

from app import LANGS, ARGOS_CODE

print("Updating Argos package index ...")
ap.update_package_index()
available = ap.get_available_packages()
installed = {(p.from_code, p.to_code) for p in ap.get_installed_packages()}

for code in LANGS:
    if code == "en":
        continue
    c = ARGOS_CODE.get(code, code)
    for pair in (("en", c), (c, "en")):
        if pair in installed:
            continue
        pkg = next((p for p in available if (p.from_code, p.to_code) == pair), None)
        if pkg is None:
            print(f"  no Argos pack for {pair[0]} -> {pair[1]} (that language will be spoken without translation)")
            continue
        print(f"  installing {pair[0]} -> {pair[1]} ...")
        ap.install_from_path(pkg.download())

print("Warming up whisper.cpp ...")
from app import stt, tts
stt()
print("Warming up Chatterbox Multilingual (first time downloads the model, a few GB) ...")
tts()
print("\nDone. Now run:  python app.py")
