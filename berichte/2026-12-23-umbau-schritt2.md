FÜR DAS FENSTER

- **PR 2 (Umbau Schritt 2):** PR #114, Branch `site/umbau-schritt2`, auf main 1690d6e. Du mergst.
  - **Erster Commit:** Next count bestätigt, wie in deiner Antwort zu #113. Bei allen Einträgen steht `bestaetigt` auf 2026-12-22, /weekly/2026-12-06 steht auf „none“ („No further count scheduled.“).
  - **Zweiter Commit:** der Umbau.
    - Die Startseite führt mit „Upgrades on Bitcoin Cash and Zcash, measured independently“ und zeigt drei Karten.
    - Neue Seiten: /zcash-nu8 und /bitcoin-cash-2027. /zcash-nu7 hat dieselben fünf Stufen bekommen.
    - Kaspa ist von der Seite. /cases/kaspa und /cases/alexandria leiten auf /reports/ um.
    - TE-001 ist durch die eine Zeile ersetzt. Der Kalender zeigt nur noch Bitcoin Cash und Zcash.
- **Deine Antworten vom 23.12.2026 sind eingebaut** (vierter Commit):
  - Next count von /zcash-nu8 bestätigt, `bestaetigt` steht auf 2026-12-23. Der Bau läuft jetzt ohne `PH_VORSCHLAG`.
  - „across all chains“ heißt jetzt „Bitcoin Cash and Zcash“, in der Organisationsbeschreibung (Schema, auf jeder Seite, auch auf den Leistungsseiten) und im Kopf von llms.txt.
  - Die übrigen Antworten ändern nichts am Code, siehe „Offene Fragen an Ben“.
