# Schaukasten – Karten

Karten für den **Schaukasten**, ein Zeitstrahl-Spiel (wie Hitster) auf der TV-Box. Gesteuert wird über die Fernbedienungs-App am iPhone: Die neue Karte wird zwischen die anderen gewischt, am Fernseher dreht sie sich um und zeigt das Jahr.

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

Gleiches Jahr zählt beim Einordnen in beide Richtungen als richtig.

## Regeln

- Öffentliches Repo: keine Namen, Geburtsjahre oder Fotos aus der Familie. Persönliche Ankerkarten werden nur lokal in der App eingetragen.
- Nur belegte Jahre; Quelle ist der Wikipedia-Artikel in `wiki`.
- Bilder nur von Wikimedia Commons, mit Urheber und Lizenz in der Anzeige.

## Vorgemerkt

- **Epochen** (Impressionismus, Minimalismus …): Karten mit Zeitspanne statt Jahr (`von`/`bis`).
