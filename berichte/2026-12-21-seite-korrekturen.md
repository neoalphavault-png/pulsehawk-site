FÜR DAS FENSTER

- **Roter Lauf behoben:** PR #111 ist gemergt (Selbst-Merge, Merge-Commit f6066e1). Der Bot-Lauf vom 19.12., 21:39 UTC war grün und hat 2d, 24h und das Ergebnis von TE-001 eingetragen (Commit 10afd0d).
  - Auf pulsehawk.io/track-record steht jetzt ein Hinweis, dass die beiden Stufen vor dem Ereignis im Zähl-Repo lagen.
  - Die Commits stehen dort ohne Link, siehe Punkt 1.
- **/contact:** X-Link zeigt auf x.com/pulsehawkio. Das Budget-Feld und die Budget-Frage sind weg, das Formular schickt `BUDGET=not asked`. Der Platzhalter lautet „Two weeks around a hard fork“.
- **NU8 auf der Startseite: nicht gebaut.** In pulsehawk/methods gibt es keine NU8-Datendatei (letzter Commit auf main 7.12.2026). Zahlen aus dem Auftragstext übernehme ich nicht.
- **Vergangene Termine:** sechs Stellen, unten aufgelistet. Behoben sind /track-record (durch #111) und der Platzhalter auf /contact. Die übrigen vier bleiben bis zu deiner Entscheidung.
- **Kopf:** PR #112, Branch `site/seite-korrekturen`, nach dem Merge von #111 auf main 10afd0d gerebaset. Ben merged.

# Seite zur Zcash-Abstimmung: sechs Korrekturen (Auftrag 19.12.2026)

## 1. Roter Lauf track record events: behoben

Der ausführliche Bericht steht in `berichte/2026-12-17-te-abschnitt.md`, seit dem Merge von #111 auch auf main.

**Ursache**
- Rot seit 3.12.2026, 05:19 UTC, nicht erst seit 12.12. Bis 19.12. waren es 40 rote Läufe in Folge.
- Seit der 2d-Stufe hatte der TE-001-Abschnitt auf /track-record mehr als 250 Wörter (zuletzt 318). `b2b_check` brach deshalb vor dem Commit ab.
- TE_QUELLE war in Ordnung, in den Repo-Einstellungen ist nichts zu setzen.

**Fix (PR #111)**
- TE-001 steht jetzt in zwei Abschnitten. Bänder am Tag der Prognose stehen nur mit Uhrzeit.
- Neu nach Bens Auftrag vom 19.12.: eine Zeile „Note“ im ersten Abschnitt. Sie hat Bens Text Wort für Wort, dazu die Commits 65e2e0a2 (2.12.2026, 14:23 UTC) und eb11b1cd (3.12.2026, 18:17 UTC).
  - Beide Commits habe ich im Zähl-Repo gelesen. Sie enthalten die 2d- und die 24h-Prognose genau so, wie sie jetzt auf der Seite stehen.
- **Abweichung vom Auftrag:** Die Commits stehen ohne Link.
  - Die Adresse eines Commits dort enthält den Repo-Namen „kaspa-pulse“. Seit 3.11. darf pulsehawk.io Kaspa Pulse auch in Links nicht nennen.
  - `b2b_check` prüft das im rohen HTML. Mit Link wäre der Bot-Lauf an derselben Stelle wieder rot geworden.
- `te_sync.py` übernimmt nur `forecasts` und `result`. `note` und `note_commits` bleiben erhalten, ein neuer Fall im Selbsttest prüft das.
- Den nächsten Bot-Lauf habe ich vorher in einer getrennten Arbeitskopie nachgestellt.
  - Die Schritte `te_sync`, `b2b_pages`, `b2b_check track-record.html` und `secret_scan --baum` waren alle grün.
  - Die Abschnitte hatten 129 und 170 Wörter.
- Keine Workflow-Datei geändert.

**Selbst-Merge und Abnahme**
- **PR #111:** Merge-Commit f6066e1, 19.12., 19:38 UTC, nach der Regel vom 26.10.: keine Workflow-, deploy- oder c2-Datei, Checks grün, Textregeln bestanden.
- **Live nach dem Merge:** Die Zeile „Note“ steht auf pulsehawk.io/track-record.
- **Erster Bot-Lauf nach dem Merge:** Run 50543063327, 19.12., 21:39 UTC, grün, Commit 10afd0d „prognose 2d, prognose 24h, ergebnis“.
  - Den stündlichen Termin habe ich nicht abgewartet. Der Zeitplan war seit 18:37 UTC ausgeblieben, GitHub startete ihn zuletzt nur alle 4 bis 6 Stunden.
  - Deshalb habe ich denselben Workflow über `workflow_dispatch` gestartet. Die Schritte sind dieselben.
- **Abnahme auf pulsehawk.io/track-record, 19.12., nach 21:40 UTC:**
  - Forecast 2 days before 5 December 2026, 00:35 UTC, published 2 December 2026, 14:23 UTC.
  - Forecast 24 hours before 5 December 2026, 00:40 UTC, published 3 December 2026, 18:16 UTC.
  - Result 5 December 2026, 00:32 UTC by header time, counted, DAA score 610,101,003.
  - Zähler: 2 im 80-%-Band, 0 nur im 95-%-Band, 2 außerhalb, 0 offen.
  - Die Zeile „Note“ ist noch da. „Not published yet“ und „Not counted yet“ stehen nicht mehr auf der Seite.

## 2. /contact, X-Link

`x.com/gokugalax` (Link und Linktext) ist ersetzt durch `x.com/pulsehawkio`. Das war die einzige Stelle im Repo. Auf /contact und in llms.txt steht kein Wort zu Kaspa Pulse.

## 3. /contact, Budget-Feld

- **Entfernt:** das Feld „Budget range“ mit allen sechs Stufen und die FAQ „Do I need a fixed budget?“, auch aus dem FAQ-Schema.
- **Angepasst:** Lead („Three questions and your email.“) und Beschreibung nennen kein Budget mehr. Die Beschreibung hat 152 Zeichen, llms.txt folgt ihr.
- **Formularempfang:** Er läuft über ein Brevo-Formular, das die Felder als Kontaktattribute speichert, darunter `BUDGET`. Ob Brevo das Attribut als Pflichtfeld führt, kann ich von hier nicht einsehen. Deshalb schickt das Formular ein verstecktes Feld `BUDGET` mit dem festen Wert „not asked“. Damit kommt eine Anfrage auch dann an, wenn Brevo das Feld verlangt.
- **Mailto-Weg:** Die Ersatzlösung ohne Brevo nennt kein Budget mehr.
- **Textprüfung:** `scripts/b2b_check.py` hatte eine Ausnahme für die Beträge im Budget-Feld auf /contact. Die ist entfallen, ein Betrag ist jetzt auch dort rot. Der Selbsttest ist angepasst und hat weiter 32 Fälle.

## 4. /contact, Platzhalter

„Launch on 3 December 2026“ ist ersetzt durch „Two weeks around a hard fork“.

## 5. Startseite, NU8-Eintrag: nicht umgesetzt

Der Auftrag verlangt alle Zahlen aus der Datendatei in pulsehawk/methods. Dort gibt es keine:
- Ich habe alle Branches geprüft (`main`, `data/zcash-mainnet-nu7-30d`, `fix/selftests-window-docs`, `listener/programs`, `bch-tempnet/analysis`, `headers/bch-mainnet`).
- Keine Datei und kein Ordner betrifft NU8. Der letzte Commit auf main ist vom 7.12.2026, also vor der Aktivierung.
- Unser eigener Kalender (`data/upgrades.json`) führt NU8 weiter als „proposed“ ohne Datum.

Zahlen aus dem Auftragstext oder aus anderen Quellen setze ich nicht ein. Den Eintrag baue ich, sobald die Datei in pulsehawk/methods liegt. Er nennt dann:
- Aktivierungsblock und Fenster in UTC;
- Median der Abstände davor und danach, counted, mit n je Seite;
- Vergleichswert, computed;
- längste Lücke;
- Link zur CSV.

Das wird keine neue Berichtsseite.

## 6. Termine, die als kommend formuliert und schon vorbei sind

Durchsucht habe ich alle gebauten Seiten und llms.txt, Stand 19.12.2026. Gesucht wurde nach Datumsangaben vor dem 19.12. zusammen mit Zukunftswörtern (will, upcoming, planned, scheduled, next, not yet, activates). Danach habe ich jeden Treffer von Hand gelesen. Nichts davon ist geändert.

| Seite | Stelle | Warum vorbei |
|---|---|---|
| /track-record | TE-001: „Forecast 2 days before Not published yet“, „Forecast 24 hours before Not published yet“, „Result Not counted yet“; Zähler „2 published forecasts … 2 open“ | Der Schritt fiel am 5.12.2026, 00:32 UTC. **Behoben** durch #111 und den Bot-Lauf vom 19.12., 21:39 UTC, siehe Punkt 1. |
| /upgrades | BNB Chain Jenner mainnet, 8 December 2026, Status „scheduled“ unter „Which upgrades are coming?“ | Seit 8.12. vorbei. **Behoben** durch den Neubau mit #111: Live steht jetzt „awaiting confirmation“ (aus dem Erzeuger, nicht von Hand). |
| /upgrades | Bitcoin Cash chipnet, 15 November 2026, und nach dem Neubau BNB Jenner stehen weiter unter der Überschrift „Which upgrades are coming?“ | Beide sind als „awaiting confirmation“ markiert, die Überschrift sagt aber „coming“. |
| /upgrades | Zcash NU8 mainnet „proposed“, kein Datum | Laut Auftrag am 17.12.2026 aktiviert. Für den Kalender fehlt eine Quelle im Repo. |
| /zcash-nu7 | FAQ „When does Zcash NU7 activate?“ und „The block target spacing drops from 75 s to 25 s with NU7“ | NU7 aktivierte am 6.11.2026. Die Antwort steht schon in der Vergangenheit, Frage und Satz in der Gegenwart. |
| /contact | Platzhalter „Launch on 3 December 2026“ | Behoben mit Punkt 4. |

Fehltreffer der Suche, kein Handlungsbedarf:
- Sätze, die schon in der Vergangenheit stehen (/reports/zcash-nu7, /reports/zcash-nu7-30-days, /weekly/2026-11-29, /method, /cases/alexandria).
- „Planned“ bei den geplanten Report-Typen unter /standard/, die kein Datum tragen.

## Prüfungen (19.12.2026)

- `python3 scripts/b2b_pages.py`: 0 von 29 Seiten mit Funden. Darin enthalten sind die Textregeln: keine Gedankenstriche, Doppelpunkte oder Pfeile im Fließtext, keine Echtzeitwörter, keine Beträge.
- Selbsttests: `b2b_check` 0 von 32 falsch, `report_waechter` 0 von 55 falsch, `datiert` 0 von 15 falsch. pyflakes ohne Befund.
- Kein Treffer für Kaspa Pulse und gokugalax auf /contact und in llms.txt. Die Textprüfung prüft Kaspa Pulse auf jeder Seite.
- /contact bei 390 und 1440 px: keine waagrechte Scrollbreite, keine JS-Fehler. Das Formular sendet NETWORK, SCOPE, TIMING, BUDGET und EMAIL sowie Brevos versteckte Felder. Bilder liegen in `berichte/2026-12-21-seite-korrekturen/`.
- Nicht angefasst: Method, Independence, Corrections, Rohdaten, „Who pays us“, Workflow-Dateien.
- Nach dem Rebase auf main (10afd0d) neu gebaut: 0 von 29 Seiten mit Funden. Der PR ändert nur noch /contact, llms.txt, die beiden Skripte und den Bericht. Startseite und /upgrades sind schon über #111 auf main.

## Offene Fragen an Ben

1. **Commit-Links auf /track-record:** Sollen die beiden Commits trotz der Markenregel verlinkt werden? Dafür braucht es eine Ausnahme für genau diese Adresse, in der Regel und in `b2b_check.py`.
2. **NU8:** Wann liegt die Datendatei in pulsehawk/methods? Ohne sie gibt es keinen Eintrag auf der Startseite. Soll ich den Kalendereintrag NU8 auf „activated“ setzen, sobald es eine Quelle gibt (ZIP oder Release plus unsere Zählung)?
3. **/upgrades:** Soll ich vergangene Termine aus „Which upgrades are coming?“ in einen eigenen Abschnitt verschieben, etwa „Which upgrades await confirmation?“?
4. **/zcash-nu7:** FAQ-Frage und Satz zur Blockzeit in die Vergangenheit setzen? Nach dem Auftrag bisher nur gelistet.
5. **Brevo:** Ist `BUDGET` dort ein Pflichtattribut? Wenn nicht, kann das versteckte Feld wieder weg.

## Was Ben tun muss

- PR #112 prüfen und mergen (Wunsch: bis Mo 21.12., 12:00).
- Frage 2 entscheiden, davon hängt der NU8-Eintrag ab. In pulsehawk/methods liegt am 19.12., 21:45 UTC weiter keine NU8-Datei.
- Frage 1 entscheiden (Links ja oder nein).
