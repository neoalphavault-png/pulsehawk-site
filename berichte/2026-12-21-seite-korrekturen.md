FÜR DAS FENSTER

- **Roter Lauf:** track record events ist seit 3.12.2026 rot, bis 19.12. 40 Läufe in Folge. Ursache: Seit der 2d-Stufe hat der TE-001-Abschnitt auf /track-record mehr als 250 Wörter, `b2b_check` bricht vor dem Commit ab. TE_QUELLE ist in Ordnung. Der Fix ist PR #111 und wartet auf Bens Entscheidung, ob TE-001 weiterläuft.
- **/contact:** X-Link zeigt auf x.com/pulsehawkio. Das Budget-Feld und die Budget-Frage sind weg, das Formular schickt `BUDGET=not asked`. Der Platzhalter lautet „Two weeks around a hard fork“.
- **NU8 auf der Startseite: nicht gebaut.** In pulsehawk/methods gibt es keine NU8-Datendatei (letzter Commit auf main 7.12.2026). Zahlen aus dem Auftragstext übernehme ich nicht.
- **Vergangene Termine:** fünf Stellen, unten aufgelistet, nichts geändert. Am wichtigsten ist /track-record mit TE-001 ohne 2d, 24h und Ergebnis.
- **Kopf:** der letzte Commit des Branch `site/seite-korrekturen`, PR siehe unten. Ben merged.

# Seite zur Zcash-Abstimmung: sechs Korrekturen (Auftrag 19.12.2026)

## 1. Ursache des roten Laufs track record events

Der ausführliche Bericht steht in `berichte/2026-12-17-te-abschnitt.md` im Branch von PR #111. Weil #111 nicht gemergt ist, war er auf main nicht zu sehen. Kurzfassung:

- **Rot seit:** 3.12.2026, 05:19 UTC (Run 47041761642), nicht erst seit 12.12. Seitdem ist jeder Lauf rot, bis 19.12., 18:37 UTC (Run 50524632862) 40 Läufe in Folge. Der letzte grüne Lauf war am 2.12., 04:44 UTC.
- **Job-Log:** `te_sync.py` liest TE_QUELLE ohne Fehler und meldet „neu: prognose 2d, prognose 24h, ergebnis“. `b2b_check` meldet dann „track-record.html, abschnitt 11 hat 318 woerter“ (Regel unter 250). Der Lauf endet mit Exit 1 und committet nichts.
- **Ursache:** TE-001 steht mit Definition, vier Prognosestufen und Ergebnis unter einer einzigen h2. Ab der 2d-Stufe ist das zu lang.
- **Repo-Einstellungen:** Nichts zu setzen, TE_QUELLE ist richtig.
- **Fix in PR #111:** nur `te_eintrag` in `scripts/b2b_pages.py`, ohne Workflow-Änderung.
  - Prognosestufen und Ergebnis bekommen einen eigenen Abschnitt, Bänder am Tag der Prognose stehen nur mit Uhrzeit.
  - Mit dem nachgestellten nächsten Bot-Lauf haben die Abschnitte 57 und 189 Wörter, alle Prüfungen grün.
- **Warum nicht gemergt:** Nach dem Merge trägt der nächste stündliche Lauf 2d, 24h und das Ergebnis von TE-001 aus der Quelle ein. Das soll erst geschehen, wenn Ben entschieden hat, ob der Test weiterläuft. Nichts ist von Hand eingetragen.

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
| /track-record | TE-001: „Forecast 2 days before Not published yet“, „Forecast 24 hours before Not published yet“, „Result Not counted yet“; Zähler „2 published forecasts … 2 open“ | Der Schritt fiel am 5.12.2026, 00:32 UTC. Beide Stufen und das Ergebnis liegen in der Quelle. Ursache ist der rote Lauf, siehe Punkt 1. |
| /upgrades (live) | BNB Chain Jenner mainnet, 8 December 2026, Status „scheduled“ unter „Which upgrades are coming?“ | Live seit 8.12. vorbei. Die Seite wurde seit 7.12. nicht neu gebaut. Der Neubau in diesem PR zeigt „awaiting confirmation“ (aus dem Erzeuger, nicht von Hand). |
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
- Nicht angefasst: Method, Independence, Corrections, Rohdaten, „Who pays us“, Workflow-Dateien. Neu gebaut haben sich nur /contact, llms.txt, die Startseite (Baudatum) und /upgrades (BNB Jenner).

## Offene Fragen an Ben

1. **TE-001:** Läuft der Test weiter, und soll PR #111 gemergt werden? Danach trägt der Bot 2d, 24h und das Ergebnis ein.
2. **NU8:** Wann liegt die Datendatei in pulsehawk/methods? Ohne sie gibt es keinen Eintrag auf der Startseite. Soll ich den Kalendereintrag NU8 auf „activated“ setzen, sobald es eine Quelle gibt (ZIP oder Release plus unsere Zählung)?
3. **/upgrades:** Soll ich vergangene Termine aus „Which upgrades are coming?“ in einen eigenen Abschnitt verschieben, etwa „Which upgrades await confirmation?“?
4. **/zcash-nu7:** FAQ-Frage und Satz zur Blockzeit in die Vergangenheit setzen? Nach dem Auftrag bisher nur gelistet.
5. **Brevo:** Ist `BUDGET` dort ein Pflichtattribut? Wenn nicht, kann das versteckte Feld wieder weg.

## Was Ben tun muss

- Diesen PR prüfen und mergen (Wunsch: bis Mo 21.12., 12:00).
- Die Fragen 1 und 2 entscheiden. Davon hängen /track-record und der NU8-Eintrag ab.
