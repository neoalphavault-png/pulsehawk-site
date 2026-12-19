# Track record events rot seit 3.12.2026 (Auftrag 17.12.2026)

## Für das Fenster

- **Ursache:** Seit der 2d-Stufe hat der TE-001-Abschnitt auf /track-record mehr als 250 Wörter (zuletzt 318). Deshalb bricht `b2b_check` den Lauf vor dem Commit ab. TE_QUELLE ist in Ordnung.
- **Seit wann:** Seit 3.12.2026, 05:19 UTC. Danach war jeder der 30 Läufe rot, zuletzt Run 49990807385 am 17.12., 06:18 UTC (07:18 Berlin). Der letzte grüne Lauf war am 2.12., 04:44 UTC.
- **Vorschlag:** Fix-PR ohne Workflow-Änderung (dieser Branch). Die Prognosestufen und das Ergebnis bekommen einen eigenen Abschnitt, und Bänder am Tag der Prognose stehen nur mit Uhrzeit.
- **In den Repo-Einstellungen:** nichts zu setzen.
- **Entscheidung (Ben, 19.12.):** TE-001 läuft weiter, und das Ergebnis wird gezeigt. Den Fix-PR merge ich nach der Regel vom 26.10. selbst.
- **Hinweis auf der Seite (19.12.):** Die Stufen 2d und 24h kommen erst nach dem Ereignis in dieses Repo. Deshalb steht im ersten Abschnitt von TE-001 eine Zeile „Note“ mit Bens Text und den beiden Commits im Zähl-Repo.
  - Die Commits stehen dort als Kennung, aber ohne Link. Mehr dazu unten unter „Nachtrag 19.12.2026“.
- **Kopf:** inhaltlicher Commit aa2e343 im Branch `site/te-abschnitt`, PR #111.

## Was das Job-Log zeigt

Run 49990807385, Job `sync`, Ereignis schedule, auf `075c494`:
- `te_sync.py` liest TE_QUELLE (raw.githubusercontent, Branch `messung/kaspa-reward` in der Schwester-Repo) ohne Fehler.
- Es meldet „neu: prognose 2d, prognose 24h, ergebnis“.
- `b2b_pages.py` baut 29 Seiten. Die anschließende Prüfung meldet „FEHL track-record.html, abschnitt 11 hat 318 woerter“ und endet mit Exit 1.
- Commit und Push laufen danach nicht mehr.

Der erste rote Lauf (47041761642, 3.12., 05:19 UTC) zeigt dieselbe Ursache. Dort kam nur „neu: prognose 2d“ dazu, und der Abschnitt hatte 257 Wörter.

## Die Ursache

- Die Textregel verlangt Abschnitte unter 250 Wörtern, je h2 gezählt.
- TE-001 stand mit Definition, vier Prognosestufen, Ergebnis und dem Schlusssatz der Seite unter einer einzigen h2.
- Jede Stufe bringt etwa 38 Wörter mit. Mit der 14d- und der 7d-Stufe passte es, ab der 2d-Stufe nicht mehr.

## Der Fix (nur `scripts/b2b_pages.py`, `te_eintrag`)

- Der Eintrag hat zwei Abschnitte:
  - „TE-001, Kaspa block reward step“ mit Network, Trigger, Counted as und Methods;
  - „Which forecasts did we publish for TE-001?“ mit den Stufen und dem Ergebnis.
- Liegt ein Band ganz am Tag der Prognose, steht nur die Uhrzeit da, zum Beispiel „80% band 00:08 to 00:23 UTC“. Das Datum steht direkt davor beim Prognosewert. Über Mitternacht bleibt das volle Datum.
- Keine Workflow-Datei, keine Daten und keine von Hand geänderte HTML-Datei. Die Seiten sind mit dem Datenstand von main neu gebaut.

## Geprüft (17.12.2026)

- **Mit dem Datenstand von main:** `b2b_pages.py` meldet 0 von 29 Seiten mit Funden.
- **Nächster Bot-Lauf, nachgestellt:** In einer getrennten Arbeitskopie lief `te_sync.py` gegen die echte TE_QUELLE, danach dieselben Schritte wie im Workflow.
  - `b2b_pages.py`: 0 von 29 Seiten mit Funden.
  - `b2b_check.py track-record.html`: 0 Funde.
  - `secret_scan.py --baum`: sauber.
  - Die beiden Abschnitte haben 57 und 189 Wörter.
  - Diese Arbeitskopie ist nicht committet.
- **Selbsttests:** `te_sync` 5 von 5 richtig, `b2b_check` 0 von 32 falsch. pyflakes ohne Befund.
- **Darstellung** der nachgestellten Seite bei 390 und 1440 px: keine waagrechte Scrollbreite, keine JS-Fehler.

## Nachtrag 19.12.2026: Hinweis zu den nachgetragenen Stufen

