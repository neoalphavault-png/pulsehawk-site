# Vier Felder auf jedem Bericht (Auftrag 11.12.2026)

Stand: 11.12.2026, Branch `site/vier-felder`, PR #110.
Kopf: der letzte Commit des Branch.

Rebase 19.12.2026, nach dem Merge von #111 (Bens Auftrag):
- Der Branch liegt jetzt auf main 10afd0d.
- Einziger Konflikt war das erzeugte `index.html`. Ich habe den Stand von main übernommen und dann mit `PH_VORSCHLAG=1` neu gebaut.
- Ergebnis: 0 von 29 Seiten mit Funden, kein Unterschied zum committeten Stand. /track-record behält den TE-001-Hinweis und das Ergebnis.
- Ohne `PH_VORSCHLAG` bricht der Bau weiter ab, wie vorgesehen, bis Ben die Next-count-Werte bestätigt.
- Selbsttests: `b2b_check` 0 von 32 falsch, `report_waechter` 0 von 87 falsch, `datiert` 0 von 18 falsch, `te_sync` 6 von 6 richtig.

Kurz:
- Alle acht Berichtsseiten tragen direkt unter dem Lead denselben Block mit Published, Cite as, Licence und Next count.
- Wächter, `b2b_check` und Selbsttest schlagen fehl, sobald eines der vier Felder fehlt.
- Der PR ist noch nicht gemergt. Die Werte für „Next count“ sind meine Vorschläge und brauchen erst Bens Bestätigung (Punkt 5). Erst danach merge ich und nehme die Seiten auf pulsehawk.io ab.

## 1. Bestandsaufnahme vor dem Bau

Seiten, die /reports/ auflistet, Stand main `7403b40`. Das JSON-LD ist zum Vergleich angegeben.

