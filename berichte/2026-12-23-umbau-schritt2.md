FÜR DAS FENSTER

- **PR 1 (Folge zu #110 und #112):** PR #113, Branch `site/folge-110-112`. Du mergst.
  - An einer Blockhöhe heißt es jetzt „an estimate for <Datum>“, Wächter und Textprüfung sind angepasst.
  - /upgrades hat einen Abschnitt „Which upgrades await confirmation?“.
  - Die NU7-FAQ steht in der Vergangenheit.
- **PR 2 (Umbau Schritt 2):** folgt, nachdem PR 1 gemergt ist. Nummer und Liste der entfernten und umgeleiteten Seiten trage ich hier nach.
- **Wichtig, schon live:** #110 ist mit `bestaetigt: null` gemergt worden.
  - Auf pulsehawk.io stehen also meine unbestätigten Next-count-Vorschläge.
  - /weekly/2026-12-06 sagt „Weekly report 4, planned for 13 December 2026.“ Das Datum ist vorbei, und einen Bericht 4 gibt es nicht.
  - Auf main bricht `b2b_pages.py` ohne `PH_VORSCHLAG=1` ab.
- **Bestätigt (Ben, 22.12.2026):** Alle acht Werte sind bestätigt, /weekly/2026-12-06 steht auf „none“. Mit dem Merge von #113 zeigt /weekly/2026-12-06 „No further count scheduled.“, und main baut wieder ohne `PH_VORSCHLAG`.
- **Kopf:** Branch `site/folge-110-112`, letzter Commit.

# Umbau Schritt 2, Bitcoin Cash und Zcash (Auftrag 21.12.2026)

## PR 1, Teil A, Fix zu #110: „estimate“ an einer Blockhöhe

Neue Regel (Ben, 21.12.2026): „forecast“ gibt es nur für Prognosen im Track Record, sonst „estimate“.

**Geändert**
1. **Next count an einer Blockhöhe** (`naechste_html` in `scripts/report_waechter.py`, `b2b_pages.py` baut damit): „<was> at block <hoehe>, an estimate for <datum>.“ statt „forecast for“.
2. **Beschreibung des Felds** in `scripts/b2b_pages.py`: „is given with that height as an estimate“. Daraus baut sich `standard/upgrade-report/index.html`, nicht von Hand geändert. „Our forecast for block 3,543,405“ und M7 bleiben, das ist Track Record.
3. **`funde_vier_felder()`:** Rot ist eine Blockhöhe ohne „estimate“ und ebenso eine Blockhöhe mit „forecast“. Selbsttests:
   - gut mit „an estimate for 15 January 2027“;
   - rot mit „around 15 January“;
   - rot mit „forecast for 15 January“.
4. **`data/next-count.json`:** Im Feld „note“ steht „das Datum steht als estimate“. `bestaetigt` bleibt überall null.
5. **`scripts/b2b_check.py`** musste mit. Seit 9.11. war jedes „estimate“ im sichtbaren Text rot, damit wäre der Bau an Punkt 1 abgebrochen.
   - „estimate“ ist jetzt nur noch auf /track-record rot, dort stehen nur Prognosen.
   - Eine Upgrade-Zeit an einer Blockhöhe darf „forecast“ oder „estimate“ tragen. Eine Upgrade-Zeit ohne Blockhöhe bleibt rot.
   - Selbsttest angepasst, ein Fall kam dazu (jetzt 33).

**Was die Prüfung nicht leisten kann:** Ob ein „forecast“ außerhalb von /track-record wirklich eine Track-Record-Prognose ist, kann sie nicht erkennen. Auf /zcash-nu7 und den NU7-Berichten bleibt „forecast“ für M7 stehen.

## PR 1, Teil A5: die acht Next-count-Werte, bestätigt am 22.12.2026

Stand main 65892f6. So stehen sie seit dem Merge von #110 auch auf pulsehawk.io.

| Seite | Wert in `data/next-count.json` | So steht es auf der Seite | Quelle | Mein Rat |
|---|---|---|---|---|
| /reports/zcash-nu7 | published, Ziel /reports/zcash-nu7-30-days | Zcash NU7 after 30 days, follow-up report, PH-UR-2026-002, published 7 December 2026. | `data/reports.json`, PH-UR-2026-002, published 2026-12-07 | bestätigen |
| /reports/zcash-nu7-30-days | none | No further count scheduled. | `data/reports.json` hat keinen weiteren NU7-Bericht, pulsehawk/methods keinen Plan | bestätigen |
| /zcash-nu7 | none | No further count scheduled. | Mainnet-Stand dieser Seite vom 7.11.2026. Alle Stufen bis 30 Tage liegen als Bericht vor. | bestätigen |
| /weekly/2026-11-22 | published, Ziel /weekly/2026-11-29 | Weekly report 2, Zcash and Bitcoin Cash, published 29 November 2026. | `data/weekly/2026-11-29.json`, number 2 | bestätigen |
| /weekly/2026-11-29 | published, Ziel /weekly/2026-12-06 | Weekly report 3, Zcash and Bitcoin Cash, published 6 December 2026. | `data/weekly/2026-12-06.json`, number 3 | bestätigen |
| /weekly/2026-12-06 | date 2026-12-13 | Weekly report 4, planned for 13 December 2026. | nur der Sonntagsrhythmus 22.11., 29.11., 6.12. In `data/weekly/` gibt es keinen Bericht 4. | **ändern auf none** („No further count scheduled.“), außer die Reihe läuft mit neuem Datum weiter |
| /cases/kaspa | none | No further count scheduled. | keine Kaspa-Zählung geplant | entfällt mit PR 2, die Seite wird umgeleitet |
| /cases/alexandria | none | No further count scheduled. | keine erneute Prüfung geplant | entfällt mit PR 2, die Seite wird umgeleitet |

**Deine Antwort vom 22.12.2026:** bestätigt wie in der Tabelle, mit einer Änderung. /weekly/2026-12-06 steht jetzt auf „none“ („No further count scheduled.“), die Wochenreihe läuft nicht weiter.
- In `data/next-count.json` steht bei allen acht Einträgen `"bestaetigt": "2026-12-22"`.
- /cases/kaspa und /cases/alexandria sind mitbestätigt und entfallen mit PR 2.
- Der Neubau ändert nur /weekly/2026-12-06 (Next count) und die Zeile „pages built“ auf der Startseite.

## PR 1, Teil B: Antworten zu #112

1. **Commit-Links auf /track-record:** keine, die Markenregel gilt ohne Ausnahme. Nichts geändert.
2. **NU8 im Kalender:** bleibt „proposed“, bis die Datendatei der 30-Tage-Zählung in pulsehawk/methods liegt (geplant Sa 16.1.2027).
3. **/upgrades:** Vergangene Termine ohne Bestätigung stehen jetzt im eigenen Abschnitt „Which upgrades await confirmation?“, zwischen „coming“ und „activated“.
   - Im Moment sind es zwei: Bitcoin Cash testnet (15.11.) und BNB Jenner mainnet (8.12.).
   - Der Abschnitt entsteht aus dem Datum. Ein Termin rückt beim nächsten Bau dorthin, sobald er vorbei ist. Ohne solche Termine fällt der Abschnitt weg.
   - Die Notiz unter der ersten Tabelle sagt jetzt „entries on this page“ statt „in both tables“.
4. **/zcash-nu7:** Die FAQ-Frage heißt jetzt „When did Zcash NU7 activate?“, und der Satz lautet „The block target spacing dropped from 75 s to 25 s with NU7“.
   - Die Textänderung hebt `dateModified` auf den 21.12.2026. Der Block der vier Felder zeigt deshalb „Updated 21 December 2026“.
5. **BUDGET in Brevo:** Das versteckte Feld bleibt.

## Prüfungen PR 1 (21.12.2026)

- `PH_VORSCHLAG=1 python3 scripts/b2b_pages.py`: 0 von 29 Seiten mit Funden. Ohne die Variable bricht der Bau ab, wie auf main, siehe oben.
- `PH_VORSCHLAG=1 python3 scripts/report_waechter.py --pruefen`: PH-UR-2026-001 und alle acht Berichtsseiten ok.
- Selbsttests: `report_waechter` 0 von 88 falsch, `b2b_check` 0 von 33 falsch, `datiert` 0 von 18 falsch, `te_sync` 6 von 6 richtig. pyflakes ohne Befund.
- /upgrades, /zcash-nu7 und /standard/upgrade-report bei 390 und 1440 px: keine waagrechte Scrollbreite, keine JS-Fehler.
- Keine Workflow-Datei geändert, Secret-Scan vor dem Push sauber.

## Prüfungen nach der Bestätigung (22.12.2026)

- `python3 scripts/b2b_pages.py` ohne `PH_VORSCHLAG`: 0 von 29 Seiten mit Funden.
- `python3 scripts/report_waechter.py --pruefen` ohne `PH_VORSCHLAG`: alle Berichtsseiten ok.
- Selbsttests: `report_waechter` 0 von 88 falsch, `b2b_check` 0 von 33 falsch, `datiert` 0 von 18 falsch, `te_sync` 6 von 6 richtig.
- Keine Workflow-Datei geändert, Secret-Scan vor dem Push sauber.

## Offene Fragen an Ben

Keine zu PR 1.

## Was Ben tun muss

- PR #113 prüfen und mergen, Wunsch bis Di 22.12., 16:00.
