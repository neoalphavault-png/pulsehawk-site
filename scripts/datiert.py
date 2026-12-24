#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""datiert.py, die datierte Schicht von pulsehawk.io (Ben, 11.11.2026).

Leitregel: Die Seite ist entweder zeitlos oder automatisch aktuell. Eine Zahl
steht nur dann auf der Startseite, wenn sie aus einer Datei kommt, die eine
Veroeffentlichung sowieso aendert:

  data/reports.json        die Reports, der neueste ist der Aufmacher-Beleg
  data/measurements.json   die Messungen mit Wert, Fenster und Datum
  data/track-record.json   die gewerteten Prognosen und ihr interval score

Der Bau bricht ab, statt zu warnen, bei echten Fehlern:
  - einem Wert fehlt label, Fenster oder Veroeffentlichungsdatum,
  - die sha256 eines Reports passt nicht zu seiner CSV.

Das Alter misst der juengste datierte Stand: der neueste Report oder eine
gezaehlte Stufe einer Upgrade-Seite (STUFEN_DATEIEN, Datum ist das Ende des
Fensters, Ben, 24.12.2026). Die Karte "Latest report" bleibt beim Report.
Ist dieser Stand aelter als FRISCH_TAGE Tage, baut die Startseite die
zeitlose Fassung (Ben, 11.11.2026, Teil 2): "Latest report" ohne Kopfzahl,
Messkacheln mit Werten aelter als die Grenze entfallen zugunsten eines Links
auf /reports/. Ein Bau fuer eine Korrektur scheitert daran nicht.

Die taegliche Pruefung (Workflow datiert-pruefung.yml) liest nur und meldet
nach #ops-log: gelb ab GELB_TAGE mit den Resttagen, rot ab FRISCH_TAGE.

    python3 scripts/datiert.py                      pruefen, wie der bau
    python3 scripts/datiert.py --pruefen [--melden] [--probe]
    python3 scripts/datiert.py --selbsttest
