# Schaukasten – Karten

Karten für den **Schaukasten**, ein Zeitstrahl-Spiel (wie Hitster) auf der TV-Box. Gesteuert wird über die Fernbedienungs-App am iPhone: Die neue Karte wird zwischen die anderen gewischt, am Fernseher dreht sie sich um und zeigt das Jahr.

**Auf dem Handy spielen:** [inandoutliner.github.io/schaukasten-karten](https://inandoutliner.github.io/schaukasten-karten/) – gemeinsam (ein Zeitstrahl) oder gegeneinander (Handy reihum), Karte hochziehen oder Lücke antippen. In Safari „Zum Home-Bildschirm“, dann klappt es auch offline. Spielstand, Ankerkarten und aussortierte Karten bleiben nur auf dem Gerät.

Die Box-App lädt `karten.json` von hier, so wie die Musiktruhe ihre Listen aus [musik-listen](https://github.com/inandoutliner/musik-listen) lädt. Neue Karten können also dazukommen, ohne dass die App neu gebaut wird.

## Aufbau einer Karte

| Feld | Bedeutung |
|---|---|
| `id` | kurzer Schlüssel, nie ändern (daran hängen Stempel und Statistik) |
| `titel` | Vorderseite, ohne Jahreszahl |
| `jahr` | Rückseite; negativ = vor Christus |
| `ungefaehr` | `true` → Rückseite zeigt „um …“ |
| `fach` | Weltgeschichte, Bauen & Erfinden, Hamburg, Neuseeland, Kunst, Design, Musik, Entdeckungen, Bremen |
| `wiki` | Titel des deutschen Wikipedia-Artikels; Quelle für Jahr und Bilder |
| `bild` | Dateiname auf Wikimedia Commons (von Hand ausgesucht); leer → Hauptbild des Artikels |
| `text` | zwei Sätze für Kinder, selbst geschrieben (kein Wikipedia-Text) |
| `lat`, `lon`, `ort` | optional: wo es war (Grad, Norden/Osten positiv) und Ortsname – macht die Karte zur Weltkarten-Karte |

Gleiches Jahr zählt beim Einordnen in beide Richtungen als richtig.

## Bilder

Die Bilder liegen fertig vorbereitet im Repo: `bilder/<id>.webp` (kürzere Seite 420 px, etwa 30 KB), Urheber und Lizenz in `bilder.json`. Box, iPhone und Web-App laden nur diese Dateien und fragen nicht selbst bei Wikipedia nach.

- **Neue Karte:** in `karten.json` eintragen und pushen. Eine GitHub Action („Bilder vorbereiten“) holt das Bild, legt es ins Repo und prüft danach alle Karten. Danach einmal „Pull“ in GitHub Desktop.
- **Von Hand:** `python3 werkzeuge/bilder.py` (nur neue oder geänderte Karten; `--alle` holt alles neu, `cheops` nur diese Karte). Braucht Pillow (`pip install pillow`).
- **Prüfen:** `python3 werkzeuge/pruefe.py` meldet doppelte IDs, fehlende Felder, Karten ohne Bild und Titel, die das Jahr verraten.
- Ein anderes Bild für eine Karte: Dateinamen in `bild` ändern, das Bild wird beim nächsten Lauf neu geholt.

## Web-App

- `index.html` (Spiel, alles in einer Datei), `sw.js` (Offline-Speicher), `manifest.webmanifest`, Icons.
- Schriften wie auf dem Fernseher: Handschrift für Ansagen, „Kartendruck“ (aus Jost, SIL Open Font License) für Karten und Text (`schrift/`).
- Die Spielregeln entsprechen der Box: gleiches Jahr zählt in beide Richtungen, Ankerkarten zählen nicht mit.
- **Mischen:** Etwa 4 von 5 Karten sind noch nie gespielt worden, dazwischen Wiederholungen: zuerst die falsch gelegten, dann die, die am längsten her sind. Der Verlauf liegt nur auf dem Gerät (am Fernseher auf der Box).
- **Fernseh-Betriebsart:** In der RC App (Fernbedienung) führt die Box das Spiel und der Fernseher zeigt an; die Seite schickt nur Spielzüge. Die App reicht sie über `window.webkit.messageHandlers.box` an die Box weiter. Im normalen Browser spielt man nur auf dem Handy.

## Regeln

- Öffentliches Repo: keine Namen, Geburtsjahre oder Fotos aus der Familie. Persönliche Ankerkarten werden nur lokal in der App eingetragen.
- Nur belegte Jahre; Quelle ist der Wikipedia-Artikel in `wiki`.
- **Titel = was in genau diesem Jahr passiert ist**, als kurzer Satz mit Verb: wer tut was? („Der Bremer Bürgerpark wird angelegt“, nicht „Der Bremer Bürgerpark“; „Das Hubble-Teleskop fliegt ins All“, nicht „Das Hubble-Teleskop“). Probe: Passt die Frage „Was ist 1866 passiert?“ – und beantwortet der Titel sie? Höchstens 46 Zeichen, sonst passt er nicht auf die kleine Karte.
- Bilder nur von Wikimedia Commons. Urheber und Lizenz stehen gesammelt unter „Bildnachweise“ auf der Startseite der Web-App, nicht im Spiel.

## Weltkarte (zweites Spiel, nur mit Fernseher)

Karten mit `lat`/`lon` lassen sich statt auf dem Zeitstrahl auf der Weltkarte suchen: Erdteil antippen, die Karte zoomt hinein, Pin setzen, „Hier ist es“. Am Fernseher wandert der Pin live mit, beim Aufdecken erscheinen der echte Ort und die Entfernung. Wertung: bis 300 km ★★★, bis 1000 km ★★, bis 2500 km ★.

- Umrisse: `welt.json` (vereinfacht aus [johan/world.geo.json](https://github.com/johan/world.geo.json), Unlicense, nach Natural Earth), dazu die Erdteil-Ausschnitte zum Hineinzoomen.
- Erst 50 Testkarten haben einen Ort. Weitere: `lat`, `lon`, `ort` ergänzen.

## Vorgemerkt

- **Epochen** (Impressionismus, Minimalismus …): Karten mit Zeitspanne statt Jahr (`von`/`bis`).
