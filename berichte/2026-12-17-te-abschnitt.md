# Track record events rot seit 3.12.2026 (Auftrag 17.12.2026)

## Für das Fenster

- **Ursache:** Seit der 2d-Stufe hat der TE-001-Abschnitt auf /track-record mehr als 250 Wörter (zuletzt 318). Deshalb bricht `b2b_check` den Lauf vor dem Commit ab. TE_QUELLE ist in Ordnung.
- **Seit wann:** Seit 3.12.2026, 05:19 UTC. Danach war jeder der 30 Läufe rot, zuletzt Run 49990807385 am 17.12., 06:18 UTC (07:18 Berlin). Der letzte grüne Lauf war am 2.12., 04:44 UTC.
- **Vorschlag:** Fix-PR ohne Workflow-Änderung (dieser Branch). Die Prognosestufen und das Ergebnis bekommen einen eigenen Abschnitt, und Bänder am Tag der Prognose stehen nur mit Uhrzeit.
- **In den Repo-Einstellungen:** nichts zu setzen.
- **Nicht gemergt.** Nach dem Merge trägt der nächste stündliche Lauf 2d, 24h und das Ergebnis von TE-001 automatisch aus der Quelle ein. Das soll erst geschehen, wenn Ben entschieden hat, ob der Test weiterläuft.
- **Kopf:** der letzte Commit des Branch `site/te-abschnitt`, PR siehe unten.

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

## Offene Fragen an Ben

1. **Läuft TE-001 weiter?** Davon hängt ab, wann ich den Fix merge. Nach dem Merge trägt der Bot binnen einer Stunde die 2d-Stufe, die 24h-Stufe und das Ergebnis ein, alles aus der Quelle, nichts von Hand. Soll das Ergebnis vorher nicht erscheinen, bleibt der PR offen.
2. **Benachrichtigung bei rotem Lauf:** Der Lauf war 14 Tage rot, ohne dass es auffiel. Soll ein roter Lauf künftig nach #ops-log melden? Das wäre eine Workflow-Änderung, also ein eigener PR an Ben. Sie hilft nur, wenn das Secret `DISCORD_WEBHOOK_LOG` gesetzt ist (offen seit dem Bericht vom 20.11.).
3. **Vier-Felder-PR #110:** Er wartet weiter auf die Bestätigung der Next-count-Werte. Die beiden PRs berühren verschiedene Stellen in `b2b_pages.py`.

## Was Ben tun muss

- Entscheiden, ob TE-001 weiterläuft, und mir sagen, ob ich den Fix-PR mergen soll. Er erfüllt die Regel vom 26.10. für den Selbst-Merge: keine Workflow-, deploy- oder c2-Datei, Checks grün.
- In den Repo-Einstellungen ist für diesen Fehler nichts zu tun. TE_QUELLE ist richtig gesetzt.