"""

import datetime
import hashlib
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

# die schwellen stehen hier allein, damit sie sich aendern lassen (Ben, 11.11.2026)
FRISCH_TAGE = 21     # danach baut die startseite die zeitlose fassung, die pruefung meldet rot
GELB_TAGE = 14       # ab hier meldet die taegliche pruefung gelb mit den resttagen

REPORTS = "data/reports.json"
MESSUNGEN = "data/measurements.json"
TRACK = "data/track-record.json"
UPGRADES = "data/upgrades.json"
# gezaehlte stufen der upgrade-seiten zaehlen fuer das alter (Ben, 24.12.2026).
# Datum ist das ende des fensters (fenster_a_ende_utc), nur vollstaendig belegte
# dateien zaehlen. b2b_pages.py prueft, dass die liste zu den gebauten stufen passt.
# Die karte "Latest report" bleibt beim neuesten report.
STUFEN_DATEIEN = [
    "data/zcash-nu8/2026-12-24-nu8-24-stunden.json",
    "data/zcash-nu8/2026-12-24-nu8-7-tage.json",
]
LABELS = {"counted", "computed", "source"}
MONATE = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
E = html.escape


class Abbruch(SystemExit):
    """der bau bricht ab, mit klarer meldung und exit-code 1."""

    def __init__(self, funde):
        self.funde = funde
        super().__init__("datierte schicht, bau abgebrochen\n  " + "\n  ".join(funde))


def heute():
    """das datum des baus in utc. PH_HEUTE=JJJJ-MM-TT setzt es fuer proben und
    selbsttests, etwa um die zeitlose fassung zu zeigen; im normalen bau leer."""
    if os.environ.get("PH_HEUTE"):
        return iso_datum(os.environ["PH_HEUTE"])
    return datetime.datetime.now(datetime.timezone.utc).date()


def iso_datum(s):
    return datetime.date.fromisoformat(str(s))


def zeit(s):
    return datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00"))


def lang(d):
    d = iso_datum(d) if not isinstance(d, datetime.date) else d
    return "%d %s %d" % (d.day, MONATE[d.month - 1], d.year)


def fenster_text(f):
    """'15 October 2026, 12:56 UTC to 11 November 2026, 09:58 UTC'; ein fenster
    aus ganzen tagen (from_date, to_date) ohne uhrzeit."""
    if f.get("from_date"):
        a, b = iso_datum(f["from_date"]), iso_datum(f["to_date"])
        return "%s to %s" % (lang(a), lang(b))
    a, b = zeit(f["from_utc"]), zeit(f["to_utc"])
    return "%s, %s UTC to %s, %s UTC" % (lang(a.date()), a.strftime("%H:%M"), lang(b.date()), b.strftime("%H:%M"))


def dauer_text(s):
    s = int(round(s))
    h, rest = divmod(s, 3600)
    m, sek = divmod(rest, 60)
    return " ".join((["%d h" % h] if h else []) + (["%d min" % m] if h or m else []) + ["%d s" % sek])


def lade(pfad, repo=REPO):
    with open(os.path.join(repo, pfad), encoding="utf-8") as fh:
        return json.load(fh)


# --- pruefen -------------------------------------------------------------

def pruefe_reports(reps, tag, repo=REPO):
    f = []
    if not reps:
        return ["data/reports.json hat keinen report"]
    for r in reps:
        rid = r.get("id", "?")
        for k in ("id", "network", "title", "window", "published", "method_version", "path", "csv", "csv_sha256"):
            if not r.get(k):
                f.append("%s ohne %s" % (rid, k))
        try:
            iso_datum(r.get("published"))
        except (TypeError, ValueError):
            f.append("%s ohne gueltiges veroeffentlichungsdatum" % rid)
            continue
        w = r.get("window") or {}
        try:
            if zeit(w["from_utc"]) >= zeit(w["to_utc"]):
                f.append("%s fenster leer" % rid)
        except (KeyError, TypeError, ValueError):
            f.append("%s ohne fenster from_utc und to_utc" % rid)
        csv = os.path.join(repo, str(r.get("csv", "")).lstrip("/"))
        if not os.path.isfile(csv):
            f.append("%s csv fehlt %s" % (rid, r.get("csv")))
        elif hashlib.sha256(open(csv, "rb").read()).hexdigest() != r.get("csv_sha256"):
            f.append("%s sha256 passt nicht zu %s" % (rid, r.get("csv")))
    # das alter ist kein fehler mehr, es schaltet auf die zeitlose fassung (Ben, 11.11.2026)
    return f


def neueste_stufe(repo=REPO):
    """(datum, pfad) der juengsten gezaehlten stufe einer upgrade-seite, sonst None."""
    beste = None
    for pfad in STUFEN_DATEIEN:
        voll = os.path.join(repo, pfad)
        if not os.path.isfile(voll):
            continue
        with open(voll, encoding="utf-8") as fh:
            d = json.load(fh)
        if not (d.get("vollstaendig") and d.get("belegt")) or d.get("luecken"):
            continue
        datum = iso_datum(str(d.get("fenster_a_ende_utc", ""))[:10])
        if beste is None or datum > beste[0]:
            beste = (datum, pfad)
    return beste


def neuester_stand(repo=REPO):
    """(datum, beschreibung) des juengsten datierten stands: neuester report
    oder gezaehlte stufe einer upgrade-seite, was juenger ist."""
    rep = neuester_report(repo)
    stand_ = (iso_datum(rep["published"]), "report %s" % rep["id"])
    st = neueste_stufe(repo)
    if st and st[0] > stand_[0]:
        stand_ = (st[0], "stufe %s" % st[1])
    return stand_


def alter_tage(tag=None, repo=REPO):
    """alter des juengsten datierten stands in tagen (report oder gezaehlte stufe)."""
    return ((tag or heute()) - neuester_stand(repo)[0]).days


def zeitlos(tag=None, repo=REPO):
    """True, wenn die startseite die zeitlose fassung baut."""
    return alter_tage(tag, repo) > FRISCH_TAGE


def frisch(datum, tag=None):
    """ein wert gilt als frisch, solange er nicht aelter als die grenze ist."""
    return ((tag or heute()) - iso_datum(datum)).days <= FRISCH_TAGE


def stufe(tag=None, repo=REPO):
    """gruen, gelb oder rot fuer die taegliche pruefung, mit alter und resttagen."""
    alter = alter_tage(tag, repo)
    rest = FRISCH_TAGE - alter
    if alter >= FRISCH_TAGE:
        return "rot", alter, rest
    if alter >= GELB_TAGE:
        return "gelb", alter, rest
    return "gruen", alter, rest


def pruefe_messungen(mes):
    f = []
    for m in mes:
        mid = m.get("id", "?")
        try:
            iso_datum(m.get("published"))
        except (TypeError, ValueError):
            f.append("messung %s ohne veroeffentlichungsdatum" % mid)
        if m.get("value") is not None:
            if m.get("label") not in LABELS:
                f.append("messung %s wert ohne label counted, computed oder source" % mid)
            w = m.get("window") or {}
            if m.get("label") == "source":
                if not m.get("checked"):
                    f.append("messung %s quellwert ohne pruefdatum" % mid)
            elif not ((w.get("from_utc") and w.get("to_utc")) or (w.get("from_date") and w.get("to_date"))):
                f.append("messung %s wert ohne fenster" % mid)
            c = m.get("compare")
            if c and c.get("label") not in LABELS:
                f.append("messung %s vergleichswert ohne label" % mid)
        elif not (m.get("window") or m.get("checked")):
            f.append("messung %s ohne fenster oder pruefdatum" % mid)
    return f


def interval_score(e):
    """Gneiting und Raftery (2007) fuer ein zentrales band mit niveau 1 - alpha:
    breite plus 2/alpha mal der abstand, wenn der wert ausserhalb liegt.
    In sekunden. None, wenn die prognose noch offen ist."""
    s, r = e.get("estimate") or {}, e.get("result") or {}
    if not (s.get("band_utc") and r.get("value_utc") and s.get("band_level")):
        return None
    lo, hi = (zeit(x).timestamp() for x in s["band_utc"])
    y = zeit(r["value_utc"]).timestamp()
    alpha = 1 - s["band_level"] / 100.0
    return (hi - lo) + (2 / alpha) * max(0.0, lo - y) + (2 / alpha) * max(0.0, y - hi)


def prognosen(track):
    """die gewerteten prognosen mit score, fuer startseite und /track-record."""
    gew = [e for e in track["entries"] if e.get("art") == "estimate" and e.get("status") in ("in band", "outside")]
    f = []
    for e in gew:
        if interval_score(e) is None:
            f.append("%s gewertet, aber ohne value_utc, band_utc oder band_level" % e["id"])
    if not track.get("updated"):
        f.append("data/track-record.json ohne updated")
    return gew, f


def alles_pruefen(tag=None, repo=REPO):
    tag = tag or heute()
    reps = lade(REPORTS, repo)["reports"]
    mes = lade(MESSUNGEN, repo)["measurements"]
    gew, f_tr = prognosen(lade(TRACK, repo))
    return pruefe_reports(reps, tag, repo) + pruefe_messungen(mes) + f_tr


def oder_abbruch(tag=None, repo=REPO):
    f = alles_pruefen(tag, repo)
    if f:
        raise Abbruch(f)


# --- html ----------------------------------------------------------------

def neuester_report(repo=REPO):
    return max(lade(REPORTS, repo)["reports"], key=lambda r: r["published"])


def aufmacher_report(repo=REPO):
    """der neueste vollstaendige report fuer startseite und "See a sample report",
    ohne follow-ups (Ben, 2.12.2026). Die frische zaehlt weiter jeden report."""
    return max((r for r in lade(REPORTS, repo)["reports"] if not r.get("follow_up_of")), key=lambda r: r["published"])


def stand(label, fenster=None, published=None, checked=None):
    """die sichtbare stand-zeile, ohne sie gilt eine zahl als fehler."""
    teile = []
    if fenster:
        teile.append("%s over %s" % (label, fenster_text(fenster)))
    elif checked:
        teile.append("%s, checked %s" % (label, lang(checked)))
    if published:
        teile.append("published %s" % lang(published))
    return '<p class="dstand">%s</p>' % E(", ".join(teile))


def headline(r, repo=REPO):
    h = r.get("headline")
    if not h:
        return ""
    kopf = lade("data/reports/%s.json" % h["slug"], repo)
    werte = kopf.get("werte") or {}
    if h["key"] not in werte:
        return ""
    w, n = werte[h["key"]]["wert"], werte[h["key"]]["n"]
    what = E(h["what"])
    satz = "%s, %s s counted, n %s" % (what[:1].upper() + what[1:], w,
                                       "{:,}".format(int(n)) if str(n).isdigit() else E(str(n)))
    if h.get("model_key") in werte:
        satz += ", against %s s computed %s" % (werte[h["model_key"]]["wert"], E(h.get("model_what", "")))
    return '<div class="dwert">%s s</div><p>%s.</p>' % (w, satz)


def report_karte(r, link, repo=REPO, ohne_zahl=False):
    """mit ohne_zahl die zeitlose fassung: titel, kennung und link, keine kopfzahl."""
    if ohne_zahl:
        return ('<div class="drep"><p class="dkick">Latest report, %s</p><h3>%s</h3><p>%s, %s.</p>'
                '<p>%s.</p></div>'
                % (E(r["id"]), link(r["path"], E(r["title"])), E(r["network"]), E(r.get("subject", "")),
                   link(r["path"], "Read the report with its window, date and raw data")))
    return ('<div class="drep dz"><p class="dkick">Latest report, %s</p><h3>%s</h3><p>%s, %s.</p>%s%s'
            '<p class="dmeta">Method v%s. %s, sha256 <code>%s…</code>.</p></div>'
            % (E(r["id"]), link(r["path"], E(r["title"])), E(r["network"]), E(r.get("subject", "")),
               headline(r, repo), stand("counted", r["window"], r["published"]), E(r["method_version"]),
               link(r["csv"], "Download the CSV"), E(r["csv_sha256"][:16])))


def messung_karte(m, link):
    wert = ""
    if m.get("value") is not None:
        vergleich = ""
        c = m.get("compare")
        if c:
            vergleich = "<p>Against %s, %s, %s.</p>" % (E(c["value"]), E(c["label"]), E(c["what"]))
        wert = ('<div class="dwert">%s</div><p>%s, %s%s.</p>%s'
                % (E(m["value"]), E(m["subject"]), E(m["label"]),
                   (", n %s" % "{:,}".format(m["n"])) if m.get("n") else "", vergleich))
    else:
        wert = "<p>%s.</p>" % E(m["subject"])
    st = stand(m["label"], m.get("window"), m.get("published"), m.get("checked"))
    mehr = "<p>%s</p>" % link(m["path"], E(m.get("link_text") or "Read more")) if m.get("path") else ""
    return ('<div class="dkarte dz" id="%s"><h3>%s</h3>%s<p class="small">%s.</p>%s%s</div>'
            % (E(m["id"]), E(m["network"]), wert, E(m["how"][:1].upper() + m["how"][1:]), st, mehr))


def prognose_block(track, link):
    gew, _ = prognosen(track)
    if not gew:
        return ""
    drin = sum(e["status"] == "in band" for e in gew)
    scores = [interval_score(e) for e in gew]
    mittel = sum(scores) / len(scores)
    stufen = sorted({e["estimate"]["band_level"] for e in gew})
    erst = min(e["published"] for e in gew)
    letzt = max(e["published"] for e in gew)
    zahl = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}
    wort = lambda n: zahl.get(n, "{:,}".format(n))
    return ('<section class="dprog" id="forecasts"><h2>Forecasts, scored in public</h2>'
            '<p>We publish activation times before they happen, dated and with a band, and score every '
            'forecast against the block afterwards, misses included.</p>'
            '<div class="dz"><div class="dwert">%d of %d</div>'
            '<p>Our %s forecasts landed inside their %s band, counted. Mean interval score %s, lower is better.</p>'
            '%s</div><p>%s</p></section>'
            % (drin, len(gew), wort(len(gew)), " and ".join("%d%%" % s for s in stufen),
               dauer_text(mittel),
               '<p class="dstand">Forecasts published %s to %s, scored against the counted block, '
               'published %s</p>' % (lang(erst), lang(letzt), lang(track["updated"])),
               link("/track-record", "Every forecast and its score on our track record")))


# --- selbsttest ----------------------------------------------------------

def selbsttest():
    import tempfile
    import shutil
    falsch = 0
    anzahl = 22
    with tempfile.TemporaryDirectory() as tmp:
        for d in ("data", "data/reports", "reports"):
            os.makedirs(os.path.join(tmp, d), exist_ok=True)
        for p in (REPORTS, MESSUNGEN, TRACK):
            shutil.copy(os.path.join(REPO, p), os.path.join(tmp, p))
        for r in lade(REPORTS)["reports"]:
            ziel = os.path.join(tmp, r["csv"].lstrip("/"))
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            shutil.copy(os.path.join(REPO, r["csv"].lstrip("/")), ziel)
        neu = iso_datum(neuester_report()["published"])
        T = datetime.timedelta
        # das alter bricht nicht ab, es schaltet auf die zeitlose fassung und
        # stuft die taegliche pruefung (Ben, 11.11.2026, teil 2)
        faelle = [
            ("am tag der veroeffentlichung", neu, False, "gruen"),
            ("ein tag vor gelb", neu + T(days=GELB_TAGE - 1), False, "gruen"),
            ("ab gelb", neu + T(days=GELB_TAGE), False, "gelb"),
            ("genau an der grenze", neu + T(days=FRISCH_TAGE), False, "rot"),
            ("einen tag drueber", neu + T(days=FRISCH_TAGE + 1), True, "rot"),
        ]
        for name, tag, soll_zl, soll_st in faelle:
            fe = len(pruefe_reports(lade(REPORTS, tmp)["reports"], tag, tmp))
            zl, st = zeitlos(tag, tmp), stufe(tag, tmp)[0]
            ok = fe == 0 and zl == soll_zl and st == soll_st
            falsch += not ok
            print("  %s  %s, %d fehler, zeitlos %s, stufe %s, erwartet 0, %s, %s"
                  % ("ok  " if ok else "FEHL", name, fe, zl, st, soll_zl, soll_st))
        mes = lade(MESSUNGEN, tmp)["measurements"]
        ohne = [dict(mes[0], published=None)] + mes[1:]
        k = len(pruefe_messungen(ohne))
        falsch += k != 1
        print("  %s  messung ohne datum, %d funde, erwartet 1" % ("ok  " if k == 1 else "FEHL", k))
        ohne_f = [dict(mes[0], window=None)] + mes[1:]
        k = len(pruefe_messungen(ohne_f))
        falsch += k != 1
        print("  %s  wert ohne fenster, %d funde, erwartet 1" % ("ok  " if k == 1 else "FEHL", k))
        reps = lade(REPORTS, tmp)["reports"]
        kaputt = [dict(reps[0], csv_sha256="0" * 64)]
        k = len(pruefe_reports(kaputt, neu, tmp))
        falsch += k != 1
        print("  %s  falsche sha256, %d funde, erwartet 1" % ("ok  " if k == 1 else "FEHL", k))
        # gezaehlte stufen zaehlen fuer das alter (Ben, 24.12.2026)
        os.makedirs(os.path.join(tmp, "data/zcash-nu8"), exist_ok=True)

        def stufe_schreiben(ende, voll=True):
            with open(os.path.join(tmp, STUFEN_DATEIEN[-1]), "w", encoding="utf-8") as fh:
                json.dump({"vollstaendig": voll, "belegt": voll, "luecken": [],
                           "fenster_a_ende_utc": "%s 03:33:10" % ende.isoformat()}, fh)
        tag_x = neu + T(days=FRISCH_TAGE + 5)
        stufe_schreiben(neu + T(days=10))
        a_ = alter_tage(tag_x, tmp)
        ok_s = a_ == FRISCH_TAGE - 5 and not zeitlos(tag_x, tmp) and stufe(tag_x, tmp)[0] == "gelb"
        falsch += not ok_s
        print("  %s  juengere stufe zaehlt, alter %d, erwartet %d, nicht zeitlos"
              % ("ok  " if ok_s else "FEHL", a_, FRISCH_TAGE - 5))
        stufe_schreiben(neu + T(days=10), voll=False)
        a_ = alter_tage(tag_x, tmp)
        ok_s = a_ == FRISCH_TAGE + 5 and zeitlos(tag_x, tmp)
        falsch += not ok_s
        print("  %s  unvollstaendige stufe zaehlt nicht, alter %d, erwartet %d"
              % ("ok  " if ok_s else "FEHL", a_, FRISCH_TAGE + 5))
        stufe_schreiben(neu - T(days=3))
        a_ = alter_tage(tag_x, tmp)
        ok_s = a_ == FRISCH_TAGE + 5 and neuester_stand(tmp)[1].startswith("report ")
        falsch += not ok_s
        print("  %s  aeltere stufe, der report zaehlt, alter %d, erwartet %d"
              % ("ok  " if ok_s else "FEHL", a_, FRISCH_TAGE + 5))
        stufe_schreiben(neu + T(days=10))
        ok_s = aufmacher_report(tmp)["id"] == aufmacher_report()["id"]
        falsch += not ok_s
        print("  %s  latest report bleibt beim report, nicht bei der stufe" % ("ok  " if ok_s else "FEHL"))
        os.remove(os.path.join(tmp, STUFEN_DATEIEN[-1]))
    # abgelaufene termine (Ben, 20.11.2026)
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "data"))
        basis = {"chain": "Bitcoin Cash", "network": "testnet", "event": "May 2027 network upgrade",
                 "source": "https://example.org/", "confirmer": "BCHN"}
        eintraege = [dict(basis, id="vorbei", date="2026-11-15", status="scheduled"),
                     dict(basis, id="heute", date="2026-11-17", status="scheduled"),
                     dict(basis, id="kommt", date="2026-12-01", status="scheduled"),
                     dict(basis, id="bestaetigt", date="2026-11-10", status="activated"),
                     dict(basis, id="ohne", date=None, status="proposed")]
        with open(os.path.join(tmp, UPGRADES), "w", encoding="utf-8") as fh:
            json.dump({"entries": eintraege}, fh)
        zeile = '<tr id="vorbei"><td>a</td><td>b</td><td>c</td><td>d</td><td>%s</td><td>f</td></tr>'
        tag = iso_datum("2026-11-17")
        for name, seite, soll in (("seite alt, zeigt scheduled", zeile % "scheduled", [("vorbei", True)]),
                                  ("seite neu gebaut", zeile % "awaiting confirmation", [("vorbei", False)]),
                                  ("ohne seite", None, [("vorbei", False)])):
            pf = os.path.join(tmp, "upgrades.html")
            if seite is None:
                if os.path.exists(pf):
                    os.remove(pf)
            else:
                with open(pf, "w", encoding="utf-8") as fh:
                    fh.write(seite)
            ist = [(e["id"], alt) for e, alt in abgelaufene_termine(tag, tmp)]
            falsch += ist != soll
            print("  %s  termine %s, %s, erwartet %s" % ("ok  " if ist == soll else "FEHL", name, ist, soll))
        ist = abgelaufene_termine(iso_datum("2026-11-15"), tmp)
        falsch += ist != []
        print("  %s  termine am tag selbst, %d, erwartet 0" % ("ok  " if ist == [] else "FEHL", len(ist)))
        text = termine_text(abgelaufene_termine(tag, tmp))
        ok_t = "BCHN hat nicht bestaetigt" in text and "15 November 2026" in text
        falsch += not ok_t
        print("  %s  termine meldetext nennt bestaetiger und datum" % ("ok  " if ok_t else "FEHL"))
        # next count mit vergangenem termin (Ben, 11.12.2026)
        with open(os.path.join(tmp, NAECHSTE), "w", encoding="utf-8") as fh:
            json.dump({"pages": {"/weekly/a": {"art": "date", "was": "Weekly report 4", "datum": "2026-12-13"},
                                 "/weekly/b": {"art": "none"},
                                 "/reports/c": {"art": "published", "ziel": "/reports/d"}}}, fh)
        for name, t_, soll in (("next count am tag selbst", "2026-12-13", []),
                               ("next count einen tag danach", "2026-12-14", ["/weekly/a"])):
            ist = [p for p, _ in vorbei_naechste(iso_datum(t_), tmp)]
            falsch += ist != soll
            print("  %s  %s, %s, erwartet %s" % ("ok  " if ist == soll else "FEHL", name, ist, soll))
        ok_n = "13 December 2026" in naechste_text(vorbei_naechste(iso_datum("2026-12-14"), tmp))
        falsch += not ok_n
        print("  %s  next count meldetext nennt den termin" % ("ok  " if ok_n else "FEHL"))
    # interval score, zwei faelle von hand
    e_in = {"estimate": {"band_utc": ["2026-01-01T00:00:00Z", "2026-01-01T01:00:00Z"], "band_level": 90},
            "result": {"value_utc": "2026-01-01T00:30:00Z"}}
    e_aus = {"estimate": {"band_utc": ["2026-01-01T00:00:00Z", "2026-01-01T01:00:00Z"], "band_level": 90},
             "result": {"value_utc": "2026-01-01T01:01:00Z"}}
    for name, e, soll in (("im band, nur die breite", e_in, 3600.0), ("60 s drueber, 20 x 60 s strafe", e_aus, 4800.0)):
        ist = interval_score(e)
        falsch += abs(ist - soll) > 1e-6
        print("  %s  interval score %s, %.0f s, erwartet %.0f s" % ("ok  " if abs(ist - soll) < 1e-6 else "FEHL", name, ist, soll))
    print("%d von %d faellen falsch" % (falsch, anzahl))
    return 1 if falsch else 0


# --- abgelaufene termine im kalender (Ben, 20.11.2026) -------------------

def abgelaufene_termine(tag=None, repo=REPO):
    """Eintraege in data/upgrades.json mit status scheduled und einem datum vor
    tag. Bestaetigt ist ein upgrade erst mit status activated und quelle. Je
    eintrag (eintrag, zeigt_scheduled): zeigt_scheduled ist wahr, wenn die
    gebaute upgrades.html die zeile noch als scheduled fuehrt, die seite also
    seit dem termin nicht neu gebaut wurde."""
    tag = (tag or heute()).isoformat()
    try:
        with open(os.path.join(repo, "upgrades.html"), encoding="utf-8") as fh:
            seite = fh.read()
    except OSError:
        seite = ""
    aus = []
    for e in lade(UPGRADES, repo)["entries"]:
        if e.get("status") == "scheduled" and e.get("date") and e["date"] < tag:
            m = re.search(r'<tr id="%s">(.*?)</tr>' % re.escape(e["id"]), seite, flags=re.S)
            if seite and not m:
                continue   # nicht im kalender, der zeigt nur Bitcoin Cash und Zcash (Ben, 21.12.2026)
            zellen = re.findall(r"<td[^>]*>(.*?)</td>", m.group(1), flags=re.S) if m else []
            aus.append((e, len(zellen) > 4 and zellen[4].strip() == "scheduled"))
    return aus


def termine_text(abgelaufen):
    zeilen = []
    for e, alt in abgelaufen:
        wer = e.get("confirmer") or e["chain"]
        zeilen.append("%s %s, %s (%s), termin %s vorbei, %s hat nicht bestaetigt. %s"
                      % (e["chain"], e["network"], e["event"], e["id"], lang(e["date"]), wer,
                         "upgrades.html zeigt noch scheduled, seiten neu bauen." if alt
                         else "upgrades.html zeigt awaiting confirmation."))
    return ("pulsehawk.io kalender GELB: %d termin(e) vorbei ohne bestaetigung. Bestaetigung mit quelle in "
            "data/upgrades.json eintragen (status activated).\n- " % len(abgelaufen)) + "\n- ".join(zeilen)


# --- next count mit vergangenem termin (Ben, 11.12.2026) -----------------
NAECHSTE = "data/next-count.json"


def vorbei_naechste(tag=None, repo=REPO):
    """Eintraege in data/next-count.json mit art date oder height und einem
    datum vor tag: die seite nennt einen termin, der vorbei ist."""
    tag = (tag or heute()).isoformat()
    if not os.path.exists(os.path.join(repo, NAECHSTE)):
        return []
    return [(pfad, e) for pfad, e in sorted(lade(NAECHSTE, repo)["pages"].items())
            if e.get("art") in ("date", "height") and (e.get("datum") or "9999") < tag]


def naechste_text(vorbei):
    return ("pulsehawk.io next count GELB: %d seite(n) nennen einen termin, der vorbei ist. In "
            "data/next-count.json auf published umstellen, wenn die naechste seite steht, sonst mit Ben "
            "klaeren.\n- " % len(vorbei)) + "\n- ".join("%s, %s, termin %s" % (p, e.get("was"), lang(e["datum"]))
                                                         for p, e in vorbei)


def pruefen(melden=False, probe=False, tag=None, repo=REPO):
    """die taegliche pruefung: liest nur, baut nichts, schreibt nichts.
    Meldet gelb und rot nach #ops-log, ebenso echte fehler. Exit 1 bei rot
    oder fehler, sonst 0."""
    fehler = alles_pruefen(tag, repo)
    neu = neuester_report(repo)
    st, alter, rest = stufe(tag, repo)
    datum_, beleg = neuester_stand(repo)
    if fehler:
        text = ("pulsehawk.io frische ROT, die datierte schicht hat fehler, der naechste bau bricht ab:\n- "
                + "\n- ".join(fehler))
        st = "rot"
    elif st == "rot":
        text = ("pulsehawk.io frische ROT: juengster stand (%s) ist %d tage alt (vom %s), die grenze "
                "ist %d tage. Die startseite baut die zeitlose fassung ohne kopfzahl. Neuen report in "
                "data/reports.json oder eine gezaehlte stufe eintragen." % (beleg, alter, datum_, FRISCH_TAGE))
    elif st == "gelb":
        text = ("pulsehawk.io frische GELB: juengster stand (%s) ist %d tage alt (vom %s), noch %d "
                "tage bis zur grenze von %d tagen." % (beleg, alter, datum_, rest, FRISCH_TAGE))
    else:
        text = ("pulsehawk.io frische gruen: juengster stand (%s) ist %d tage alt, noch %d tage bis zur grenze."
                % (beleg, alter, rest))
    print("stufe=%s alter=%d rest=%d report=%s" % (st, alter, rest, neu["id"]))
    print(text)
    if melden and st != "gruen":
        sys.path.insert(0, os.path.join(HERE, "ph"))
        import ops_melden
        ops_melden.log(text, was="frische", probe=probe)
    # abgelaufene termine im kalender, eigene meldung, aendert den exit nicht
    # (Ben, 20.11.2026)
    abgelaufen = abgelaufene_termine(tag, repo)
    if abgelaufen:
        t_text = termine_text(abgelaufen)
        print(t_text)
        if melden:
            sys.path.insert(0, os.path.join(HERE, "ph"))
            import ops_melden
            ops_melden.log(t_text, was="termine", probe=probe)
    else:
        print("kalender: kein termin vorbei ohne bestaetigung")
    # next count mit vergangenem termin, eigene meldung, aendert den exit nicht
    vorbei = vorbei_naechste(tag, repo)
    if vorbei:
        n_text = naechste_text(vorbei)
        print(n_text)
        if melden:
            sys.path.insert(0, os.path.join(HERE, "ph"))
            import ops_melden
            ops_melden.log(n_text, was="next count", probe=probe)
    else:
        print("next count: kein termin vorbei")
    return 1 if st == "rot" else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selbsttest"]:
        sys.exit(selbsttest())
    if sys.argv[1:2] == ["--pruefen"]:
        tag_ = iso_datum(sys.argv[sys.argv.index("--heute") + 1]) if "--heute" in sys.argv else None
        sys.exit(pruefen(melden="--melden" in sys.argv, probe="--probe" in sys.argv, tag=tag_))
    try:
        oder_abbruch()
    except Abbruch as exc:
        print(exc)
        sys.exit(1)
    print("datierte schicht ok, neuester report %s vom %s, grenze %d tage"
          % (neuester_report()["id"], neuester_report()["published"], FRISCH_TAGE))