| Seite | Published sichtbar | Cite as sichtbar | Licence sichtbar | Next count sichtbar |
|---|---|---|---|---|
| /reports/zcash-nu7 (PH-UR-2026-001) | nein (nur JSON-LD 3.11., geändert 9.11.) | teilweise: „How to cite“ mit Klartext und BibTeX, mit ID und „version of 9 November 2026“, nicht nach dem Muster von /zcash-nu7 | nein (nur im JSON-LD des Datasets) | nein (Link auf den Follow-up PH-UR-2026-002 steht im Text) |
| /reports/zcash-nu7-30-days (PH-UR-2026-002) | nein | nein | nein, auch nicht im JSON-LD | nein |
| /zcash-nu7 | nein (nur JSON-LD 18.10., geändert 9.11.) | ja, zweimal: Kasten „How to cite“ (counted 18 October 2026) und die Zeile „Cite as …“ im Download-Abschnitt | ja, im Download-Abschnitt und in der CSV-Zeile, im JSON-LD des Datasets | nein |
| /weekly/2026-11-22 | nur indirekt im Lead („in the week to 22 November 2026“) | nein | nein | nein |
| /weekly/2026-11-29 | nur indirekt im Lead | nein | nein | nein |
| /weekly/2026-12-06 | nur indirekt im Lead | nein | nein | nein |
| /cases/kaspa | nein | nein | nein | nein |
| /cases/alexandria | nein (das Feld „Published with the client's consent“ nennt das Datum der Zustimmung, 1.11.) | nein | nein | nein |

## 2. Der Block

Er steht auf jeder der acht Seiten an derselben Stelle, direkt unter dem Lead, als Liste mit genau vier Beschriftungen:

- **Published:** Datum aus dem JSON-LD (`datePublished`). Weicht `dateModified` ab, steht darunter „Updated“ mit diesem Datum.
- **Cite as:** eine Zeile mit Knopf „copy“, zum Beispiel `PulseHawk (2026), Zcash NU7 after 30 days, follow-up report, PH-UR-2026-002, cut-off 6 December 2026, pulsehawk.io/reports/zcash-nu7-30-days`.
- **Licence:** „Data from PulseHawk, licensed CC BY 4.0.“ mit Link auf den Lizenztext. Dieselbe Angabe (`license`) steht im JSON-LD von Artikel und Dataset.
- **Next count:** aus `data/next-count.json`, siehe Punkt 5.

Die Cite-as-Zeilen, wie sie gebaut werden:

| Seite | Published | Cite as |
|---|---|---|
| /reports/zcash-nu7 | 3 November 2026, Updated 9 November 2026 | PulseHawk (2026), Zcash NU7 upgrade report, PH-UR-2026-001, cut-off 9 November 2026, pulsehawk.io/reports/zcash-nu7 |
| /reports/zcash-nu7-30-days | 7 December 2026 | PulseHawk (2026), Zcash NU7 after 30 days, follow-up report, PH-UR-2026-002, cut-off 6 December 2026, pulsehawk.io/reports/zcash-nu7-30-days |
| /zcash-nu7 | 18 October 2026, Updated 9 November 2026 | PulseHawk (2026), Zcash NU7 block times, expected and counted, cut-off 7 November 2026, pulsehawk.io/zcash-nu7 |
| /weekly/2026-11-22 | 22 November 2026 | PulseHawk (2026), Weekly report 1, Zcash and Bitcoin Cash, cut-off 21 November 2026, pulsehawk.io/weekly/2026-11-22 |
| /weekly/2026-11-29 | 29 November 2026 | PulseHawk (2026), Weekly report 2, Zcash and Bitcoin Cash, cut-off 27 November 2026, pulsehawk.io/weekly/2026-11-29 |
| /weekly/2026-12-06 | 6 December 2026 | PulseHawk (2026), Weekly report 3, Zcash and Bitcoin Cash, cut-off 5 December 2026, pulsehawk.io/weekly/2026-12-06 |
| /cases/kaspa | 16 October 2026, Updated 4 November 2026 | PulseHawk (2026), Kaspa network measurements, cut-off 11 October 2026, pulsehawk.io/cases/kaspa |
| /cases/alexandria | 4 November 2026 | PulseHawk (2026), The Alexandria Protocol, independent technical and usability review, cut-off 4 November 2026, pulsehawk.io/cases/alexandria |

Woher der Stichtag kommt:
- **Upgrade Reports:** Ende des Fensters.
- **Wochenberichte:** spätestes `to_utc` der Datei.
- **/zcash-nu7:** jüngster Mainnet-Stand.
- **Kaspa:** Ende des 30-Tage-Fensters der Gebühren.
- **Alexandria:** Stand der Verankerung von AP-0031.

Die beiden Fallseiten siehe Fragen 4 und 5.

## 3. Erzeuger und Prüfungen

**Erzeuger:**
- `scripts/b2b_pages.py`:
  - `render()` setzt den Block aus `seite["vier"]`. Die Daten für Published nimmt er aus dem ARTICLE-Schema derselben Seite, also stimmen sie per Bau mit dem JSON-LD überein.
  - Den Artikeln der Berichtsseiten fügt er `license` hinzu.
  - 30-Tage-Bericht, Wochenberichte, /zcash-nu7 und die Fallseiten geben `vier` mit.
- `scripts/upgrade_report.py`: `seite()` gibt `vier` mit (Titel, ID, Fensterende). Der Testkopf hat einen Next count an einer Blockhöhe.
- Von Hand ist keine HTML-Datei geändert.

**`scripts/report_waechter.py`:** neue Prüfung h) `funde_vier_felder()`. Rot ist, wenn:
- der Block fehlt oder nicht direkt unter dem Lead steht;
- ein Feld fehlt oder in falscher Reihenfolge steht;
- Published oder Updated vom JSON-LD abweicht;
- Cite as nicht dem Muster folgt (Jahr = Jahr der Veröffentlichung, ID des Datasets, Stichtag, Adresse = canonical) oder ohne Knopf „copy“ ist;
- Licence nicht wörtlich mit Link dasteht oder einem Artikel oder Dataset im JSON-LD `license` fehlt;
- Next count leer ist, kein Datum hat und nicht „No further count scheduled.“ sagt, oder eine Blockhöhe ohne „forecast“ nennt.

Weitere Teile:
- `pruefe_report()` ruft die Prüfung für jeden Upgrade Report auf.
- `--pruefen` prüft dazu jede gebaute Berichtsseite. Jede Seite, die /reports/ auflistet, muss eine Berichtsseite sein, sonst ist sie rot.
- **`scripts/b2b_check.py`:** ruft dieselbe Prüfung für jede Berichtsseite auf (reports/, weekly/, cases/, /zcash-nu7). Damit bricht auch `b2b_pages.py` ab.
- **Next count aus `data/next-count.json`:**
  - Fehlt der Eintrag einer Berichtsseite, bricht der Bau ab.
  - Ohne Bens Bestätigung (`bestaetigt` mit Datum) bricht der Bau ebenfalls ab. Die Vorschau in diesem PR ist mit `PH_VORSCHLAG=1` gebaut.
