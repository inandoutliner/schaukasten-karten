#!/usr/bin/env python3
"""Bilder für den Schaukasten vorbereiten.

Holt zu jeder Karte das Bild von Wikimedia Commons (Feld `bild`, sonst Hauptbild des
Wikipedia-Artikels aus `wiki`), schneidet es zu, verkleinert es und legt es als
`bilder/<id>.webp` ab. Urheber und Lizenz kommen nach `bilder.json`.

Box, iPhone und Web-App laden danach nur noch diese fertigen Dateien und fragen
nicht mehr selbst bei Wikipedia nach.

    python3 werkzeuge/bilder.py          # nur neue oder geänderte Karten
    python3 werkzeuge/bilder.py --alle   # alles neu holen
    python3 werkzeuge/bilder.py cheops   # nur diese Karte(n)

Braucht Pillow (pip install pillow).
"""
import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from html import unescape
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parent.parent
KARTEN = REPO / "karten.json"
ORDNER = REPO / "bilder"
LISTE = REPO / "bilder.json"

AGENT = "Schaukasten/1.0 (Bildvorbereitung; github.com/inandoutliner/schaukasten-karten)"
API = "https://de.wikipedia.org/w/api.php"  # findet auch Dateien von Commons

KURZ = 420        # kürzere Seite in Pixeln
LANG_MAX = 1.6    # längere Seite höchstens 1,6 × kürzere, der Rest wird mittig abgeschnitten
QUALITAET = 74


def hole(url, versuche=5):
    for n in range(versuche):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception as e:
            if n == versuche - 1:
                raise
            # 429 = zu viele Abrufe: so lange warten, wie Wikimedia sagt (sonst immer länger)
            warte = 5 * (n + 1)
            if getattr(e, "code", 0) == 429:
                try:
                    warte = max(warte, int(e.headers.get("Retry-After", "0")))
                except ValueError:
                    pass
                warte = max(warte, 20 * (n + 1))
            time.sleep(min(warte, 120))


def api(**p):
    p.update(format="json", formatversion="2")
    return json.loads(hole(API + "?" + urllib.parse.urlencode(p)))


def ohne_html(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", unescape(s)).strip()


def datei_fuer(k):
    """Commons-Dateiname der Karte: von Hand ausgesucht oder Hauptbild des Artikels."""
    if k.get("bild"):
        return k["bild"]
    r = api(action="query", prop="pageimages", piprop="name", redirects=1, titles=k["wiki"])
    for seite in r["query"].get("pages", []):
        if seite.get("pageimage"):
            return seite["pageimage"]
    return ""


def info(datei):
    r = api(action="query", prop="imageinfo", iiprop="url|extmetadata",
            iiurlwidth=960, titles="Datei:" + datei)  # 960 = Standardgröße, andere Breiten bremst Wikimedia
    seite = r["query"]["pages"][0]
    if "imageinfo" not in seite:
        raise ValueError("Datei nicht gefunden: " + datei)
    ii = seite["imageinfo"][0]
    md = ii.get("extmetadata", {})
    wer = ohne_html(md.get("Artist", {}).get("value", ""))
    liz = ohne_html(md.get("LicenseShortName", {}).get("value", ""))
    if len(wer) > 60:
        wer = wer[:57] + "…"
    urheber = " · ".join([t for t in (wer, liz) if t] + ["Wikimedia Commons"])
    return ii.get("thumburl") or ii["url"], urheber


def zuschneiden(daten):
    bild = Image.open(io.BytesIO(daten))
    bild.load()
    if bild.mode in ("RGBA", "LA", "P"):
        bild = bild.convert("RGBA")
        grund = Image.new("RGB", bild.size, (250, 247, 240))  # Kartenpapier statt Schwarz
        grund.paste(bild, mask=bild.split()[-1])
        bild = grund
    else:
        bild = bild.convert("RGB")
    b, h = bild.size
    # zu lange Seite mittig kappen
    if b > h * LANG_MAX:
        nb = int(h * LANG_MAX)
        bild = bild.crop(((b - nb) // 2, 0, (b - nb) // 2 + nb, h))
    elif h > b * LANG_MAX:
        nh = int(b * LANG_MAX)
        bild = bild.crop((0, (h - nh) // 2, b, (h - nh) // 2 + nh))
    b, h = bild.size
    f = KURZ / min(b, h)
    if f < 1:
        bild = bild.resize((round(b * f), round(h * f)), Image.LANCZOS)
    out = io.BytesIO()
    bild.save(out, "WEBP", quality=QUALITAET, method=6)
    return out.getvalue(), bild.size


def main(args):
    alle = "--alle" in args
    nur = {a for a in args if not a.startswith("--")}
    karten = json.loads(KARTEN.read_text("utf-8"))["karten"]
    liste = json.loads(LISTE.read_text("utf-8")) if LISTE.exists() else {}
    ORDNER.mkdir(exist_ok=True)
    fehler = []
    neu = 0
    for k in karten:
        kid = k["id"]
        if nur and kid not in nur:
            continue
        quelle = k.get("bild") or "wiki:" + k.get("wiki", "")
        ziel = ORDNER / (kid + ".webp")
        alt = liste.get(kid, {})
        if not alle and not nur and alt.get("quelle") == quelle and ziel.exists():
            continue
        try:
            datei = datei_fuer(k)
            if not datei:
                raise ValueError("kein Bild im Artikel " + k.get("wiki", ""))
            url, urheber = info(datei)
            daten, (b, h) = zuschneiden(hole(url))
            ziel.write_bytes(daten)
            liste[kid] = {"quelle": quelle, "datei": datei, "urheber": urheber, "b": b, "h": h}
            neu += 1
            print(f"✓ {kid:28} {b}×{h}  {len(daten) // 1024} KB")
        except Exception as e:
            fehler.append(kid)
            print(f"✗ {kid:28} {e}")
        time.sleep(1.5)  # Wikimedia schonen

    # Bilder von gelöschten Karten wegräumen
    ids = {k["id"] for k in karten}
    for kid in list(liste):
        if kid not in ids:
            del liste[kid]
            (ORDNER / (kid + ".webp")).unlink(missing_ok=True)

    sortiert = {kid: liste[kid] for kid in sorted(liste)}
    LISTE.write_text(json.dumps(sortiert, ensure_ascii=False, indent=1) + "\n", "utf-8")
    groesse = sum(p.stat().st_size for p in ORDNER.glob("*.webp"))
    print(f"\n{neu} Bilder neu, {len(liste)} insgesamt, {groesse / 1e6:.1f} MB. Fehler: {len(fehler)} {' '.join(fehler)}")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
