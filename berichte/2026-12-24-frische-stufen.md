FÜR DAS FENSTER

- **PR:** #118, Branch `site/frische-stufen`, auf main 67a957c. Du mergst, bitte vor Mo 28.12.
- **Ergebnis:** Gezählte Stufen der Upgrade-Seiten zählen jetzt für die Frische der Startseite. Als Datum gilt das Ende des Fensters. Mit „7 days“ von /zcash-nu8 (Fensterende 24.12.2026) sieht das so aus:
  - Mo 28.12.: `datiert --pruefen` grün (4 Tage), die Startseite bleibt datiert.
  - Ab Do 7.1.2027 gelb.
  - Ab Do 14.1. rot.
  - Ab Fr 15.1. zeitlose Fassung, falls bis dahin nichts Neues kommt. Die 30-Tage-Stufe ist für den 16.1. geplant.
- **Unverändert:** Die Karte „Latest report“ zeigt weiter PH-UR-2026-002. Keine gebaute Seite ändert sich.
- **Workflows:** keine Datei unter `.github/workflows/` oder `deploy/` geändert. `datiert-pruefung.yml` ruft das Skript unverändert auf und wertet nur den Exit-Code aus.
- **Kopf:** Branch `site/frische-stufen`, letzter Commit.

# Frische der Startseite zählt gezählte Stufen (Auftrag 24.12.2026)

## Was gemacht wurde

**`scripts/datiert.py`**
- **Neue Liste `STUFEN_DATEIEN`:** die zwei JSON der NU8-Stufen in `data/zcash-nu8/`.
- **Neue Funktion `neueste_stufe()`:**
  - liest diese Dateien und nimmt als Datum `fenster_a_ende_utc`, das Ende des Fensters;
  - es zählen nur Dateien, die als vollständig und belegt markiert sind und keine Lücke haben.
- **Neue Funktion `neuester_stand()`:** gibt das jüngere von beidem zurück, den neuesten Report aus `data/reports.json` oder die jüngste Stufe.
- **`alter_tage()`:** misst jetzt am Ergebnis von `neuester_stand()`. Damit folgen `zeitlos()`, `stufe()` und die tägliche Prüfung.
- **`aufmacher_report()`:** unverändert. Die Karte „Latest report“ bleibt beim Report.
- **Meldetexte der täglichen Prüfung:** nennen jetzt den jüngsten Stand, Report oder Stufe, statt immer „neuester report“.
- **Selbsttest:** vier neue Fälle, jetzt 22 statt 18.
  - eine jüngere Stufe zählt, die Startseite bleibt datiert;
  - eine unvollständige Stufe zählt nicht;
  - eine ältere Stufe ändert nichts, der Report zählt;
  - „Latest report“ bleibt beim Report.

**`scripts/b2b_pages.py`**
- Der Bau bricht ab, wenn eine gebaute gezählte Stufe nicht in `datiert.STUFEN_DATEIEN` steht, oder wenn dort eine Datei fehlt.
- Eine neue Stufe kann so nicht gebaut werden, ohne für die Frische zu zählen.

## Was das für die nächsten Wochen heißt

Nachgerechnet mit `--heute` und `PH_HEUTE`:

| Tag | `datiert --pruefen` | Startseite |
|---|---|---|
| Do 24.12.2026 | grün, 0 Tage | datiert |
| Mo 28.12.2026 | grün, 4 Tage | datiert |
| Mi 13.1.2027 | gelb, 20 Tage, noch 1 | datiert |
| Do 14.1.2027 | rot, 21 Tage | datiert |
| Fr 15.1.2027 | rot, 22 Tage | zeitlos |

**Ein Hinweis:** Im Bericht zu #116 schrieb ich „bis 14.1.2027 frisch“. Genau ist: rot ab 14.1., die zeitlose Fassung ab 15.1. Die Grenze von 21 Tagen gilt wie bisher, für rot ab 21 Tagen und für zeitlos ab mehr als 21.

## Prüfungen (24.12.2026)

- `python3 scripts/b2b_pages.py` ohne `PH_VORSCHLAG`: 0 von 29 Seiten mit Funden. Keine gebaute Datei ändert sich, auch `index.html` nicht.
- `python3 scripts/report_waechter.py --pruefen`: alle Berichtsseiten ok.
- Selbsttests: `datiert` 0 von 22 falsch, `report_waechter` 0 von 88 falsch, `b2b_check` 0 von 33 falsch, `te_sync` 6 von 6 richtig. pyflakes ohne Befund.
- `python3 scripts/datiert.py --pruefen`: „frische gruen: juengster stand (stufe data/zcash-nu8/2026-12-24-nu8-7-tage.json) ist 0 tage alt“.
- Secret-Scan vor dem Push sauber.

## Merge

Die drei Bedingungen für den Selbst-Merge aus CLAUDE.md sind erfüllt:
- keine Workflow-, Deploy- oder c2-Datei;
- Checks grün, keine Konflikte;
- kein öffentlicher Text geändert.

Mein Merge wurde in dieser Sitzung trotzdem nicht zugelassen. Du mergst deshalb, am besten vor Mo 28.12. Ohne den Merge meldet `datiert --pruefen` an diesem Tag rot.

## Offene Fragen an Ben

Keine.

## Was Ben tun muss

- PR #118 mergen, vor Mo 28.12.
- Kommt eine gezählte Stufe für eine andere Upgrade-Seite dazu, etwa Bitcoin Cash 2027, gehört ihre Datei in `STUFEN_DATEIEN`. Der Bau erinnert daran.