- **`scripts/datiert.py --pruefen`:** meldet ein Next-count-Datum, das vorbei ist, als GELB nach #ops-log. Das ist nur Code, die Workflow-Datei ist unverändert.

**Neue Fälle im Selbsttest:** 32 im Wächter, zusammen 87, und 3 in `datiert`, zusammen 18. Darunter ist jedes der vier Felder fehlend, jedes muss auslösen.

**Nebenbefund, mitbehoben:**
- Auf /reports/zcash-nu7-30-days scrollte die Seite waagrecht, auch live: 1.378 px Breite bei 390 px Fenster.
- Ursache: Der Befehlsblock „Reproduce this“ hatte das CSS der Report-Seiten nicht.
- Eine Zeile im Erzeuger behebt das, jetzt sind es 390 px.

## 4. Standard (standard/upgrade-report), eigener Punkt

Vorschlag: keine neue Version.
- Der Framework-Text sagt „Every change to how a value is computed raises it.“ Die vier Felder ändern, wie ein Bericht veröffentlicht wird, nicht wie ein Wert gerechnet wird.
- v1.1 würde alle Berichte auf „method v1.1“ heben, obwohl die Rechnung gleich bleibt. PH-UR-2026-001 und -002 würden dann rot, weil sie v1.0 nennen.

Umgesetzt:
- /standard/upgrade-report/ hat einen neuen Abschnitt „Which four fields does every report page show?“. Er steht außerhalb des versionierten Spezifikationstexts.
- Der Abschnitt sagt ausdrücklich, dass die Spezifikation bei 1.0 bleibt, und nennt das Datum, an dem er dazukam.
- Die Archivfassung /standard/upgrade-report/v1-0 ist unverändert. `dateModified` der aktuellen Seite steigt auf dieses Datum.

Falls Ben lieber v1.1 möchte, baue ich das als eigenen PR.

## 5. Next count, meine Vorschläge (Bitte um Bestätigung je Seite)

Nichts davon ist online, bevor Ben bestätigt.

| Seite | Vorschlag | So steht es auf der Seite | Begründung |
|---|---|---|---|
| /reports/zcash-nu7 | published, Ziel /reports/zcash-nu7-30-days | Zcash NU7 after 30 days, follow-up report, PH-UR-2026-002, published 7 December 2026. | Der Follow-up nach 30 Tagen war die nächste Zählung dieser Reihe. |
| /reports/zcash-nu7-30-days | none | No further count scheduled. | Mir ist kein weiterer Follow-up zu NU7 bekannt. |
| /zcash-nu7 | none | No further count scheduled. | Die Seite wird seit dem Mainnet-Stand vom 7.11. nicht nachgezogen. Zcash Mainnet zählen die Wochenberichte weiter. |
| /weekly/2026-11-22 | published, Ziel /weekly/2026-11-29 | Weekly report 2, Zcash and Bitcoin Cash, published 29 November 2026. | Ist erschienen. |
| /weekly/2026-11-29 | published, Ziel /weekly/2026-12-06 | Weekly report 3, Zcash and Bitcoin Cash, published 6 December 2026. | Ist erschienen. |
| /weekly/2026-12-06 | date 2026-12-13 | Weekly report 4, planned for 13 December 2026. | Die Wochenberichte erschienen sonntags (22.11., 29.11., 6.12.). Ich weiß nicht, ob die Reihe weiterläuft. |
| /cases/kaspa | none | No further count scheduled. | Keine Kaspa-Zählung geplant. |
| /cases/alexandria | none | No further count scheduled. | Keine erneute Prüfung der Verankerung von AP-0031 geplant. |

## Prüfungen (11.12.2026)

- `PH_VORSCHLAG=1 python3 scripts/b2b_pages.py`: 0 von 29 Seiten mit Funden. Ohne `PH_VORSCHLAG` bricht der Bau wie gewollt ab, weil kein Eintrag bestätigt ist.
- `report_waechter.py --pruefen`: PH-UR-2026-001 ok, alle acht Berichtsseiten ok.
- Selbsttests:
  - `report_waechter`: 0 von 87 falsch.
  - `b2b_check`: 0 von 32 falsch.
  - `datiert`: 0 von 18 falsch.
  - `te_sync`: 5 von 5 richtig.
  - `ops_melden` und `secret_scan`: 0 Fehler.
