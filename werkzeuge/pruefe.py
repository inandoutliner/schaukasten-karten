#!/usr/bin/env python3
"""Karten prüfen, bevor sie auf die Box kommen.

    python3 werkzeuge/pruefe.py

Fehler (Abbruch): doppelte oder kaputte IDs, fehlende Pflichtfelder, Jahr keine Zahl,
Karte ohne fertiges Bild. Hinweise (nur Anzeige): unbekanntes Fach, sehr langer Text.
Braucht nur Python, kein Pillow.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FAECHER = {"Weltgeschichte", "Bauen & Erfinden", "Hamburg", "Neuseeland", "Kunst", "Design",
           "Musik", "Entdeckungen", "Bremen", "Medizin"}
TEXT_MAX = 230
TITEL_MAX = 46   # mehr passt nicht auf die kleine Karte im Zeitstrahl


def main():
    karten = json.loads((REPO / "karten.json").read_text("utf-8"))["karten"]
    liste_pfad = REPO / "bilder.json"
    liste = json.loads(liste_pfad.read_text("utf-8")) if liste_pfad.exists() else {}
    fehler, hinweise = [], []

    for kid, n in Counter(k.get("id", "") for k in karten).items():
        if n > 1:
            fehler.append(f"{kid}: ID kommt {n}× vor")

    for k in karten:
        kid = k.get("id", "")
        if not re.fullmatch(r"[a-z0-9]+", kid):
            fehler.append(f"{kid or '(leer)'}: ID nur aus Kleinbuchstaben und Ziffern")
        for feld in ("titel", "fach", "wiki", "text"):
            if not str(k.get(feld, "")).strip():
                fehler.append(f"{kid}: {feld} fehlt")
        if not isinstance(k.get("jahr"), int):
            fehler.append(f"{kid}: jahr ist keine ganze Zahl")
        if k.get("fach") and k["fach"] not in FAECHER:
            hinweise.append(f"{kid}: neues Fach „{k['fach']}“ (bei Absicht oben in FAECHER ergänzen)")
        if len(k.get("text", "")) > TEXT_MAX:
            hinweise.append(f"{kid}: Text hat {len(k['text'])} Zeichen (passt am Fernseher knapp)")
        if len(k.get("titel", "")) > TITEL_MAX:
            hinweise.append(f"{kid}: Titel hat {len(k['titel'])} Zeichen (höchstens {TITEL_MAX})")
        if re.search(r"\b1[0-9]{3}\b|\b20[0-9]{2}\b", k.get("titel", "")):
            hinweise.append(f"{kid}: Titel verrät das Jahr")
        if kid not in liste or not (REPO / "bilder" / f"{kid}.webp").exists():
            fehler.append(f"{kid}: kein fertiges Bild (werkzeuge/bilder.py laufen lassen)")

    for h in hinweise:
        print("·", h)
    for f in fehler:
        print("✗", f)
    print(f"\n{len(karten)} Karten, {len(fehler)} Fehler, {len(hinweise)} Hinweise.")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