- **Merge:** nach deiner Prüfung am Do 24.12.2026. Die Daten auf den Seiten stehen auf dem 24.12.
- **PR 1 (#113)** hast du am 22.12.2026 um 08:18 UTC gemergt (Merge-Commit e553c49), vor meinem Bestätigungs-Commit.
  - Deshalb zeigt pulsehawk.io auf /weekly/2026-12-06 weiter „Weekly report 4, planned for 13 December 2026.“
  - Mit dem Merge von PR 2 ist das behoben.
- **Verspätung:** Frist für PR 2 war Mi 23.12., 16:00. Seit dem 21.12. abends hat GitHub jeden Push mit 403 abgelehnt, bis du die App am 23.12. freigegeben hast.
  - Beim ersten Push danach habe ich den gemergten Branch `site/folge-110-112` versehentlich neu angelegt.
  - Löschen über git hat der Proxy abgelehnt. Bitte auf GitHub löschen, er enthält nur den Bestätigungs-Commit, der jetzt in PR 2 steckt.
- **Workflows:** Keine Datei unter `.github/workflows/` oder `deploy/` geändert.
- **Kopf:** Branch `site/umbau-schritt2`, letzter Commit.

# Umbau Schritt 2, Bitcoin Cash und Zcash (Auftrag 21.12.2026)

PR 1 ist #113 (gemergt), PR 2 ist #114. Beide gehen an Ben. Keiner fällt unter den Selbst-Merge, du hast „zwei PRs an Ben“ geschrieben.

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
- In `data/next-count.json` steht bei allen acht Einträgen `"bestaetigt": "2026-12-22"`. Das ist der erste Commit von PR 2, weil #113 schon gemergt war.
- /cases/kaspa und /cases/alexandria sind mitbestätigt und entfallen mit PR 2.
- Der Neubau ändert nur /weekly/2026-12-06 (Next count) und die Zeile „pages built“ auf der Startseite.

**Prüfungen nach der Bestätigung (22.12.2026, auf dem Stand von #113)**
- `python3 scripts/b2b_pages.py` ohne `PH_VORSCHLAG`: 0 von 29 Seiten mit Funden.
- `python3 scripts/report_waechter.py --pruefen` ohne `PH_VORSCHLAG`: alle Berichtsseiten ok.
- Selbsttests: `report_waechter` 0 von 88 falsch, `b2b_check` 0 von 33 falsch, `datiert` 0 von 18 falsch, `te_sync` 6 von 6 richtig.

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

## PR 2, Umbau Schritt 2 (#114)

Der Branch `site/umbau-schritt2` liegt auf main 1690d6e, also nach dem Merge von #113.

### 1. Startseite

- **Neu:** h1 „Upgrades on Bitcoin Cash and Zcash, measured independently“, dazu neuer Lead, Title und Description.
- **Karten:** Die Messkacheln (Bitcoin Cash tempnet, Zcash testnet, Alexandria, Kaspa) sind ersetzt durch genau drei Karten: Zcash NU7, Zcash NU8 und Bitcoin Cash 2027.
  - Jede Karte verlinkt ihre Seite mit den fünf Stufen.
  - Die Sätze der Karten kommen aus denselben Daten wie die Stufen.
- **Geblieben:** der Abschnitt zur Unabhängigkeit, der neueste Report (PH-UR-2026-002), der Block mit den gewerteten Prognosen, die Grafik zum Zcash-Testnet, die Zitate, die Leistungen und der Kontakt.

### 2. Seiten mit festen Stufen

Jede Upgrade-Seite zeigt dieselben fünf Stufen: Forecast, Activation, 24 hours, 7 days, 30 days.
- Eine Stufe zeigt nur, was als Datei vorliegt.
- Sonst steht sie auf „Open, planned around <Datum>, an estimate.“
- Liegt das geplante Datum schon zurück und gibt es keine Datei, steht da „Open, planned around <Datum> as an estimate, not counted yet.“
- Fehlt eine Stufe im Erzeuger, bricht der Bau ab.

| Seite | Forecast | Activation | 24 hours | 7 days | 30 days |
|---|---|---|---|---|---|
| /zcash-nu7 (bleibt, Abschnitt oben neu) | 4 Prognosen, alle im Band (`data/track-record.json`) | 6.11.2026, 02:34:02 UTC, counted, PH-UR-2026-001 | keine eigene Zählung, PH-UR-2026-001 zählt bis 9.11., 02:33 UTC | keine eigene Zählung | PH-UR-2026-002 vom 7.12.2026 |
| /zcash-nu8 (neu) | keine Prognose veröffentlicht | Block 3,685,000, 17.12.2026, 03:33:10 UTC, Median 19.0 s davor und 17.0 s danach (counted), 17.3 s ideale Kette (computed) | open, 18.12.2026, not counted yet | open, um 24.12.2026 | open, um 16.1.2027 |
| /bitcoin-cash-2027 (neu) | open, Band geplant bis 14.2.2027 | open, erwartet um 15.5.2027, über die Median Time Past (BCHN v29.2.0) | open, 16.5.2027 | open, 22.5.2027 | open, 14.6.2027 |

**/zcash-nu8 im Einzelnen**
- **Daten:** Die Zahlen rechnet der Erzeuger aus einer Kopie der CSV der Zählung, `data/zcash-nu8/nu8-activation-intervals-2026-12-17.csv`. Die sha256 ist die aus der Ablage im Zähl-Repo, sonst bricht der Bau ab.
- **Nachgerechnet:** Median 19.0 s davor und 17.0 s danach, je 100 Abstände, Aktivierungsblock 03:33:10 UTC. Das stimmt mit deinen Zahlen überein.
- **Spezifikation:** ZIP 280, Deployment of the NU8 Network Upgrade. Dort steht Mainnet 3685000 und Protokollversion 170210, Status Draft.
- **Neu auf der Seite:**
  - eine Zeile „Measurement uncertainty“: 95-%-Bereich des Medians 12 bis 27 s davor und 14 bis 22 s danach. Die Bereiche überlappen, und die Seite sagt das ausdrücklich: 100 Abstände je Seite zeigen keine Änderung;
  - die Methoden-ID PH-M-001;
  - ein Abschnitt „How can you check these numbers?“ ohne Link. Die Datendatei in pulsehawk/methods wird verlinkt, sobald sie dort liegt, in `NU8_METHODS_CSV` in `b2b_pages.py`.
- **Prüfung:** /zcash-nu8 zählt jetzt als Messseite (`b2b_check`) und als Berichtsseite mit den vier Feldern (Wächter).
  - Next count lautet „Zcash NU8 after 30 days, planned for 16 January 2027.“, von dir bestätigt am 23.12.2026.

### 3. Kalender

- `upgrades.html` zeigt nur noch Bitcoin Cash und Zcash (`KALENDER_KETTEN`), 5 Einträge.
- Die anderen Einträge bleiben in `data/upgrades.json`, stehen aber nicht mehr online.
- `datiert.py --pruefen` meldet nur noch vergangene Termine, die im Kalender stehen. BNB Jenner fällt damit aus der Meldung.
- NU8 bleibt „proposed“, wie entschieden.

### 4. Kaspa raus

Entfernt oder geändert:
- `cases/kaspa.html` und `cases/alexandria.html`: Seiten aus dem Erzeuger entfernt, beide Adressen leiten auf /reports/ um.
  - Die Umleitungsseite hat den Titel „PulseHawk reports“, noindex, kein Hinweis auf eine andere Marke.
  - Sie steht nicht in der Sitemap.
- `og/kaspa.png`, `og/alexandria.png`: gelöscht.
- `reports/index.html`, `index.html`, `llms.txt`, `sitemap.xml`: die beiden Seiten und Karten fehlen, über den Neubau.
- `contact.html`: Platzhalter „Zcash testnet, Bitcoin Cash mainnet“ statt „…, Kaspa mainnet“.
- `data/measurements.json`: Einträge `kaspa` und `alexandria` entfernt, 2 bleiben.
- `data/next-count.json`: Einträge /cases/kaspa und /cases/alexandria entfernt.
- `data/weekly/2026-11-22.json`: Der Hinweis nennt „unserem Zaehl-Repo“ statt des Repo-Namens. Werte und Seite sind unverändert.
- `scripts/b2b_pages.py`: Erzeuger der beiden Fallseiten entfernt (155 Zeilen), dazu die Darstellung von TE-001.
- `scripts/report_waechter.py`: Beispiel im Selbsttest auf `cases/bitcoin-cash.html`. Umleitungsseiten werden nicht als Berichtsseite geprüft.

Keine Messskripte gelöscht.

**Wo „Kaspa“ noch steht**
- **Öffentlich:**
  - die TE-001-Zeile auf /track-record und /corrections, so verlangt;
  - zwei Einträge auf /corrections (C-002, C-003) mit der Seite „/cases/kaspa“. Die Seite sagt „Entries are never removed“. Deshalb stehen sie weiter da, jetzt als Text ohne Link, weil die Adresse umleitet. Siehe Frage 2.
- **In Skripten:**
  - Herkunftskommentare zum Zähl-Repo in `b2b_pages.py` und `upgrade_report.py`;
  - in `b2b_check.py` die Kettenliste und zwei Testsätze der Spezifikationsregel;
  - die Markenprüfung.
  - Keines davon baut eine Seite.

### 5. TE-001

- **Die Zeile:** Auf /track-record (Abschnitt „Scheduled protocol events“) und oben im Log von /corrections steht genau diese Zeile, ohne Link: „TE-001 (Kaspa block reward step) was moved off this site on 24 December 2026, because PulseHawk no longer measures Kaspa. Its forecasts and result stay public in the history of this site's repository.“
- **Datum:** Es steht als `TE_UMZUG` in `b2b_pages.py`, gesetzt auf den 24.12.2026, den Tag nach deiner neuen Frist. Dasselbe Datum tragen die beiden neuen Seiten als Veröffentlichung (`NU8_STUFEN_STAND`, `BCH27_STAND`).
  - Mergst du an einem anderen Tag, steht dort trotzdem der 24.12. Sag mir den Tag, dann ändere ich die drei Werte vor dem Merge.
- **Daten:** `data/track-record-events.json` hat keine Einträge mehr. Der Bau bricht ab, falls dort wieder einer auftaucht.
- **Stündlicher Lauf:** `te_sync.py` meldet ohne Eintrag „nichts zu tun“, der stündliche Lauf bleibt grün. Ein Test mit leerer Quelle lief.
- **Für dich:** Die Repo-Variable `TE_QUELLE` zeigt weiter auf die Quelle von TE-001. Du kannst sie löschen, dann tut der Lauf gar nichts mehr.

### 6. Alte Marktseiten

Nichts zu ändern. bitcoin-halving-to-top, bitcoin-top-to-bottom, bitcoin-drawdown, bitcoin-bull-run-length, bitcoin-dominance, gold-in-bitcoin-bear-markets, markets, what-if und archive sind seit 27.10.2026 Umleitungsseiten auf /method.
- Sie haben noindex und stehen weder in der Navigation noch in der Sitemap.
- Gelöscht ist keine.

### 7. Besuche

- **Zähler:** Cloudflare Web Analytics, ein Beacon je Seite. `b2b_check` verlangt ihn auf jeder gebauten Seite, sonst bricht der Bau ab.
- **Neue Seiten:** /zcash-nu8 und /bitcoin-cash-2027 tragen ihn, also sind die Besuche ab dem Merge zählbar, je Pfad im Cloudflare-Dashboard.
- **Nicht gezählt:** die Umleitungsseiten. Sie haben keinen Beacon, gezählt wird erst die Zielseite /reports/.
- Nichts Neues eingebaut.

### Liste aller entfernten und umgeleiteten Seiten

| Adresse | Was | seit |
|---|---|---|
| /cases/kaspa | entfernt, leitet auf /reports/ | PR 2 |
| /cases/alexandria | entfernt, leitet auf /reports/ | PR 2 |
| /og/kaspa.png, /og/alexandria.png | gelöscht | PR 2 |
| TE-001 auf /track-record | ersetzt durch die Umzugszeile | PR 2 |
| /bitcoin-halving-to-top, /bitcoin-top-to-bottom, /bitcoin-drawdown, /bitcoin-bull-run-length, /bitcoin-dominance, /gold-in-bitcoin-bear-markets, /markets, /what-if, /archive | Umleitung auf /method, noindex | 27.10.2026, unverändert |

Neu: /zcash-nu8 und /bitcoin-cash-2027.

### Prüfungen PR 2 (21.12.2026, wiederholt am 23.12.2026 auf main 1690d6e, Bau jetzt ohne PH_VORSCHLAG)

- `python3 scripts/b2b_pages.py` ohne `PH_VORSCHLAG`: 0 von 29 Seiten mit Funden.
- `python3 scripts/report_waechter.py --pruefen` ohne `PH_VORSCHLAG`: PH-UR-2026-001 und sieben Berichtsseiten ok, darunter /zcash-nu8.
- Selbsttests: `report_waechter` 0 von 88 falsch, `b2b_check` 0 von 33 falsch, `datiert` 0 von 18 falsch, `te_sync` 6 von 6 richtig. pyflakes ohne Befund.
- **Im Browser bei 390 und 1440 px:** Start, /zcash-nu7, /zcash-nu8, /bitcoin-cash-2027, /upgrades, /track-record, /corrections, /reports/ und /contact. Keine waagrechte Scrollbreite, keine JS-Fehler.
  - /cases/kaspa und /cases/alexandria landen auf /reports/.
- Kein Treffer für Kaspa Pulse oder gokugalax in den gebauten Seiten, llms.txt und sitemap.xml.
- Keine Datei unter `.github/workflows/` oder `deploy/` geändert. Secret-Scan vor dem Push sauber.
- **Bilder:** `berichte/2026-12-23-umbau-schritt2/`, je Seite `start-`, `zcash-nu8-` und `bitcoin-cash-2027-` mit 390 oder 1440 im Namen. Sie sind aus dem Branch gebaut, noch nicht live.

### Was mir auffiel

- **Frist der Startseite:** Der neueste Report ist vom 7.12. Nach `FRISCH_TAGE = 21` baut die Startseite ab dem 28.12. die zeitlose Fassung, und `datiert --pruefen` meldet rot.
  - /zcash-nu8 ist kein Eintrag in `data/reports.json` und zählt dafür nicht.
- **Eigene Beschreibung:** „across all chains“ stand in der Organisationsbeschreibung (Schema) und im Kopf von llms.txt. Auf den Leistungsseiten kam es nur über dieses Schema vor, im sichtbaren Text dort nicht. Geändert am 23.12.2026, auf deinen Wunsch:
  - Schema (`ORG` in `b2b_pages.py`, steht auf jeder Seite): „It measures how Bitcoin Cash and Zcash behave under load, with its own nodes or header clients, an open method, dated numbers and raw data.“
  - llms.txt: „Independent blockchain measurement under load, on Bitcoin Cash and Zcash.“
  - Danach kein Treffer für „all chains“ in gebauten Seiten, llms.txt und sitemap.xml.
- **NU8 im Kalender:** „proposed“ ohne Höhe, auf /zcash-nu8 dagegen „activated at block 3,685,000“. Das ist so gewollt, bis die 30-Tage-Datei liegt.

## Offene Fragen an Ben

Keine. Deine Antworten vom 23.12.2026:
1. **Next count der acht Werte:** bestätigt am 22.12.2026, erster Commit dieses PR.
2. **/corrections C-002 und C-003:** bleiben, wie sie sind, mit „/cases/kaspa“ als Text ohne Link. Einträge werden nie entfernt oder umbenannt.
3. **Bitcoin Cash 2027:** bleibt vorerst bei „the next consensus change“ ohne CHIP. Du trägst die CHIPs mit Quelle nach, sobald die Liste belegt ist.
4. **NU7 24 Stunden und 7 Tage:** „No separate count for this stage.“ bleibt.
5. **NU8 24 Stunden und 7 Tage:** keine Nachzählung aus den Köpfen. Die Stufen bleiben offen, Zählungen kommen nur aus der Mess-Sitzung.
6. **Next count von /zcash-nu8:** bestätigt am 23.12.2026.

## Was Ben tun muss

- PR #114 prüfen und mergen, am Do 24.12.2026. Mergst du an einem anderen Tag, sag es mir vorher, dann ändere ich die Daten (`TE_UMZUG`, `NU8_STUFEN_STAND`, `BCH27_STAND`).
- Den Branch `site/folge-110-112` auf GitHub löschen.
- Die Repo-Variable `TE_QUELLE` löschen, wenn du magst. Nötig ist es nicht.

## Merge und Abnahme (Do 24.12.2026)

- **Merge:** PR #114 hat Ben am 24.12.2026 um 08:13 UTC gemergt, Merge-Commit e00b4de. Die Seiten sind ausgeliefert, „pages build and deployment“ und der Secret-Scan liefen grün.
- **Abnahme auf pulsehawk.io:** Ich habe jede Seite abgerufen und die geänderten Stellen geprüft.
  - Startseite: Die h1 lautet „Upgrades on Bitcoin Cash and Zcash, measured independently“. Die Karten verlinken /zcash-nu8 und /bitcoin-cash-2027, kein „Kaspa“ im Text.
  - /zcash-nu8: Published 24 December 2026, Median 19.0 s und 17.0 s. Next count „Zcash NU8 after 30 days, planned for 16 January 2027.“
  - /bitcoin-cash-2027: alle fünf Stufen offen mit geplantem Datum als estimate.
  - /weekly/2026-12-06: Next count „No further count scheduled.“
  - /track-record und /corrections: die TE-001-Zeile mit dem 24. Dezember 2026.
  - /cases/kaspa und /cases/alexandria: Umleitung auf /reports/, Titel „PulseHawk reports“.
  - llms.txt beginnt mit „Independent blockchain measurement under load, on Bitcoin Cash and Zcash.“ Kein „Kaspa“ und kein „all chains“ mehr.
  - In der Startseite steht „all chains“ nicht mehr.
  - sitemap.xml: /zcash-nu8 und /bitcoin-cash-2027 sind drin, die Fallseiten nicht.
- **Noch offen für Ben:** Der Branch `site/folge-110-112` liegt weiter auf GitHub und lässt sich von hier nicht löschen.
- **Dieser Nachtrag:** Weil #114 schon gemergt ist, kommt er nach CLAUDE.md in einen eigenen kleinen Branch mit PR. Ich merge ihn selbst, es ändert sich nur diese Berichtsdatei.