**Was geändert ist**
- `data/track-record-events.json`, Eintrag TE-001, neues Feld `note` mit Bens Text, Wort für Wort.
  - Dazu kommt `note_commits` mit den vollen Kennungen und Zeiten der beiden Commits.
  - `forecasts` und `result` sind unberührt.
  - Im Feld `hinweis` steht jetzt, dass `note` und `note_commits` von Hand gesetzt sind.
- `te_eintrag`: Ist `note` gesetzt, steht im ersten Abschnitt (TE-001, Kaspa block reward step) vor Methods eine Zeile „Note“.
  - Darin stehen Bens Text und der Satz „Commit 65e2e0a2 of 2 December 2026, 14:23 UTC holds the 2 day forecast, commit eb11b1cd of 3 December 2026, 18:17 UTC holds the 24 hour forecast.“
  - Der Abschnitt mit den Prognosen bleibt unverändert.
- `lies_te` prüft Kennung (40 Hex-Zeichen), Stufe und Zeit der `note_commits`. Ohne `note` bricht der Bau ab.

**Die beiden Commits geprüft** (Branch `messung/kaspa-reward` im Zähl-Repo, nur gelesen)
- 65e2e0a2, 2.12.2026, 14:23:45 UTC, enthält die 2d-Prognose (erstellt 14:23:27 UTC).
- eb11b1cd, 3.12.2026, 18:17:03 UTC, enthält die 24h-Prognose (erstellt 18:16:47 UTC).
- Beide Stände von `zustand.json` stimmen Feld für Feld mit dem überein, was `te_sync.py` jetzt übernimmt.
- Ergebnis 5.12.2026, 00:32:31 UTC, DAA 610101003.
- Einschränkung: Die Zeiten sind Git-Zeitstempel der Commits. Den Zeitpunkt des Pushs auf GitHub kann ich ohne API-Zugriff auf das Zähl-Repo nicht nachsehen.

**Warum ohne Link (Abweichung vom Auftrag)**
- Ein Link auf einen Commit dort hat die Form `github.com/<konto>/<repo-name>/commit/...`. Der Repo-Name enthält „kaspa-pulse“.
- Seit 3.11.2026 darf pulsehawk.io Kaspa Pulse nirgends nennen, auch nicht in einem Link (Bens Regel). `b2b_check.py` prüft das im rohen HTML.
- Mit Link wäre der Bot-Lauf an derselben Stelle wieder rot geworden, bei `b2b_check.py track-record.html`.
- Deshalb stehen die beiden Kennungen mit Datum und Uhrzeit als Text. Wer das Zähl-Repo kennt, findet die Commits damit.
- Will Ben die Links trotzdem, braucht es zwei Dinge. Erstens eine Ausnahme von der Markenregel für genau diese Adresse. Zweitens eine passende Ausnahme in `b2b_check.py`. Danach ist es eine Änderung von wenigen Zeilen.

**Geprüft (19.12.2026)**
- **`te_sync.py`:** Es kopiert den Eintrag ganz und ändert nur `forecasts` und `result`. `note` und `note_commits` bleiben also erhalten. Ein neuer Fall im Selbsttest prüft das, 6 von 6 richtig.
- **Nächster Bot-Lauf, nachgestellt:** in einer getrennten Arbeitskopie, origin/main mit diesem Branch zusammengeführt, `te_sync.py` gegen den aktuellen `zustand.json` der Quelle.
  - `te_sync.py`: „neu: prognose 2d, prognose 24h, ergebnis“.
  - `b2b_pages.py`: 0 von 29 Seiten mit Funden.
  - `b2b_check.py track-record.html`: 0 Funde.
  - `secret_scan.py --baum`: sauber.
  - Die beiden Abschnitte haben 129 und 170 sichtbare Wörter, die Grenze liegt bei 250.
  - `note` ist nach dem Übernehmen noch da.
  - Zähler auf der Seite: 4 Prognosen, 2 im 80-%-Band, 0 nur im 95-%-Band, 2 außerhalb, 0 offen.
- **Neubau mit dem Stand des Branch:** 0 von 29 Seiten mit Funden, pyflakes ohne Befund.
- **Workflow-Dateien:** keine geändert.

## Offene Fragen an Ben

1. **Links auf die beiden Commits:** Sollen sie trotz der Markenregel auf die Seite (siehe Nachtrag)? Bis dahin stehen die Kennungen ohne Link.
2. **Benachrichtigung bei rotem Lauf:** Der Lauf war 14 Tage rot, ohne dass es auffiel. Soll ein roter Lauf künftig nach #ops-log melden? Das wäre eine Workflow-Änderung, also ein eigener PR an Ben. Sie hilft nur, wenn das Secret `DISCORD_WEBHOOK_LOG` gesetzt ist (offen seit dem Bericht vom 20.11.).
3. **Vier-Felder-PR #110:** Er wartet weiter auf die Bestätigung der Next-count-Werte. Die beiden PRs berühren verschiedene Stellen in `b2b_pages.py`.

## Was Ben tun muss

- Frage 1 beantworten (Links ja oder nein).
- In den Repo-Einstellungen ist für diesen Fehler nichts zu tun. TE_QUELLE ist richtig gesetzt.