- pyflakes ohne Befund. Secret-Scan `--staged` vor dem Push sauber.
- Vorschau im Browser, alle acht Seiten bei 390 und 1440 px:
  - keine waagrechte Scrollbreite und keine JS-Fehler;
  - der Knopf „copy“ legt genau die Cite-as-Zeile in die Zwischenablage.

## Bilder

Vorschau aus dem Branch, nicht live:
- `berichte/2026-12-18-vier-felder/vier-30-tage-1440.png` und `vier-30-tage-390.png`: /reports/zcash-nu7-30-days.
- `berichte/2026-12-18-vier-felder/vier-woche-3-390.png` und `vier-woche-3-1440.png`: /weekly/2026-12-06.

## Offene Fragen an Ben

1. **Next count:** Die acht Werte aus Punkt 5 bestätigen oder korrigieren. Insbesondere: Läuft die Wochenreihe weiter, mit Bericht 4 am 13.12.? Ist ein weiterer NU7-Follow-up geplant, etwa nach 90 Tagen?
2. **Veröffentlichungsdatum PH-UR-2026-001:** Das JSON-LD sagt veröffentlicht 3.11. (das Gerüst vor der Aktivierung) und geändert 9.11. Der Block zeigt das so: „3 November 2026, Updated 9 November 2026“. /reports/ und `data/reports.json` nennen dagegen „published 9 November 2026“. Was soll gelten?
3. **Zitierformen:** Auf /reports/zcash-nu7 steht jetzt Cite as neben „How to cite“ (Klartext und BibTeX in anderer Form). Auf /zcash-nu7 stehen Cite as, der Kasten „counted 18 October 2026“ und die Testnet-Zeile „cut-off 18 October 2026“. Soll ich „How to cite“ an Cite as angleichen? Mein Vorschlag: Klartext gleich Cite as, BibTeX bleibt.
4. **/cases/kaspa:** Die Seite hat keine eigene Zählung. Blockrate aus KIP-14, Gebühren von Kaspalytics, Ausgabe gerechnet. „Data from PulseHawk, licensed CC BY 4.0“ lizenziert dort nichts von uns, und fremde Daten dürfen wir nicht lizenzieren. Vorschlag: Kaspa aus der Liste auf /reports/ nehmen (dann entfällt der Block), oder den Block behalten und als Stichtag den 11.10. nehmen.
5. **/cases/alexandria:** Ist CC BY 4.0 für einen Prüfbericht über ein Kundenprojekt von der Zustimmung vom 1.11. gedeckt? Als Stichtag habe ich den 4.11. (Stand der Verankerung) genommen. Die Befunde sind vom 12.10.
6. **/zcash-nu7:** Cite as nennt den Seitentitel mit Stichtag 7.11. (Mainnet-Stand). Die bestehende Zeile im Download-Abschnitt zitiert den Testnet-Datensatz mit Stichtag 18.10. und bleibt. Passt das so?
7. **Neue Wochenberichte:** Jede neue Berichtsseite braucht einen bestätigten Eintrag in `data/next-count.json`, sonst bricht der Bau ab, auch der Bot-Bau von „track record events“. Soll das so streng bleiben? Die Alternative: Ist die nächste Seite einer Reihe erschienen, stellt der Erzeuger die vorige automatisch auf „published“ um.
8. **JSON-LD:** Der 30-Tage-Bericht und die Wochenberichte haben kein Dataset-Objekt, die Lizenz steht dort im Artikel. Soll ich ihnen ein Dataset geben, beim 30-Tage-Bericht mit der CSV als `distribution`?

## Was Ben tun muss

- Die Werte aus Punkt 5 bestätigen oder korrigieren und die Fragen 2 bis 8 beantworten. Antworten reichen im Chat.
- Danach gehe ich so vor:
  - `bestaetigt` setzen und ohne `PH_VORSCHLAG` neu bauen;
  - `VIER_FELDER_STAND` auf den Tag des Merges setzen;
  - selbst mergen nach der Regel vom 26.10. (keine Workflow-, deploy- oder c2-Datei geändert);
  - auf pulsehawk.io abnehmen und die Zeile mit Merge-Commit hier nachtragen.
