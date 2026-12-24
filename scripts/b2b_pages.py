#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""b2b_pages.py, baut die Seiten der Messmarke PulseHawk.

WARUM ES DAS GIBT
Seit dem 15.10.2026 ist pulsehawk.io die B2B-Seite der Messmarke (Ben).
Zwoelf Seiten teilen sich Kopf, Leiste, Fuss, Schema und Zaehlung. Von Hand
gepflegt liefen die auseinander, also stehen sie hier an einer Stelle, und
dieses Skript schreibt fertiges, statisches HTML. Im Browser wird nichts
nachgeladen ausser Cloudflare Web Analytics; jede Zahl steht im Quelltext.

DIE ALTEN DATENSEITEN (Ben, 27.10.2026)
Die Bitcoin- und Marktseiten aus der frueheren DAY-Serie (Zyklus,
Drawdown, Dominanz, Gold, markets, what-if) und /archive leiten auf
/method weiter. GitHub Pages kann keinen HTTP-301 senden; die Weiterleitung
ist eine Seite mit meta refresh 0, canonical und noindex, wie die Kurzlinks
in kaspa-pulse. Dieses Skript schreibt sie (WEITERLEITUNGEN), sie stehen
nicht in der Sitemap, und keine Seite verlinkt sie. Der Seitenstempel und
der DAY-N-Lauf, die diese Seiten frueher beschrieben, sind stillgelegt.
In data/ schreibt dieses Skript nichts.

EINSTELLUNGEN AUS DER UMGEBUNG
  KONTAKT_MAIL    Empfaenger fuer Kontakt und mailto-Rueckfall
                  (Standard hello@pulsehawk.io)
  BREVO_FORM_URL  Action-URL des Brevo-Formulars. Leer heisst: das Formular
                  schickt per mailto. Die URL ist kein Geheimnis, sie steht
                  danach ohnehin im HTML. Schluessel gehoeren nie hierher.

SONNTAG 18.10.2026, ZCASH
  ZCASH_OFFEN auf True, dann ist /zcash-nu7 indexiert, in Sitemap und
  Leiste, und SAMPLE_URL zeigt auf den Musterbericht. Die Downloads
  erscheinen, sobald die Dateien unter reports/ liegen.

    python3 scripts/b2b_pages.py            # bauen und pruefen
    python3 scripts/b2b_pages.py --check    # nur pruefen
    python3 scripts/b2b_pages.py --og DIR   # og-vorlagen nach DIR
"""

import datetime
import html
import hashlib
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SITE = "https://pulsehawk.io"

KONTAKT_MAIL = os.environ.get("KONTAKT_MAIL", "").strip() or "hello@pulsehawk.io"
# Brevo-Formular "PulseHawk contact", Liste PulseHawk Leads (#17), ohne
# Double-Opt-in (Ben, 17.10.2026). Die Action-URL ist kein Geheimnis, sie
# steht ohnehin im HTML. Aus der Umgebung ueberschreibbar, leer heisst mailto.
BREVO_FORM_URL_STANDARD = ("https://f926321f.sibforms.com/serve/MUIFAI2n0BTv1Y0_sa6l9ABLD6Y1dsCFy3mVr"
                           "IG6it6dG89b7R1QbENQtPLV1j5zwZa-zaKNhZi1nqHeLl_nC_FvellYmKM4RklEV1XtOLrN48X"
                           "bnZxFrXUhsv9zxPutHnBtu3sJfDYZnDbxdJjJMgrpNR-P32bYQrf6xGZbkVf3Ja8jNJQgGKj25"
                           "csrXcVwNA1Lhv1rfZTpzEd52Q==")
BREVO_FORM_URL = os.environ.get("BREVO_FORM_URL", BREVO_FORM_URL_STANDARD).strip()

ZCASH_OFFEN = True             # seit 18.10.2026, Endzahlen von Ben
ZCASH_PDF = "reports/zcash-nu7-sample-report.pdf"
# seit #29 (20.10.2026): die CSV liegt unter data/, byte-gleich mit
# kaspa-pulse messung/zcash-nu7, Commit e08fdd3. keine zweite unter reports/.
ZCASH_CSV = "data/zcash-nu7/zcash-nu7-testnet-intervals-2026-10-18.csv"
ZCASH_CSV_SHA256 = "c1cda3d79a470f5a8e508ebb8ba633dd4f3499eec79b5ecbba96b446dea603b6"
# bis Sonntag zeigt "See a sample report" auf den Aufbau eines Berichts
# "See a sample report" fuehrt auf den neuesten report aus data/reports.json
# (Ben, 11.11.2026), nicht mehr auf die fallseite
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datiert  # noqa: E402
SAMPLE_URL = datiert.aufmacher_report()["path"]  # ohne follow-ups (Ben 2.12.2026)

STAND = "2026-10-16"          # stand der texte, fuer dateModified und sitemap
METHODE = "Method version 1, 16 October 2026"

MONATE = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def lang(iso):
    d = datetime.date.fromisoformat(iso)
    return "%d %s %d" % (d.day, MONATE[d.month - 1], d.year)


# --- keine preise oeffentlich (Ben, 5.11.2026) ------------------------------
# Preise nennen wir nur noch im Angebot nach einem Gespraech. An der Stelle der
# Preise steht ein Satz mit Link auf /contact. Seit 19.12.2026 fragt das
# Formular auf /contact auch nicht mehr nach einem Budget (Ben).
ANGEBOT_SATZ = "Scoped per network and window."
PREIS_FREI_STAND = "2026-11-05"
UPGRADE_V2_STAND = "2026-11-10"
STARTSEITE_V3_STAND = "2026-11-11"   # startseite in zwei schichten, navigation, /reports/ (Ben, 11.11.2026)
# 80-%- und 95-%-baender fuer alle kuenftigen prognosen, von Ben am 9.11.2026
# bestaetigt. Mit False verspricht die seite nur ein datiertes band.
BAENDER_80_95_BESTAETIGT = True   # /upgrade-monitoring und /upgrades nach strategie v2 (Ben, 9.11.2026)


def betrag(n):
    return "{:,}".format(n)


# --- seiten --------------------------------------------------------------
# datei, pfad (kanonisch), title, description, h1, leiste-name
# reihenfolge nach Ben, 11.11.2026. TPS verification und launch measurement
# stehen unter upgrade readiness und in der leistungsliste der startseite,
# die zcash-fallseite unter /reports/.
NAV = [
    ("/upgrade-monitoring", "Upgrade readiness"),
    ("/reports/", "Reports"),
    ("/track-record", "Track record"),
    ("/upgrades", "Calendar"),
    ("/method", "Method"),
    ("/independence", "Independence"),
]

ORG_ID = SITE + "/#org"
ORG = {
    "@type": "Organization",
    "@id": ORG_ID,
    "name": "PulseHawk",
    "url": SITE + "/",
    "logo": SITE + "/hawk.png",
    "email": KONTAKT_MAIL,
    "description": ("PulseHawk is an independent measurement brand. It measures "
                    "how Bitcoin Cash and Zcash behave under load, with its own nodes "
                    "or header clients, an open method, dated numbers and raw data."),
    "parentOrganization": {
        "@type": "Organization",
        "name": "Vizora Digital UG (haftungsbeschränkt)",
        "address": {"@type": "PostalAddress", "streetAddress": "Marc-Chagall-Straße 54",
                    "postalCode": "40477", "addressLocality": "Düsseldorf",
                    "addressCountry": "DE"},
    },
    "sameAs": ["https://x.com/pulsehawkio"],
}

E = html.escape


def a(href, text, cls=""):
    extern = href.startswith("http")
    rel = ' rel="noopener"' if extern else ""
    c = ' class="%s"' % cls if cls else ""
    return '<a href="%s"%s%s>%s</a>' % (E(href, quote=True), c, rel, text)


def sample_button():
    return ('<p class="cta">%s</p>'
            % a(SAMPLE_URL, "See a sample report",
                "btn"))


def contact_button(text="Request a measurement"):
    return a("/contact", text, "btn ghost")


def faq_html(faqs):
    teile = []
    for q, ans in faqs:
        teile.append('<details><summary><h3>%s</h3></summary><p>%s</p></details>' % (q, ans))
    return '<section class="faq"><h2>Questions we get asked</h2>%s</section>' % "".join(teile)


def strip_tags(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def faq_schema(faqs):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": strip_tags(q),
         "acceptedAnswer": {"@type": "Answer", "text": strip_tags(ans)}}
        for q, ans in faqs]}


def box(best, nicht):
    li = lambda xs: "".join("<li>%s</li>" % x for x in xs)
    return ('<div class="fit"><div><h3>Best for</h3><ul>%s</ul></div>'
            '<div><h3>Not for</h3><ul>%s</ul></div></div>' % (li(best), li(nicht)))


def schritte(xs):
    return '<ol class="steps">%s</ol>' % "".join(
        "<li><b>%s</b> %s</li>" % (t, d) for t, d in xs)


def angebot_html():
    """an der stelle der preise, mit link auf /contact (Ben, 5.11.2026)."""
    return '<p class="quote">%s %s.</p>' % (ANGEBOT_SATZ, a("/contact", "Ask for a quote"))


def service_schema(name, pfad, desc):
    """ohne Offer, price und priceCurrency (Ben, 5.11.2026)."""
    return {"@type": "Service", "name": name, "serviceType": name,
            "url": SITE + pfad, "description": desc, "provider": {"@id": ORG_ID},
            "areaServed": "Worldwide"}


# Uhrzeit und Zeitzone fuer datePublished und dateModified im Schema, sonst meldet
# Googles Rich Results Test "ungueltiger Datum/Uhrzeit-Wert" und "Zeitzone fehlt"
# (Ben, 2.11.2026). Die Uhrzeit ist fest, das Datum bleibt der Text- oder Datenstand.
SCHEMA_UHRZEIT = "T06:00:00+00:00"


def schema_zeit(datum):
    """'2026-10-28' -> '2026-10-28T06:00:00+00:00'."""
    datetime.date.fromisoformat(datum)
    return datum + SCHEMA_UHRZEIT


def article_schema(seite, published, modified):
    d = {"@type": "Article", "headline": seite["h1"], "description": seite["desc"],
         "url": SITE + seite["pfad"], "datePublished": schema_zeit(published),
         "dateModified": schema_zeit(modified), "inLanguage": "en",
         "author": {"@id": ORG_ID}, "publisher": {"@id": ORG_ID},
         "image": SITE + "/og/%s.png" % seite["og"]}
    # berichtsseiten tragen die lizenz auch im artikel (Ben, 11.12.2026)
    if seite.get("vier"):
        d["license"] = "https://creativecommons.org/licenses/by/4.0/"
    return d


# --- vier felder auf jeder berichtsseite (Ben, 11.12.2026) -----------------
# Published, Cite as, Licence und Next count direkt unter dem Lead. Die Seite
# gibt seite["vier"] = {titel, kennung, stichtag}; die Daten fuer Published
# kommen aus ihrem ARTICLE-Schema, Next count aus data/next-count.json.
# Ein Eintrag geht erst online, wenn Ben ihn bestaetigt hat ("bestaetigt" mit
# Datum). PH_VORSCHLAG=1 baut die Vorschlaege fuer die Vorschau trotzdem.

def seite_titel(pfad):
    """(titel, datum) einer veroeffentlichten berichtsseite, aus den daten."""
    for r in datiert.lade(datiert.REPORTS)["reports"]:
        if r["path"] == pfad:
            return "%s, %s" % (r["title"], r["id"]), r["published"]
    for w in wochen_liste():
        if w["pfad"] == pfad:
            return w["titel"], w["published"]
    raise SystemExit("next count zeigt auf %s, keine veroeffentlichte berichtsseite" % pfad)


def naechste_eintrag(pfad):
    import report_waechter as rw
    alle_ = rw.lies_naechste()
    e = alle_.get(pfad)
    if e is None:
        raise SystemExit("next count fuer %s fehlt in data/next-count.json" % pfad)
    fehler = rw.pruefe_naechste_eintrag(pfad, e)
    if fehler:
        raise SystemExit("; ".join(fehler))
    if not e.get("bestaetigt") and os.environ.get("PH_VORSCHLAG") != "1":
        raise SystemExit("next count fuer %s ist nicht von Ben bestaetigt (data/next-count.json, "
                         "bestaetigt)" % pfad)
    return e


def artikel_daten(seite):
    for s in seite["schema"]:
        if isinstance(s, str) and s.startswith("ARTICLE:"):
            _, pub, mod = s.split(":")
            return pub, mod
    raise SystemExit("%s hat vier felder, aber kein ARTICLE-schema" % seite["datei"])


def vier_felder(seite):
    import report_waechter as rw
    v = seite["vier"]
    pub, mod = artikel_daten(seite)
    e = v.get("naechste") or naechste_eintrag(seite["pfad"])
    zeile = rw.zitier_zeile(pub[:4], v["titel"], v.get("kennung"), v.get("stichtag"), seite["pfad"])
    return rw.vier_felder_html(pub, mod, zeile, rw.naechste_html(e, seite_titel))


def stichtag(*zeiten):
    """das spaeteste datum aus iso-zeiten oder daten, als JJJJ-MM-TT."""
    return max(str(z)[:10] for z in zeiten if z)


# --- kalender ------------------------------------------------------------

# --- zitate, "who cites our numbers?" (Ben, 23.10.2026) --------------------
# Fremde, oeffentliche Zitate unserer Zaehlungen aus data/citations.json. Die
# Liste waechst ohne Code: Eintrag ergaenzen, b2b_pages.py laufen lassen.
# Nur Text, keine Logos fremder Konten, kein Lob ueber uns ergaenzen.
ZITAT_FELDER = ("date", "source_name", "source_handle", "url", "network",
                "what_they_used", "quote", "our_page", "type", "tagged")
ZITAT_SATZ = ("Other teams use our counts in their own work. We list each public "
              "citation with its date.")
# type bestimmt den Linktext der Karte (Ergaenzung Ben, 23.10.2026)
ZITAT_TYPEN = {"article": "Read their article", "forum": "Read their forum post",
               "video": "Watch their video", "podcast": "Hear their podcast",
               "post": "Read their post"}
# Zaehler ueber dem Abschnitt erst ab so vielen Eintraegen (Ben, 23.10.2026)
ZITAT_ZAEHLER_AB = 3


def lies_zitate():
    """eintraege, neueste zuerst. bricht laut ab, wenn ein eintrag nicht passt,
    statt eine halbe karte zu bauen."""
    pfad = os.path.join(REPO, "data", "citations.json")
    if not os.path.exists(pfad):
        return []
    with open(pfad, encoding="utf-8") as fh:
        eintraege = json.load(fh)["entries"]
    for e in eintraege:
        fehlt = [k for k in ZITAT_FELDER if k not in e]
        if fehlt:
            raise SystemExit("citations.json, eintrag %r ohne %s" % (e.get("source_name"), fehlt))
        datetime.date.fromisoformat(e["date"])            # wirft bei falschem datum
        if not e["url"].startswith("https://"):
            raise SystemExit("citations.json, url ohne https bei %r" % e["source_name"])
        if len(e["quote"].split()) > 8:
            raise SystemExit("citations.json, zitat ueber 8 woerter bei %r" % e["source_name"])
        if e["our_page"] and not e["our_page"].startswith("/"):
            raise SystemExit("citations.json, our_page muss eine eigene seite sein (/...)")
        if e["type"] not in ZITAT_TYPEN:
            raise SystemExit("citations.json, type %r bei %r, erlaubt %s"
                             % (e["type"], e["source_name"], ", ".join(ZITAT_TYPEN)))
        if not isinstance(e["tagged"], bool):
            raise SystemExit("citations.json, tagged muss true oder false sein bei %r" % e["source_name"])
    return sorted(eintraege, key=lambda e: e["date"], reverse=True)


def zitat_karte(e):
    # fremde links in einem neuen tab
    links = [a(e["url"], ZITAT_TYPEN[e["type"]]).replace(' rel="noopener"',
                                                        ' target="_blank" rel="noopener"')]
    if e["our_page"]:
        links.append(a(e["our_page"], "Our measurement"))
    # what_they_used beginnt mit einem verb ("used ...", "linked ..."), die
    # karte setzt "They" davor
    satz = e["what_they_used"].strip().rstrip(".")
    # ohne handle (etwa ein forum) steht nur das netzwerk in der zeile
    herkunft = " · ".join(E(x) for x in (e["source_handle"], e["network"]) if x)
    # nur vorhandene klassen, damit die css der uebrigen seiten gleich bleibt
    return ('<div class="card"><span class="ct">%s, %s</span>'
            '<span class="src">%s</span>'
            '<span class="cd">They %s.<br><i>\u201c%s\u201d</i></span>'
            '<span class="cp">%s</span></div>'
            % (E(e["source_name"]), lang(e["date"]), herkunft,
               E(satz), E(e["quote"]), " · ".join(links)))


def zitat_abschnitt(eintraege, hoechstens=None, sid=""):
    if not eintraege:
        return ""
    zeige = eintraege[:hoechstens] if hoechstens else eintraege
    mehr = ""
    if hoechstens and len(eintraege) > hoechstens:
        mehr = '<p class="note">%s</p>' % a("/independence#cited-by", "All %d citations" % len(eintraege))
    # zaehler ueber der ueberschrift, erst ab ZITAT_ZAEHLER_AB eintraegen;
    # "since" ist der monat des aeltesten eintrags
    zaehler = ""
    if len(eintraege) >= ZITAT_ZAEHLER_AB:
        erster = datetime.date.fromisoformat(min(x["date"] for x in eintraege))
        zaehler = '<p class="kick">Cited %d times since %s %d</p>\n' % (
            len(eintraege), MONATE[erster.month - 1], erster.year)
    return ('<section%s>%s<h2>Who cites our numbers?</h2>\n<p>%s</p>\n<div class="cards">%s</div>\n%s</section>'
            % (' id="%s"' % sid if sid else "", zaehler, ZITAT_SATZ,
               "".join(zitat_karte(x) for x in zeige), mehr))


# --- "how to cite" (Ergaenzung Ben, 23.10.2026) ----------------------------
# Ein fertiger Zitiersatz unter der Hauptzahl jeder Messseite, mit Knopf
# "copy". Der Satz zeigt auf einen festen Anker an der Zahl. "counted" nur
# fuer eigene Zaehlungen (Textregel), die Methodenseite sagt "published".
# Kuenftige Fallseiten rufen zitier_kasten() genauso auf.
ZITIER_EINLADUNG = "Using our numbers? Tag @pulsehawkio and we add you to %s."


def zitier_satz(name, datum, ziel, verb="counted"):
    """ziel ist pfad mit anker, etwa "/zcash-nu7#mean"."""
    return "PulseHawk (@pulsehawkio), %s, %s %s, pulsehawk.io%s" % (name, verb, lang(datum), ziel)


def zitier_kasten(kid, name, datum, ziel, verb="counted", csv=""):
    """kid ist eine auf der seite eindeutige id, csv ein fertiger satz mit link."""
    return ('<div class="cite"><p class="ch">How to cite</p>'
            '<div class="cr"><code id="%s">%s</code>'
            '<button type="button" class="cb" data-copy="%s">copy</button>'
            '<span class="vh" aria-live="polite"></span></div>%s'
            '<p class="small">%s</p></div>'
            % (kid, E(zitier_satz(name, datum, ziel, verb)), kid,
               '<p class="small">%s</p>' % csv if csv else "",
               ZITIER_EINLADUNG % a("/independence#cited-by", "the list")))


def lies_upgrades():
    pfad = os.path.join(REPO, "data", "upgrades.json")
    with open(pfad, encoding="utf-8") as fh:
        d = json.load(fh)
    # nur eintraege mit quelle, regel vom 16.10.2026
    return d, [e for e in d["entries"] if str(e.get("source", "")).startswith("https://")]


# Termin vorbei, aber keine offizielle Bestaetigung (Ben, 17.11.2026). Bestaetigt
# ist ein Upgrade erst, wenn data/upgrades.json es mit Quelle auf activated
# setzt. Bis dahin bleibt das Datum stehen, der Status zeigt das Warten.
WARTET = "awaiting confirmation"


KALENDER_KETTEN = ("Bitcoin Cash", "Zcash")   # Ben, 20.12.2026: PulseHawk misst nur diese beiden


def upgrade_stand(e, heute=None):
    """(status, notiz) fuer die Kalenderzeile. Ein Eintrag mit Status scheduled
    und einem Datum vor heute ist awaiting confirmation, mit Notiz. Am Tag
    selbst bleibt er scheduled, die Uhrzeit steht ja noch aus."""
    heute = heute or datiert.heute().isoformat()
    if e.get("status") == "scheduled" and e.get("date") and e["date"] < heute:
        wer = e.get("confirmer") or e["chain"]
        return WARTET, "The scheduled time has passed. %s has not confirmed the activation yet." % wer
    return e["status"], None


def kalender_tabelle(eintraege, heute=None):
    def datum(e):
        if e.get("date"):
            # date_estimate, das datum ist geschaetzt (etwa aus der hoehe), die
            # hoehe steht dann dahinter (Ben, 26.10.2026)
            t = '<time datetime="%s">%s</time>' % (e["date"], lang(e["date"]))
            if e.get("time_note"):
                t += ", %s" % E(e["time_note"])
            if e.get("date_estimate"):
                t = "around " + t
                if e.get("height"):
                    t += ", block %s" % betrag(e["height"])
            return t
        # ohne datum, aber mit hoehe: die hoehe ist der termin, den das
        # projekt selbst nennt
        if e.get("height"):
            return "block %s" % betrag(e["height"])
        return "not set"

    def sortkey(e):
        return (e.get("date") or "9999-99-99", e["chain"], e["network"])

    zeilen = []
    for e in sorted(eintraege, key=sortkey):
        status, notiz = upgrade_stand(e, heute)
        if notiz:
            status = '%s<span class="small"><br>%s</span>' % (E(status), E(notiz))
        else:
            status = E(status)
        fall = a(e["case"], E(e.get("case_title") or "case page")) if e.get("case") and (
            ZCASH_OFFEN or "zcash" not in e["case"]) else ""
        # weitere belege, etwa der track record (Ben, 9.11.2026)
        for href, text in e.get("links") or []:
            fall += (", " if fall else "") + a(href, E(text))
        zeilen.append(
            '<tr id="%s"><td class="c">%s</td><td>%s</td><td>%s</td><td>%s</td>'
            '<td>%s</td><td>%s</td><td>%s%s</td></tr>'
            % (E(e["id"]), E(e["chain"]), E(e["event"]), E(e["network"]), datum(e),
               status, a(e["source"], E(e.get("source_title") or "source")),
               "yes" if e.get("measured_by_us") else "no",
               (", " + fall) if fall else ""))
    return ('<div class="tablewrap"><table><thead><tr><th scope="col">Chain</th>'
            '<th scope="col">Event</th><th scope="col">Network</th><th scope="col">Date</th>'
            '<th scope="col">Status</th><th scope="col">Source</th>'
            '<th scope="col">Measured by us</th></tr></thead><tbody>%s</tbody></table></div>'
            % "".join(zeilen))


# --- die seiten ----------------------------------------------------------

# Bitcoin Cash Tempnet (Ben, 22.10.2026). Die Zahlen stammen aus der eigenen
# Zaehlung, kaspa-pulse messung/bch-tempnet, data/bch/tempnet-2026-10-21.json
# (Stand 0712804): bloecke 7572, median 43.0 s, erwartet 41.6 s, erster Block
# 2026-10-15 12:56:56 UTC, Stichtag 2026-10-21 10:00 UTC. Die Startseite baut
# nicht aus diesen Daten, deshalb stehen sie hier mit Quelle.
BCH_FALL = "cases/bitcoin-cash.html"


# --- startseite nach dem design-skill (Ben, 26.10.2026) ---------------------
# Richtung "One motif" aus .claude/skills/design-taste-frontend. Das Motiv
# ist ein Blockabstand als senkrechter Balken, genommen aus unserer eigenen
# Zcash-Zaehlung (CSV im Repo). Marke bleibt: Farben, Schriften, Falke. Die
# CSS und das Skript gelten nur fuer die Startseite (Klasse "home" am body),
# die uebrigen Seiten bleiben, wie sie sind.

PULS_FENSTER = 288      # bloecke im hero, um die laengste luecke der zaehlung


def puls_daten():
    """fenster aus der zcash-csv um die laengste luecke. liefert dict mit
    hoehe des ersten blocks, zeitstempeln und abstaenden."""
    import csv
    pfad = os.path.join(REPO, ZCASH_CSV)
    with open(pfad, encoding="utf-8") as fh:
        reihen = [(int(r["height"]), int(r["timestamp"]), int(r["interval_s"]))
                  for r in csv.DictReader(fh) if r["interval_s"]]
    i_max = max(range(len(reihen)), key=lambda i: reihen[i][2])
    start = max(0, i_max - PULS_FENSTER * 2 // 3)
    fenster = reihen[start:start + PULS_FENSTER]
    return {"bloecke": len(reihen) + 1, "fenster": fenster, "i_max": i_max - start}


def utc_text(ts):
    d = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)
    return "%s, %02d:%02d UTC" % (lang(d.date().isoformat()), d.hour, d.minute)


def puls_satz(h, iv, ts):
    return "Block %s, %d s after its parent by timestamp, %s." % (betrag(h), iv, utc_text(ts))


def puls_figur(m):
    """die echten abstaende des zcash-testnets als balken, wurzel-skala, mit
    regler. Seit 11.11.2026 in der datierten schicht, mit stand-zeile aus
    data/measurements.json."""
    d = puls_daten()
    f = d["fenster"]
    hoch = 300.0
    groesst = max(iv for _, _, iv in f)

    def y(iv):
        return hoch - (iv / groesst) ** 0.5 * (hoch - 8)

    pfad = "".join("M%d %.1fV300h3V%.1fZ" % (i * 4, y(iv), y(iv)) for i, (_, _, iv) in enumerate(f))
    h0, _, _ = f[0]
    hm, tsm, ivm = f[d["i_max"]]
    ziel = y(25)
    daten = json.dumps([[iv, ts] for _, ts, iv in f], separators=(",", ":"))
    return ("""<figure class="puls" data-ui>
<h2 class="ph">Zcash testnet, block by block</h2>
<svg viewBox="0 0 %(w)d 300" preserveAspectRatio="none" role="img" aria-labelledby="puls-cap">
<path class="pz" d="M0 %(ziel).1fH%(w)d"/><path class="pb" d="%(pfad)s"/>
<rect class="pm" x="0" y="0" width="3" height="300" style="transform:translateX(%(xm)dpx)"/></svg>
<div class="pa"><span>Bar height, seconds since the block before</span><span>Dashed line, 25 s target</span></div>
<label class="pr" for="puls-r">Pick a block in the trace</label>
<input id="puls-r" type="range" min="0" max="%(n)d" value="%(im)d" aria-describedby="puls-o">
<output id="puls-o" for="puls-r">%(satz)s</output>
<figcaption id="puls-cap">Zcash testnet after NU7, %(anz)d consecutive blocks from %(h0)s, measured by us. The tallest bar is the longest gap of our whole count of %(bl)s blocks, %(ivm)d s at block %(hm)s on %(dm)s. The line marks the 25 s target.</figcaption>
%(stand)s
<script type="application/json" id="puls-d">{"h0":%(h0j)d,"d":%(daten)s}</script>
</figure>""" % {"w": len(f) * 4, "ziel": ziel, "pfad": pfad, "xm": d["i_max"] * 4, "n": len(f) - 1,
                  "im": d["i_max"], "satz": E(puls_satz(hm, ivm, tsm)), "anz": len(f), "h0": betrag(h0),
                  "bl": betrag(d["bloecke"]), "ivm": ivm, "hm": betrag(hm),
                  "dm": lang(datetime.datetime.fromtimestamp(tsm, datetime.timezone.utc).date().isoformat()),
                  "h0j": h0, "daten": daten,
                  "stand": datiert.stand("counted", m["window"], m["published"]).replace('class="dstand"', 'class="dstand dz"')})


def zitat_zeilen(eintraege, hoechstens=3):
    """startseite, zitate als zeilen, das zitat in satzgroesse links."""
    if not eintraege:
        return ""
    zeige = eintraege[:hoechstens]
    zaehler = ""
    if len(eintraege) >= ZITAT_ZAEHLER_AB:
        erster = datetime.date.fromisoformat(min(x["date"] for x in eintraege))
        zaehler = '<p class="kick">Cited %d times since %s %d</p>\n' % (
            len(eintraege), MONATE[erster.month - 1], erster.year)
    zeilen = []
    for e in zeige:
        links = [a(e["url"], ZITAT_TYPEN[e["type"]]).replace(' rel="noopener"', ' target="_blank" rel="noopener"')]
        if e["our_page"]:
            links.append(a(e["our_page"], "Our measurement"))
        herkunft = " · ".join(E(x) for x in (e["source_handle"], e["network"]) if x)
        zeilen.append('<div class="zr"><blockquote><p>“%s”</p></blockquote><div class="zm">'
                      '<p><b>%s</b>, %s</p><p>%s</p><p>They %s.</p><p>%s</p></div></div>'
                      % (E(e["quote"]), E(e["source_name"]), lang(e["date"]), herkunft,
                         E(e["what_they_used"].strip().rstrip(".")), " · ".join(links)))
    mehr = ""
    if len(eintraege) > hoechstens:
        mehr = '<p>%s</p>' % a("/independence#cited-by", "All %d citations" % len(eintraege))
    # dazu ein satz mit link auf den track record (Ben, 4.11.2026)
    tr = ('<p class="small">How our own forecasts turned out, with every counted result, is on our %s.</p>'
          % a("/track-record", "track record"))
    return ('<section class="zit">%s<h2>Who cites our numbers?</h2>\n<p class="sub">%s</p>\n%s\n%s\n%s</section>'
            % (zaehler, ZITAT_SATZ, "\n".join(zeilen), mehr, tr))


def leistungen():
    # an der stelle der preise (Ben, 5.11.2026); die zeile ist selbst ein link
    # auf die leistung, der link auf /contact steht darunter
    reihen = [("/tps-verification", "TPS verification", "Claimed vs measured throughput, from our own measurement.", ANGEBOT_SATZ),
              ("/launch-measurement", "Launch measurement", "The first week after a testnet or mainnet launch, set against the week before.", ANGEBOT_SATZ),
              ("/upgrade-monitoring", "Upgrade readiness", "Version share, activation forecast, watch, report, network health and orphaned blocks.", ANGEBOT_SATZ)]
    return "\n".join('<a class="lr" href="%s"><h3 class="ln">%s</h3><span class="ld">%s</span><span class="lp">%s</span></a>'
                     % r for r in reihen)


# die karten der datierten schicht ausserhalb der startseite, etwa auf /reports/
HOME_CSS_DATIERT = """
.drep,.dkarte{background:var(--card);border-radius:12px;padding:clamp(18px,2.4vw,28px)}
.drep+.drep{margin-top:10px}.drep h3{margin:6px 0 10px}
.dkick{font:600 14px 'IBM Plex Sans',sans-serif;color:var(--teal);margin:0}
.dwert{font:800 clamp(26px,3vw,38px)/1 Archivo,sans-serif;letter-spacing:-.03em;color:var(--txt);margin:14px 0 6px}
.dstand{font:400 13px/1.5 var(--mono);color:var(--dim);margin:10px 0 0}
.dmeta{font-size:14px;color:var(--dim)}.dmeta code{word-break:break-all}
.dgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:16px}
.dkarte{display:flex;flex-direction:column;gap:8px;scroll-margin-top:16px}.dkarte p{margin:0}.dkarte h3{margin:0}
@media (max-width:700px){.dgrid{grid-template-columns:1fr}}
"""

HOME_CSS = """
.home{--xl:clamp(34px,7.4vw,112px);--l:clamp(30px,3.6vw,52px);--m:clamp(22px,2.1vw,30px);--s:15px}
.home .wrap{max-width:1312px;padding:0 clamp(20px,3vw,48px)}
.home header.top{border-bottom:0}.home nav.main a{font-size:var(--s)}
.home footer.foot{border-top:0;background:var(--card);margin-top:0}.home footer.foot .wrap{font-size:var(--s)}
.home main{padding:clamp(24px,4vw,56px) 0 0}
.home main>.wrap{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);column-gap:clamp(24px,4vw,64px)}
.home main>.wrap>*{grid-column:1/-1}
.home main>.wrap>.lead{grid-column:1}.home main>.wrap>.hero-acts{grid-column:2;align-self:end;justify-content:flex-end}
.home p,.home li{font-size:18px;color:var(--txt)}
.home h1{font-size:var(--xl);line-height:.98;letter-spacing:-.035em;max-width:none;text-wrap:balance}
.home .lead{font-size:20px;line-height:1.5;max-width:48ch;margin-top:clamp(20px,2.2vw,32px)}
.home h2{font-size:var(--l);line-height:1.04;letter-spacing:-.025em;margin:0 0 20px}
.home h3{font:800 var(--m)/1.15 Archivo,sans-serif;letter-spacing:-.02em;color:var(--txt);margin:0}
.home section{padding-top:clamp(88px,10vw,168px)}
.home .sub{color:var(--dim);max-width:52ch;margin-top:0}
.home .small,.home .fs{font-size:var(--s);color:var(--dim)}
.home a.btn,.home button{border-radius:0}
.home .btn{font-size:var(--s);padding:14px 22px;transition:transform .15s ease,background-color .15s ease,color .15s ease}
.home .btn:active{transform:scale(.97)}
.home .btn.ghost:hover{background:var(--teal);color:#06110E;filter:none}
.home .acts{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}.home .acts .btn{margin:0}
.puls{margin:clamp(36px,4vw,56px) 0 0;position:relative}
.puls .ph{font:600 var(--s) 'IBM Plex Sans',sans-serif;letter-spacing:0;color:var(--dim);margin:0 0 12px}
.puls svg{display:block;width:100%;height:clamp(160px,28vh,300px)}
.puls .pb{fill:var(--teal);transform-origin:50% 100%;animation:steigen .7s cubic-bezier(.2,.7,.2,1) both}
.puls .pz{stroke:var(--dim);stroke-width:1;stroke-dasharray:4 6;vector-effect:non-scaling-stroke;fill:none}
.puls .pm{fill:var(--txt);transition:transform .12s ease-out}
.puls .pa{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 24px;font-size:var(--s);color:var(--dim);margin-top:8px}
.puls .pr{display:block;font-size:var(--s);color:var(--dim);margin-top:20px}
.puls input{width:100%;height:44px;accent-color:var(--teal);margin:4px 0;cursor:pointer}
.puls output{display:block;font-size:18px;color:var(--txt);font-variant-numeric:tabular-nums;min-height:3.2em}
.puls figcaption{font-size:var(--s);color:var(--dim);margin-top:8px;max-width:80ch}
@keyframes steigen{from{transform:scaleY(.02)}to{transform:none}}
.lst{margin-top:12px}
.lr{display:grid;grid-template-columns:4fr 6fr 3fr;gap:8px 32px;align-items:baseline;text-decoration:none;color:var(--txt);padding:22px 20px;margin:0 -20px;transition:background-color .2s ease}
.lr+.lr{margin-top:6px}
.lr:hover,.lr:focus-visible{background:var(--card)}
.lr .ln{padding-left:18px;position:relative}
.lr .ln:before{content:"";position:absolute;left:0;bottom:.15em;width:6px;height:.8em;background:var(--teal)}
.ld{font-size:18px;color:var(--dim)}.lp{font-size:18px;text-align:right;font-variant-numeric:tabular-nums}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.tile{background:var(--card);padding:clamp(20px,2.4vw,32px);display:flex;flex-direction:column;gap:14px;scroll-margin-top:16px}
.tile.w2{grid-column:span 2}.tile.w4{grid-column:1/-1}.tile.acc{background:var(--teal)}
.tile.acc h2{color:#06110E;margin:0}.tile.acc p{color:#06110E}
.tile .big{font:800 var(--l)/1 Archivo,sans-serif;letter-spacing:-.03em;color:var(--txt);margin-top:4px}
.tile .big+.small{margin-top:-8px}
.tile p{margin:0}
.frag{background:var(--bg);border:1px solid var(--line);padding:18px 20px;min-height:200px;font-variant-numeric:tabular-nums}
.ft{min-width:0;font-size:15px}.ft th,.ft td{padding:7px 8px;color:var(--txt);text-align:right;font:inherit;text-transform:none;letter-spacing:0}
.ft th[scope=row],.ft thead th:first-child{text-align:left;color:var(--dim)}.ft thead th{color:var(--dim);border-bottom:1px solid var(--line)}
.ft td{border-bottom:1px solid var(--line)}.ft tr:last-child td,.ft tr:last-child th{border-bottom:0}
.frag .fh{font-size:15px;color:var(--dim)}
.fb{display:grid;grid-template-columns:5.5em 1fr 3.5em;gap:10px;align-items:center;margin-top:14px;font-size:15px}
.fbb{display:block;height:28px;background:var(--teal)}.fbb.e{background:var(--dim)}.fbv{text-align:right}
.frag pre{margin:0;overflow:hidden}.frag code{font:400 14px/1.6 var(--mono);color:var(--txt)}
.home .cite{background:var(--bg);border:0;margin-top:0;max-width:none}
.home .cite .ch{text-transform:none;letter-spacing:0;font:600 var(--s) 'IBM Plex Sans',sans-serif;color:var(--txt)}
.home .cite .cb{font:600 var(--s) 'IBM Plex Sans',sans-serif;border-radius:0;min-height:40px}
.home .cite code{font-size:var(--s)}.home .cite .small{font-size:var(--s)}
.zit .zr{display:grid;grid-template-columns:7fr 5fr;gap:16px 48px;padding:32px 0}
.zit .zr+.zr{padding-top:8px}
.zit blockquote p{font:800 var(--m)/1.15 Archivo,sans-serif;letter-spacing:-.02em;color:var(--txt);margin:0;max-width:24ch}
.zit .zm p{margin:0 0 6px;font-size:var(--s);color:var(--dim)}.zit .zm p:first-child{color:var(--txt)}
.home .kick{font:600 18px 'IBM Plex Sans',sans-serif;color:var(--teal);margin:0 0 10px}
.panel{background:var(--card);display:grid;grid-template-columns:5fr 6fr;gap:clamp(24px,4vw,64px);padding:clamp(24px,4vw,56px);align-items:start}
.panel h2{margin-top:0}
.stmt{display:grid;grid-template-columns:6fr 6fr;gap:24px clamp(24px,4vw,64px);align-items:start}
.stmt .gross{font:800 var(--m)/1.2 Archivo,sans-serif;letter-spacing:-.02em;color:var(--txt);margin-top:0;max-width:24ch}
.ende{display:grid;grid-template-columns:7fr 5fr;gap:24px clamp(24px,4vw,64px);align-items:end;padding-bottom:clamp(88px,10vw,168px)}
.ende h2{font-size:var(--xl);margin:0}
.mo .home main section>*,.mo .home .tile{opacity:0;transform:translateY(24px);transition:opacity .6s ease,transform .7s cubic-bezier(.2,.7,.2,1)}
.mo .home main section.in>*,.mo .home section.in .tile{opacity:1;transform:none}
.mo .home section.in>*:nth-child(2),.mo .home section.in .tile:nth-child(2){transition-delay:.07s}
.mo .home section.in>*:nth-child(3),.mo .home section.in .tile:nth-child(3){transition-delay:.14s}
.mo .home section.in>*:nth-child(4),.mo .home section.in .tile:nth-child(4){transition-delay:.21s}
.mo .home section.in>*:nth-child(n+5),.mo .home section.in .tile:nth-child(n+5){transition-delay:.28s}
.mo .home .tiles{opacity:1!important;transform:none!important}
.datiert{border-top:1px solid var(--line);margin-top:clamp(88px,10vw,168px)}
.datiert>section:first-child{padding-top:clamp(48px,6vw,96px)}
.drep,.dkarte,.dprog .dz{background:var(--card);padding:clamp(20px,2.4vw,32px)}
.drep h3{margin:6px 0 10px}.drep h3 a{color:var(--txt);text-decoration-color:var(--teal)}
.dkick{font:600 var(--s) 'IBM Plex Sans',sans-serif;color:var(--teal);margin:0}
.dwert{font:800 var(--l)/1 Archivo,sans-serif;letter-spacing:-.03em;color:var(--txt);margin:14px 0 6px}
.dstand{font:400 13.5px/1.5 var(--mono);color:var(--dim);margin:10px 0 0}
.home .dstand{font-size:13.5px;color:var(--dim)}
.dmeta{font-size:var(--s);color:var(--dim)}.home .dmeta{font-size:var(--s);color:var(--dim)}
.dmeta code{word-break:break-all}
.dgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:20px}
.dkarte{display:flex;flex-direction:column;gap:8px;scroll-margin-top:16px}.dkarte p{margin:0}
.dprog .dz{margin-top:16px}
.gebaut{font:400 13.5px var(--mono);color:var(--dim);margin:0 0 24px}.home .gebaut{font-size:13.5px;color:var(--dim)}
@media (prefers-reduced-motion:reduce){.puls .pb{animation:none}.home *{transition:none!important}}
@media (max-width:900px){.home main>.wrap{grid-template-columns:1fr}.home main>.wrap>.hero-acts{grid-column:1;justify-content:flex-start}
.tiles{grid-template-columns:1fr 1fr}.lr{grid-template-columns:1fr;gap:6px}.lp{text-align:left}
.panel,.stmt,.ende,.zit .zr{grid-template-columns:1fr}}
@media (max-width:700px){.dgrid{grid-template-columns:1fr}}
@media (max-width:600px){.tiles{grid-template-columns:1fr}.tile.w2{grid-column:auto}.home p,.home li{font-size:17px}
.home header.top .wrap{padding-top:10px;padding-bottom:10px}}
"""

# regler im hero und die eintritte der abschnitte. ohne skript bleibt alles
# sichtbar und der regler zeigt die laengste luecke (vom server gesetzt).
HOME_JS = """
<script>
(function(){var r=document.getElementById('puls-r'),o=document.getElementById('puls-o'),m=document.querySelector('.puls .pm'),j=document.getElementById('puls-d');
if(r&&o&&m&&j){var D=JSON.parse(j.textContent),M=['January','February','March','April','May','June','July','August','September','October','November','December'];
var z=function(n){return String(n).replace(/\\B(?=(\\d{3})+(?!\\d))/g,',')},p=function(n){return n<10?'0'+n:n};
var s=function(){var i=+r.value,e=D.d[i],t=new Date(e[1]*1000),x='Block '+z(D.h0+i)+', '+e[0]+' s after its parent by timestamp, '+t.getUTCDate()+' '+M[t.getUTCMonth()]+' '+t.getUTCFullYear()+', '+p(t.getUTCHours())+':'+p(t.getUTCMinutes())+' UTC.';
o.textContent=x;r.setAttribute('aria-valuetext',x);m.style.transform='translateX('+(i*4)+'px)';};r.addEventListener('input',s);}
var d=document.documentElement;if(location.hash||!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{rootMargin:'0px 0px -8% 0px'});
var ss=document.querySelectorAll('.home main section');d.classList.add('mo');for(var k=0;k<ss.length;k++)io.observe(ss[k]);})();
</script>"""


# --- zcash nu7 mainnet (Ben, 27.10.2026, SEO /zcash-nu7) --------------------
# Prognose und ab der Aktivierung die ersten gezaehlten Zahlen kommen aus dem
# juengsten Mainnet-Stand, gekuerzt nach data/zcash-nu7/mainnet-stand.json
# (scripts/zcash_stand.py). Jede Zahl traegt Datum und counted, computed
# oder source.
ZCASH_TEXT_STAND = "2026-12-21"   # letzte aenderung am text der seite (FAQ zu NU7 in der vergangenheit, Ben 21.12.2026)
ZCASH_STAND_DATEI = "data/zcash-nu7/mainnet-stand.json"
ZEBRA_700 = "https://github.com/ZcashFoundation/zebra/releases/tag/v7.0.0"
ZIP_218 = "https://github.com/zcash/zips/blob/main/zips/zip-0218.md"
ZCASH_FACTS_CSS = """
.facts{background:var(--card);border-radius:12px;padding:clamp(18px,3vw,28px);margin-top:28px}
.facts h2{margin-top:0}
.facts dl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 28px;margin-top:6px}
.facts dt{font-size:14px;color:var(--dim)}
.facts dd{margin:2px 0 0}
.facts .fv{font:800 clamp(22px,2.6vw,30px)/1.15 Archivo,sans-serif;color:var(--txt);letter-spacing:-.3px}
.facts .fq{font-size:14px;color:var(--dim);margin-top:4px;max-width:46ch}
@media (max-width:640px){.facts dl{grid-template-columns:1fr}}
"""


# die vier felder als pflichtangabe auf /standard/upgrade-report/ (Ben, 11.12.2026),
# ausserhalb der versionierten spezifikation, die fassung v1-0 bleibt unveraendert.
# Datum = tag des merges, beim merge pruefen.
VIER_FELDER_STAND = "2026-12-11"
VIER_FELDER_STANDARD = """
<section id="record"><h2>Which four fields does every report page show?</h2>
<p>Directly under the lead, every report page shows the same block with four fields. They are required for every Upgrade Report, whichever version it follows, and for every page with a count of ours.</p>
<ul class="list">
<li><b>Published.</b> The date the page went up. A corrected page adds Updated with the date of the correction. Both match datePublished and dateModified in the structured data.</li>
<li><b>Cite as.</b> One line to copy, with PulseHawk and the year, the title, the report ID, the cut-off of the data and the short address of the page.</li>
<li><b>Licence.</b> Data from PulseHawk, licensed CC BY 4.0, with a link to the licence text. The structured data carries the same licence.</li>
<li><b>Next count.</b> The next date of the series. A date that depends on a block height is given with that height as an estimate. Without a plan the field says \u201cNo further count scheduled\u201d.</li>
</ul>
<p>The four fields change how a report is published, not how a value is computed, so the specification stays at version %s. Our checks stop the build of a page that misses a field. Added on %s.</p>
</section>
"""
FRAMEWORK_STAND = "2026-11-02"   # measurement framework, erste fassung (Ben, 2.11.2026)
KORREKTUREN = "data/corrections.json"
TRACK_RECORD = "data/track-record.json"
GLAUB_STAND = "2026-11-04"   # track record, corrections, about (Ben, 4.11.2026)
TR_STAND = "2026-11-16"      # track record, rubrik scheduled protocol events (Ben, 16.11.2026); vorher 9.11. TR-005 und TR-006
KORR_STAND = "2026-11-05"    # /corrections und /independence ohne "now" (Ben, 5.11.2026)
# gruender auf /about und als schema.org Person. Solange hier der platzhalter
# steht, fehlt der abschnitt, und der neubau warnt (Ben entscheidet, 4.11.2026).
# Name und portraet von Ben, 5.11.2026. Das bild ist die fuers web optimierte
# fassung (800 x 800 px, quadratisch, sonst unbearbeitet), das original liegt
# nicht im repo.
GRUENDER = "Benjamin Alkanli"
GRUENDER_BILD = "/assets/about/founder.jpg"
ABOUT_STAND = "2026-11-05"
DATENSCHUTZ_STAND = "2026-11-13"   # Cloudflare Web Analytics statt Plausible live mit #89 (Ben, 13.11.2026)
ABOUT_CSS = """
.founder{display:flex;align-items:center;gap:20px;flex-wrap:wrap;margin:14px 0 18px}
.founder img{width:200px;height:200px;border-radius:12px;display:block;object-fit:cover}
.founder .fname{font:800 22px/1.2 Archivo,sans-serif;color:var(--txt);margin:0 0 4px}
.founder p{margin:0}
"""
TR_STATUS = ("in band", "outside", "open")
TR_ARTEN = {"estimate": "Our forecast", "comparison": "Against a published value"}
RE_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")

TR_CSS = """
.trl{display:grid;gap:14px;margin:14px 0}
.tre{border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.tre h2{margin:0 0 8px;font-size:16px;line-height:1.35}
.tre dl{display:grid;grid-template-columns:minmax(120px,190px) 1fr;gap:6px 14px;margin:0}
.tre dt{color:var(--dim);font-size:14px}.tre dd{margin:0}
.st{display:inline-block;font:600 13px/1 var(--mono);padding:5px 9px;border-radius:99px;border:1px solid var(--line)}
.st.in-band{border-color:#3fb37f;color:#3fb37f}.st.outside{border-color:#e0a240;color:#e0a240}
@media (max-width:640px){.tre dl{grid-template-columns:1fr}.tre dt{margin-top:6px}}
"""


# --- upgrade-seiten mit festen stufen (Ben, 21.12.2026) ---------------------
# PulseHawk misst nur noch Bitcoin Cash und Zcash, die upgrade-seiten sind das
# herzstueck. Jede seite zeigt dieselben fuenf stufen. Eine stufe zeigt nur, was
# als datei im repo liegt; sonst steht sie offen, mit dem geplanten datum als
# estimate. Liegt das geplante datum zurueck und gibt es keine datei, steht da
# ausdruecklich "not counted yet", nie ein erfundener stand.
STUFEN = [("forecast", "Forecast"), ("activation", "Activation"), ("24h", "24 hours"),
          ("7d", "7 days"), ("30d", "30 days")]
STUFEN_CSS = TR_CSS + """
.stufen dd .offen{color:var(--dim)}
"""
# NU8: zaehlung der aktivierung, kopie der csv aus unserem zaehl-repo
# (ablage/2026-12-17-nu8-aktivierung, sha256 dort genannt). Verlinkt wird nur die
# datendatei in pulsehawk/methods, sobald sie dort liegt (Ben, 21.12.2026).
NU8_CSV = "data/zcash-nu8/nu8-activation-intervals-2026-12-17.csv"
NU8_CSV_SHA256 = "97420e69b69c01027670f63004b634a7a7c35d09e0584f8880987d129672eba4"
NU8_HOEHE = 3685000
NU8_ZIP = "https://github.com/zcash/zips/blob/main/zips/zip-0280.md"
NU8_METHODS_CSV = None   # adresse der datendatei in pulsehawk/methods, sobald sie dort liegt
NU8_STUFEN_STAND = "2026-12-24"   # tag des merges von PR 2, wie TE_UMZUG
BCH27_QUELLE = "https://gitlab.com/bitcoin-cash-node/bitcoin-cash-node/-/blob/v29.2.0/src/chainparams.cpp"
BCH27_STAND = "2026-12-24"


def stufe_offen(geplant, heute, art="around"):
    """offene stufe mit geplantem datum als estimate."""
    if geplant < heute:
        return '<span class="offen">Open, planned %s %s as an estimate, not counted yet.</span>' % (art, lang(geplant))
    return '<span class="offen">Open, planned %s %s, an estimate.</span>' % (art, lang(geplant))


def stufen_html(stufen, sid="stages", frage="Which stages have we counted?"):
    """stufen ist ein dict schluessel -> html. Fehlt eine stufe, bricht der bau ab."""
    fehlt = [k for k, _ in STUFEN if k not in stufen]
    if fehlt:
        raise SystemExit("upgrade-seite ohne stufe %s" % ", ".join(fehlt))
    return ('<section id="%s"><h2>%s</h2>\n<div class="tre stufen"><dl>%s</dl></div>\n'
            '<p class="small">Each stage shows only what is in a published file. A stage without a file is open, '
            'with its planned date as an estimate.</p>\n</section>\n'
            % (sid, frage, "".join("<dt>%s</dt><dd>%s</dd>" % (name, stufen[k]) for k, name in STUFEN)))


def nu8_zaehlung():
    """die zaehlung um die NU8-aktivierung aus der csv im repo."""
    import csv as csv_
    import hashlib as hl
    import statistics
    sys.path.insert(0, HERE)
    import unsicherheit
    pfad = os.path.join(REPO, NU8_CSV)
    with open(pfad, "rb") as fh:
        if hl.sha256(fh.read()).hexdigest() != NU8_CSV_SHA256:
            raise SystemExit("%s passt nicht zur sha256 der zaehlung" % NU8_CSV)
    with open(pfad, newline="") as fh:
        z = list(csv_.DictReader(fh))
    akt = next(r for r in z if int(r["height"]) == NU8_HOEHE)
    aus = {"zeit": datetime.datetime.fromtimestamp(int(akt["timestamp"]), datetime.timezone.utc)}
    for seite in ("davor", "danach"):
        w = [int(r["interval_s"]) for r in z if r["seite"] == seite]
        aus[seite] = {"n": len(w), "median": statistics.median(w), "ki": unsicherheit.perzentil_intervall(w, 0.5),
                      "max": max(w)}
    if aus["davor"]["n"] != 100 or aus["danach"]["n"] != 100:
        raise SystemExit("%s hat nicht je 100 abstaende vor und nach der aktivierung" % NU8_CSV)
    aus["ideal"] = 25 * math.log(2)
    return aus


# NU8 nach 24 stunden und 7 tagen (Ben, 24.12.2026): werte aus den json-dateien
# der zaehlung, kopien aus unserem zaehl-repo (ablage/2026-12-24-nu8-7-tage und
# -24-stunden, commits 4d278e48 und 13d0e103), rohdaten in den csv daneben.
# sha256 der csv wie in der erlaeuterung dort; aendert sich eine datei, bricht der bau ab.
NU8_STUFEN_DATEIEN = {
    "24h": ("data/zcash-nu8/2026-12-24-nu8-24-stunden.json",
            "45ed69918393845f0f06ad9f3915bbf00f373d6b52e0b2d326052798a5837b18",
            "data/zcash-nu8/2026-12-24-nu8-24-stunden-abstaende.csv",
            "8f1135753ed53e24b4b0a674260f893f482eaf1c46d7e49af40db9b181f6ed9b", 1),
    "7d": ("data/zcash-nu8/2026-12-24-nu8-7-tage.json",
           "0a574f3fa47eb783ec20c040e9f0120d0f0e480be5f22cd25041fcac3aa57413",
           "data/zcash-nu8/2026-12-24-nu8-7-tage-abstaende.csv",
           "365c609404fa264e6110b664c1309c3c38c1bc862a915936202c9e9aac97b0e5", 7),
}


def min_s(sek):
    """141 -> 2 min 21 s"""
    g = int(round(sek))
    return "%d min %d s" % (g // 60, g % 60) if g >= 60 else "%d s" % g


def nu8_stufe(schluessel):
    """eine gezaehlte stufe nach der NU8-aktivierung aus json und csv im repo.
    Gibt (satz, zahlen) zurueck: der satz steht in der stufe und oben im eigenen
    abschnitt, die zahlen folgen dort (abschnitte unter 250 woertern)."""
    import hashlib as hl
    js, js_sha, csv_, csv_sha, tage = NU8_STUFEN_DATEIEN[schluessel]
    for pfad, sha in ((js, js_sha), (csv_, csv_sha)):
        with open(os.path.join(REPO, pfad), "rb") as fh:
            if hl.sha256(fh.read()).hexdigest() != sha:
                raise SystemExit("%s passt nicht zur sha256 der zaehlung" % pfad)
    with open(os.path.join(REPO, js), encoding="utf-8") as fh:
        d = json.load(fh)
    if not (d.get("vollstaendig") and d.get("belegt")) or d.get("luecken") or d.get("tage", 7) != tage \
            or d["aktivierung"]["hoehe"] != NU8_HOEHE:
        raise SystemExit("%s ist nicht vollstaendig belegt oder passt nicht zur stufe" % js)
    nach, vor, soll = d["fenster_a_nach_nu8"], d["fenster_b_vor_nu8"], d["soll_gegen_ist_a"]
    if "miner" not in d["uhr"] or soll["ist_bloecke_counted"] != nach["bloecke"]:
        raise SystemExit("%s uhr oder soll gegen ist passt nicht" % js)
    zeit_ = lambda t: utc_zeit(datetime.datetime.strptime(t, "%Y-%m-%d %H:%M:%S"))
    w = lambda f: f["wartezeit"]["6_bestaetigungen"]["gezaehlt_s"]
    wn, wv = w(nach), w(vor)
    zeitraum = "seven days" if tage == 7 else "24 hours"
    g, gv = nach["gezaehlt"], vor["gezaehlt"]
    satz = ("In the first %s after NU8 a payment reached six confirmations in %s at the median, against %s in "
            "the %s before, counted." % (zeitraum, min_s(wn["0.5"]), min_s(wv["0.5"]), zeitraum))
    return satz, ("Blocks %s to %s, header times from %s to %s, as set by miners. "
            "The window holds %s blocks, counted, against %s for an ideal chain at %g s, computed. "
            "Mean interval %.2f s, median %g s, %.3f%% of intervals longer than 75 s, counted. "
            "Six confirmations took %s at the median, %s at 90%% and %s at 99%%, counted. "
            "The %s before had %s blocks, mean %.2f s, median %g s and %.3f%% of intervals longer than 75 s, "
            "with six confirmations at %s, %s and %s, counted."
            % (format(nach["bereich"]["von_hoehe"], ","), format(nach["bereich"]["bis_hoehe"], ","),
               zeit_(nach["bereich"]["von_utc"]).replace(" UTC", ""), zeit_(nach["bereich"]["bis_utc"]),
               format(nach["bloecke"], ","), format(int(soll["soll_bloecke_computed"]), ","), soll["zielzeit_s"],
               g["mittel_s"], g["median_s"], g["anteil_ueber_75s_prozent"],
               min_s(wn["0.5"]), min_s(wn["0.9"]), min_s(wn["0.99"]),
               zeitraum, format(vor["bloecke"], ","), gv["mittel_s"], gv["median_s"], gv["anteil_ueber_75s_prozent"],
               min_s(wv["0.5"]), min_s(wv["0.9"]), min_s(wv["0.99"])))


def utc_zeit(dt):
    return "%s, %s UTC" % (lang(dt.date().isoformat()), dt.strftime("%H:%M:%S"))


def _rot(datei, fehler):
    raise SystemExit("%s\n  %s" % (datei, "\n  ".join(fehler)))


def lies_track_record():
    """track record mit waechter (Ben, 4.11.2026). Jeder eintrag hat link und
    datum, kein "in band" oder "outside" ohne gezaehltes ergebnis mit fenster
    und n, kein ergebnis bei "open"."""
    with open(os.path.join(REPO, TRACK_RECORD), encoding="utf-8") as fh:
        eintraege = json.load(fh)["entries"]
    f = pruefe_track_record(eintraege)
    if f:
        _rot(TRACK_RECORD, f)
    return eintraege


def pruefe_track_record(eintraege):
    sys.path.insert(0, HERE)
    import report_waechter as rw
    f = []
    ids = set()
    for e in eintraege:
        i = e.get("id", "?")
        if i in ids:
            f.append("%s doppelt" % i)
        ids.add(i)
        if not str(e.get("url", "")).startswith("https://"):
            f.append("%s ohne link" % i)
        if not RE_ISO.match(str(e.get("published", ""))):
            f.append("%s ohne datum" % i)
        if e.get("art") not in TR_ARTEN:
            f.append("%s art %r" % (i, e.get("art")))
        if e.get("status") not in TR_STATUS:
            f.append("%s status %r" % (i, e.get("status")))
        for k in ("network", "subject", "where"):
            if not e.get(k):
                f.append("%s ohne %s" % (i, k))
        if not e.get("methods") or set(e["methods"]) - rw.VERFAHREN_ID:
            f.append("%s verfahren %r" % (i, e.get("methods")))
        r = e.get("result")
        if e.get("status") == "open":
            if r or e.get("deviation"):
                f.append("%s ist open und hat ein ergebnis" % i)
        else:
            if not r or not all(r.get(k) for k in ("value", "window", "n", "interval")):
                f.append("%s %s ohne gezaehltes ergebnis mit wert, fenster, n und intervall" % (i, e.get("status")))
            if not e.get("deviation"):
                f.append("%s ohne abweichung" % i)
        if e.get("art") == "comparison" and not (e.get("reference") or {}).get("value"):
            f.append("%s vergleich ohne veroeffentlichten wert" % i)
        if e.get("art") == "estimate":
            s = e.get("estimate") or {}
            if not all(s.get(k) for k in ("value", "band", "as_of")):
                f.append("%s schaetzung ohne wert, band und datum" % i)
            # upgrade-zeiten nur als hoehe plus schaetzung (Ben, 4.11.2026)
            if not re.search(r"block [\d,]+", e.get("subject", "")):
                f.append("%s schaetzung ohne blockhoehe" % i)
        # ein upgrade braucht die spezifikation im selben satz
        if re.search(r"upgrade|nu\d|hardfork|activation|chip|faster blocks", e.get("network", "") + e.get("subject", ""), re.I) \
                and not RE_SPEZ.search(e.get("network", "")):
            f.append("%s upgrade ohne spezifikationsnummer im netzwerk" % i)
    return f


RE_SPEZ = re.compile(r"\b(ZIP|CHIP|KIP|BIP|EIP|SIMD|BEP)[ -]?\d", re.I)


def tr_status(st):
    return '<span class="st %s">%s</span>' % (st.replace(" ", "-"), E(st.capitalize()))


def tr_eintrag(e):
    zeilen = [("Published", '%s, %s' % (lang(e["published"]), a(e["url"], E(e["where"]))))]
    zeilen.append(("Network", E(e["network"])))
    zeilen.append(("What", E(e["subject"][:1].upper() + e["subject"][1:])))
    if e["art"] == "estimate":
        s = e["estimate"]
        zeilen.append(("Our forecast", "%s, 90%% band %s to %s, as of %s"
                       % (E(s["value"]), *map(E, s["band"].split(" to ")), lang(s["as_of"]))))
    else:
        zeilen.append(("Published value", "%s, %s" % (E(e["reference"]["value"]), E(e["reference"]["what"]))))
    r = e.get("result")
    if r:
        if r["n"] == 1:
            # ein einzelner gezaehlter wert, etwa die kopfzeit eines blocks
            zeilen.append(("Result", "%s %s, %s, %s"
                           % (E(r["value"]), E(r["label"]), E(r["window"]), E(r["interval"]))))
        else:
            zeilen.append(("Result", "%s %s, 95%% interval %s, %s values, %s"
                           % (E(r["value"]), E(r["label"]), E(r["interval"]), betrag(r["n"]), E(r["window"]))))
        if e["art"] == "estimate":
            # aus sicht des blocks, in min und s (Ben, 9.11.2026)
            zeilen.append(("Deviation", E(abstand_text(e["deviation"])[:1].upper() + abstand_text(e["deviation"])[1:])))
        else:
            zeilen.append(("Deviation", E(e["deviation"].replace("-", "−"))))
    else:
        zeilen.append(("Result", "Not counted yet"))
    sc = datiert.interval_score(e) if e["art"] == "estimate" else None
    if sc is not None:
        zeilen.append(("Interval score", "%s, lower is better" % datiert.dauer_text(sc)))
    zeilen.append(("Methods", ", ".join(a("/method#" + m.lower(), m) for m in e["methods"])))
    zeilen.append(("Status", tr_status(e["status"])))
    # je eintrag eine h2, damit kein abschnitt ueber 250 woerter kommt (9.11.2026)
    return ('<div class="tre" id="%s"><h2>%s, %s</h2><dl>%s</dl></div>'
            % (e["id"].lower(), E(e["id"]), E(e["subject"]),
               "".join("<dt>%s</dt><dd>%s</dd>" % z for z in zeilen)))


TE_DATEI = "data/track-record-events.json"
# TE-001 ist vom tag des merges an nicht mehr auf der seite, genau dieser satz
# ohne link steht auf /track-record und /corrections (Ben, 21.12.2026).
# TE_UMZUG ist der tag des merges von PR 2; merged Ben an einem anderen tag,
# wird er vor dem merge angepasst.
TE_UMZUG = "2026-12-24"
TE_UMZUG_SATZ = ("TE-001 (Kaspa block reward step) was moved off this site on %s, because PulseHawk no longer "
                 "measures Kaspa. Its forecasts and result stay public in the history of this site's repository."
                 % lang(TE_UMZUG))
TE_STUFEN = {"14d": "14 days", "7d": "7 days", "2d": "2 days", "24h": "24 hours"}
TE_STATUS = ("in 80 % band", "in 95 % band", "outside")


def lies_te():
    """rubrik scheduled protocol events, eigene zaehlung (Ben, 16.11.2026)."""
    with open(os.path.join(REPO, TE_DATEI), encoding="utf-8") as fh:
        d = json.load(fh)
    f = []
    for e in d["entries"]:
        for k in ("id", "event", "network", "trigger_daa", "trigger", "source", "counted_as", "methods", "stages"):
            if not e.get(k):
                f.append("%s ohne %s" % (e.get("id", "?"), k))
        for c in e.get("note_commits") or []:
            if not re.fullmatch(r"[0-9a-f]{40}", c.get("sha") or "") or c.get("stufe") not in TE_STUFEN \
                    or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", c.get("utc") or ""):
                f.append("%s note_commits mit falscher kennung, stufe oder zeit" % e["id"])
        if e.get("note_commits") and not e.get("note"):
            f.append("%s note_commits ohne note" % e["id"])
        for x in e.get("forecasts") or []:
            for k in ("stufe", "erstellt_utc", "p50_utc", "band80_utc", "band95_utc"):
                if not x.get(k):
                    f.append("%s prognose ohne %s" % (e["id"], k))
        r = e.get("result")
        if r and not r.get("fehler"):
            if not r.get("zeit_utc") or any(w.get("status") not in TE_STATUS for w in r.get("wertung") or []):
                f.append("%s ergebnis ohne zeit oder mit unbekanntem status" % e["id"])
    if f:
        _rot(TE_DATEI, f)
    return d["entries"]


# te_eintrag und te_zahl (Darstellung von TE-001 mit DAA-Score und vier Stufen)
# sind mit TE-001 entfallen (Ben, 21.12.2026); sie stehen in der Historie.


WOCHE_DATEI = "data/weekly/2026-11-22.json"  # erster wochenbericht; alle wochen liegen in data/weekly


def wochen_liste():
    """alle wochenberichte aus data/weekly/, neueste zuerst."""
    aus = []
    ordner = os.path.join(REPO, "data", "weekly")
    for n in sorted(os.listdir(ordner), reverse=True) if os.path.isdir(ordner) else []:
        if n.endswith(".json"):
            with open(os.path.join(ordner, n), encoding="utf-8") as fh:
                w = json.load(fh)
            aus.append({"pfad": "/weekly/" + n[:-5], "titel": "Weekly report %d, Zcash and Bitcoin Cash" % w["number"],
                        "published": w["published"]})
    return aus


def woche_seite(d):
    """Wochenbericht Zcash und Bitcoin Cash (Ben 20.11.2026). Alle Zahlen aus
    WOCHE_DATEI, die der Rechenlauf aus unseren Datenbranches schreibt."""
    dt_ = datiert.dauer_text
    zc, bc = d["zcash"], d["bch"]
    def fz(f):
        return datiert.fenster_text(f)
    def luecken(g):
        if not g:
            return "none, the runs overlap"
        return ", ".join("%s to %s UTC" % (a, b) for a, b, _ in g)
    zt = "".join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                 % ({"1": "1 block", "3": "3 blocks", "6": "6 blocks"}[k], dt_(zc["wait"][k]["median_s"]),
                    dt_(zc["wait"][k]["p90_s"]), dt_(zc["ideal"][k]["median_s"]), dt_(zc["ideal"][k]["p90_s"]))
                 for k in ("1", "3", "6"))
    bt = "".join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                 % ({"1": "1 block", "3": "3 blocks", "6": "6 blocks", "12": "12 blocks"}[k],
                    dt_(bc["wait"][k]["median_s"]), dt_(bc["wait"][k]["p90_s"]), dt_(bc["wait"][k]["p99_s"]),
                    dt_(bc["wait"][k]["header_median_s"]), dt_(bc["mainnet_computed"][k]["median_s"]))
                 for k in ("1", "3", "6", "12"))
    rate = 100.0 * zc["orphaned"] / (zc["chain_blocks"] + zc["orphaned"])
    return """
<section id="zcash"><h2>How did Zcash mainnet run this week?</h2>
<p>We counted %s chain blocks and %s orphaned blocks, %s, at our one listener over %s. That is a lower bound, because a block that never reached us is not in the count. Of the orphaned blocks, %s came without a header, and none was deeper than %s block.</p>
<p>Over %s we counted %s block intervals from our own headers, heights %s to %s. The median interval was %s and %s of the intervals were longer than 75 s.</p>
</section>
<section id="zcash-wait"><h2>How long did Zcash take for 1, 3 and 6 confirmations?</h2>
<p>The time from one block until 1, 3 or 6 more blocks had followed it, by header time, counted. Usual means the median, 9 of 10 means the 90th percentile. The ideal chain is computed for exponential intervals at the 25 s target.</p>
<div class="tablewrap"><table><thead><tr><th scope="col">Wait for</th><th scope="col">usual</th><th scope="col">9 of 10 within</th><th scope="col">ideal 25 s chain, usual</th><th scope="col">ideal, 9 of 10</th></tr></thead><tbody>%s</tbody></table></div>
</section>
<section id="bch"><h2>How did Bitcoin Cash chipnet run since the activation?</h2>
<p>By our own headers the one minute blocks started at block %s. Over %s we counted %s intervals, with a median of %s and a mean of %s. Of these blocks, %s carry difficulty 1, a testnet rule that lets a block through after a long pause, so they are part of every wait below.</p>
<p>The waits come from the time our listener first saw each block, over %s, blocks %s to %s. Header time is given beside them. The mainnet column is computed for the 600 s target, we have not counted mainnet yet.</p>
<div class="tablewrap"><table><thead><tr><th scope="col">Wait for</th><th scope="col">usual</th><th scope="col">9 of 10 within</th><th scope="col">99 of 100 within</th><th scope="col">by header time, usual</th><th scope="col">mainnet 600 s, computed</th></tr></thead><tbody>%s</tbody></table></div>
</section>
<section id="gaps"><h2>Where is our data incomplete?</h2>
<p>Gaps in the Zcash listener, %s. Gaps in the chipnet listener, %s. Both listeners run in the cloud, on one network path each.</p>
<p>How we count is on %s, under %s.</p>
</section>
""" % (betrag(zc["chain_blocks"]), betrag(zc["orphaned"]), "%.2f %% of all blocks we saw" % rate, fz(zc["listener_window"]),
       betrag(zc["orphaned_without_header"]),
       zc["max_depth"], fz(zc["window"]), betrag(zc["intervals"]), betrag(zc["heights"][0]), betrag(zc["heights"][1]),
       dt_(zc["median_s"]), "%.2f %%" % zc["over_75_pct"], zt,
       betrag(bc["activation_height"]), fz(bc["window"]), betrag(bc["intervals"]), dt_(bc["median_s"]), dt_(bc["mean_s"]),
       "%.1f %%" % bc["diff1_pct"], fz(bc["listener_window"]), betrag(bc["listener_heights"][0]),
       betrag(bc["listener_heights"][1]), bt, luecken(zc["gaps"]), luecken(bc["gaps"]),
       a("/method", "our method page"), a("/method#ph-m-001", "PH-M-001"))




FOLLOWUP_DATEI = "data/followup/zcash-nu7-30-days.json"
FOLLOWUP_CSV = "reports/zcash-nu7-30-days.csv"


def followup_seite(d, csv_sha):
    """PH-UR-2026-002, Follow-up zu PH-UR-2026-001 nach 30 Tagen (Ben 25.11. und 1.12.2026).
    Definitionen von v1.0, Fenster 30 x 24 h, alle Zahlen aus der Datei, die der
    Rechenlauf schreibt. Kein v1.1, die Spezifikation bleibt unveraendert."""
    import report_waechter as rw_
    dt_ = datiert.dauer_text
    m1, wa, li, w = d["m1"], d["waits"], d["listener"], d["window"]
    fz = lambda a_, b_: datiert.fenster_text({"from_utc": a_.replace(" ", "T") + "Z", "to_utc": b_.replace(" ", "T") + "Z"})
    s1 = lambda x: "%.1f s" % float(x)
    def ab(x):
        x = float(x)
        return "%s s" % betrag(int(round(x))) if x < 60 else dt_(x)
    entwurf = ('<p class="small">Interim numbers to %s UTC, block %s. The window closes on 6 December 2026 at 02:34:02 UTC.</p>'
               % (d["cutoff_utc"].replace("T", " ").replace("Z", ""), betrag(d["heads"]["tip"]))) if d.get("draft") else ""
    zeilen_m1 = []
    for name, k, mk in (("median", "p50", "p50_%s_model"), ("9 of 10 within", "p90", "p90_%s_model"), ("99 of 100 within", "p99", "p99_%s_model")):
        zeilen_m1.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            name, s1(m1["%s_before" % k]), s1(m1[mk % "before"]), s1(m1["%s_after" % k]), s1(m1[mk % "after"])))
    zeilen_m1.append('<tr><td>mean</td><td>%s</td><td>75 s target</td><td>%s</td><td>25 s target</td></tr>' % (s1(m1["mean_before"]), s1(m1["mean_after"])))
    zeilen_m1.append('<tr><td>longest interval</td><td>%s</td><td></td><td>%s</td><td></td></tr>' % (ab(m1["longest_gap_before"]), ab(m1["longest_gap_after"])))
    zeilen_m1.append('<tr><td>intervals over 5 times the target</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        betrag(int(m1["gaps_above_5x_target_before"])), m1["gaps_above_5x_target_before_model"],
        betrag(int(m1["gaps_above_5x_target_after"])), m1["gaps_above_5x_target_after_model"]))
    namen = {"1": "1 block", "3": "3 blocks", "6": "6 blocks", "130": "130 blocks"}
    def wt(p):
        return "".join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            namen[k], ab(wa[p][k]["counted"]["0.5"]), ab(wa[p][k]["computed"]["0.5"]), ab(wa[p][k]["counted"]["0.9"]),
            ab(wa[p][k]["computed"]["0.9"]), ab(wa[p][k]["counted"]["0.99"]), ab(wa[p][k]["computed"]["0.99"])) for k in ("1", "3", "6", "130"))
    kopf_w = ('<thead><tr><th scope="col">Wait for</th><th scope="col">usual, counted</th><th scope="col">usual, computed</th>'
              '<th scope="col">9 of 10, counted</th><th scope="col">9 of 10, computed</th><th scope="col">99 of 100, counted</th>'
              '<th scope="col">99 of 100, computed</th></tr></thead>')
    n7, du = li["nu7"], li["dauer"]
    ges_c = n7["after"]["chain_blocks_in_window"] + du["after"]["chain_blocks_in_window"]
    ges_s = n7["after"]["stale"] + du["after"]["stale"]
    def pct(s, c):
        return "%.2f %%" % (100.0 * s / (s + c)) if (s + c) else "no blocks"
    st_rows = "".join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % x for x in (
        ("first series, before activation", fz(*n7["window"]).split(" to ")[0] + " to the activation", betrag(n7["before"]["chain_blocks_in_window"]), betrag(n7["before"]["stale"]), pct(n7["before"]["stale"], n7["before"]["chain_blocks_in_window"])),
        ("first series, after activation", "the activation to " + fz(*n7["window"]).split(" to ")[1], betrag(n7["after"]["chain_blocks_in_window"]), betrag(n7["after"]["stale"]), pct(n7["after"]["stale"], n7["after"]["chain_blocks_in_window"])),
        ("continuous series", fz(*du["window"]), betrag(du["after"]["chain_blocks_in_window"]), betrag(du["after"]["stale"]), pct(du["after"]["stale"], du["after"]["chain_blocks_in_window"])),
        ("both series after activation", "as above, without the gap", betrag(ges_c), betrag(ges_s), pct(ges_s, ges_c))))
    g = d["listener_gap"]
    m5 = d["m5"]
    ge = d.get("listener_gap_end")
    if m5.get("keine_probe"):
        probe4 = None
    else:
      probe4 = ("%s %%, %s of %s peers, %s" % ("%.1f" % (100.0 * m5["unter_min"] / m5["peers"]), m5["unter_min"], m5["peers"],
              ("at the handshakes in the hour around 6 December 2026, 02:34 UTC, 30 days after activation" if m5["ist_30_tage"]
               else "at the handshakes of our latest run, %s" % fz(m5["fenster"][0].replace("T", " ").replace("Z", ""),
                                                                    m5["fenster"][1].replace("T", " ").replace("Z", "")))))
    vor_h, nach_h = w["before"]["heights"], w["after"]["heights"]
    return """
<section id="window"><h2>Which window does this follow-up cover?</h2>
%s<p>This is a follow-up to %s. It uses the definitions of specification v1.0 over a longer window, 30 times 24 hours before and after the header time of the activation block 3,543,405, 6 November 2026, 02:34:02 UTC. The windows are cut by height as in v1.0. Before activation that is blocks %s to %s, %s. After activation it is blocks %s to %s, %s.</p>
<p>Every number names its window and carries a label, counted, computed or source. The raw values with file, commit and cutoff are in %s.</p>
</section>
<section id="m1"><h2>How did the block intervals change?</h2>
<p>Block intervals from our own headers, by header time, counted, beside the values computed for exponential intervals at the 75 s and 25 s targets. We counted %s intervals before and %s after activation.</p>
<div class="tablewrap"><table><thead><tr><th scope="col">Interval</th><th scope="col">before, counted</th><th scope="col">before, computed</th><th scope="col">after, counted</th><th scope="col">after, computed</th></tr></thead><tbody>%s</tbody></table></div>
</section>
<section id="waits-after"><h2>How long did 1, 3, 6 and 130 confirmations take after activation?</h2>
<p>The time from one block until 1, 3, 6 or 130 more blocks had followed it, by header time. Usual means the median. The computed values are for exponential intervals at the 25 s target. We list 130 confirmations as a number an exchange publishes for Zcash, source Bitpanda support page, read 23 November 2026.</p>
<div class="tablewrap"><table>%s<tbody>%s</tbody></table></div>
</section>
<section id="waits-before"><h2>How long did they take in the 30 days before?</h2>
<p>The same waits before activation, computed at the 75 s target. Sliding windows overlap, so their quantiles are not independent draws.</p>
<div class="tablewrap"><table>%s<tbody>%s</tbody></table></div>
</section>
<section id="orphaned"><h2>How many blocks were orphaned?</h2>
<p>Orphaned blocks at our one listener, counted, a lower bound, because a block that never reached us is not in the count. No listener ran from %s. The window before activation is short, %s blocks.</p>
<div class="tablewrap"><table><thead><tr><th scope="col">Series</th><th scope="col">Window</th><th scope="col">chain blocks</th><th scope="col">orphaned</th><th scope="col">share</th></tr></thead><tbody>%s</tbody></table></div>
</section>
<section id="m3-m4"><h2>Did the chain switch tips or split?</h2>
<p>In the first 72 hours our watch counted 19 tip switches of depth 1, none deeper, and no chain split, as in %s. The watch closed on 9 November. In its two series our listener saw %s orphaned branches, none deeper than %s block, counted, with the gaps named below.</p>
</section>
<section id="m5"><h2>Which protocol versions did peers report?</h2>
<p>The share of peers below the minimum protocol 170190 at the handshake, counted. At activation it was 7.1 %% of 28 peers, after 24 hours 33.3 %% of 6, after 72 hours 25.0 %% of 8, as in %s. %s</p>
</section>
<section id="m6-m7"><h2>How close were our forecast and our model?</h2>
<p>The chain settled into the band around 25 s after %s, counted, the same value as in the first report. Over the 30 days %s of the hourly means stayed in the band. The activation block came at 02:34:02 UTC, 6 min 56 s before our forecast of 02:40:58 UTC and inside its band, computed. Our model for the median interval after activation was 17.3 s, and we counted %s.</p>
</section>
<section id="gaps"><h2>Where is our data incomplete?</h2>
<p>Our headers have no missing height in either window. Our watch hung on 6 November from about 02:50 to 08:11 UTC and closed on 9 November at 08:34 UTC. No listener ran from %s. Each listener series has no gap inside it.%s</p>
</section>
<section id="not-shown"><h2>What does this follow-up not show?</h2>
<p>It shows one vantage point and no node of our own. Header times are set by miners. It counts no transactions, fees, hashrate or miners, and it makes no recommendation for a number of confirmations. It takes no position on any later upgrade or on the Dev Fund.</p>
<p class="unc">Measurement uncertainty. Header times are whole seconds set by the miners. Orphaned blocks are a lower bound from one listener. The listener probe counts connections, not distinct nodes. Computed values assume exponential intervals at the target.</p>
<p>How we count is on %s, under %s, %s, %s and %s. The code is in %s at commit %s.</p>
%s
</section>
%s
""" % (entwurf, a("/reports/zcash-nu7", "PH-UR-2026-001"),
       betrag(vor_h[0]), betrag(vor_h[1]), fz(w["before"]["from_utc"], w["before"]["to_utc"]),
       betrag(nach_h[0]), betrag(nach_h[1]), fz(w["after"]["from_utc"], w["after"]["to_utc"]),
       a("/" + FOLLOWUP_CSV, "the CSV") + " (sha256 <code>%s</code>)" % csv_sha[:16],
       betrag(int(d["n"]["before"])), betrag(int(d["n"]["after"])), "".join(zeilen_m1),
       kopf_w, wt("nach"), kopf_w, wt("vor"),
       fz(g[0], g[1]), betrag(n7["before"]["chain_blocks_in_window"]), st_rows,
       a("/reports/zcash-nu7", "PH-UR-2026-001"), betrag(n7["branches"] + du["branches"]), max(n7["max_depth"], du["max_depth"]),
       a("/reports/zcash-nu7", "PH-UR-2026-001"),
       ("At our listener it was %s." % probe4) if probe4 else
       "There is no probe at 30 days. Our listener did not run in the hour around 6 December 2026, 02:34 UTC, see the gaps below.",
       dt_(float(m1["time_to_stable"])), "%s %%" % m1["share_in_band"], s1(m1["p50_after"]),
       fz(g[0], g[1]),
       (" The continuous series ends on %s. Its next run was cancelled before it saved its data, so we have no listener data from then to the end of the window, %s." % (
           fz(ge[0], ge[1]).split(" to ")[0], dt_(ge[2]))) if ge else "",
       a("/method", "our method page"), a("/method#ph-m-001", "PH-M-001"), a("/method#ph-m-002", "PH-M-002"),
       a("/method#ph-m-003", "PH-M-003"), a("/method#ph-m-005", "PH-M-005"),
       a("https://github.com/pulsehawk/methods", "github.com/pulsehawk/methods"), E(d["methods_commit"]),
       rw_.verfahren_html(["PH-M-001", "PH-M-002", "PH-M-003", "PH-M-005", "PH-M-006"]),
       rw_.reproduzieren_html(rw_.lies_reproduzieren("zcash-nu7-30-days")))

def woche_seite2(d):
    """Wochenbericht ab Nummer 2 (Ben 23.11.2026): Zcash mit 99 von 100 und dem
    Anteil der Zebra-Verbindungen ab 7.1.0, Chipnet fuer die Woche mit 120
    Bloecken, BCH-Mainnet gezaehlt neben gerechnet. Alle Zahlen aus der
    Datei, die der Rechenlauf aus unseren Datenbranches schreibt."""
    dt_ = datiert.dauer_text
    zc, bc, bm = d["zcash"], d["bch"], d.get("bch_mainnet")
    fz = datiert.fenster_text
    def luecken(g):
        if not g:
            return "none, the runs overlap"
        return ", ".join("%s to %s UTC" % (x, y) for x, y, _ in g)
    namen = {"1": "1 block", "3": "3 blocks", "6": "6 blocks", "12": "12 blocks", "120": "120 blocks"}
    zt = "".join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                 % (namen[k], dt_(zc["wait"][k]["median_s"]), dt_(zc["wait"][k]["p90_s"]), dt_(zc["wait"][k]["p99_s"]),
                    dt_(zc["ideal"][k]["median_s"]), dt_(zc["ideal"][k]["p90_s"]), dt_(zc["ideal"][k]["p99_s"]))
                 for k in ("1", "3", "6"))
    bt = "".join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                 % (namen[k], dt_(bc["wait"][k]["median_s"]), dt_(bc["wait"][k]["p90_s"]), dt_(bc["wait"][k]["p99_s"]),
                    dt_(bc["wait"][k]["header_median_s"]), dt_(bc["computed_60s"][k]))
                 for k in ("1", "3", "6", "12", "120"))
    mt = "".join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                 % (namen[k], dt_(r["counted"]["0.5"]), dt_(r["computed"]["0.5"]), dt_(r["counted"]["0.9"]),
                    dt_(r["computed"]["0.9"]), dt_(r["counted"]["0.99"]), dt_(r["computed"]["0.99"]))
                 for k, r in ((k, bm["rows"][k]) for k in ("1", "3", "6"))) if bm else ""
    # ohne neue mainnet-zaehlung entfaellt der abschnitt (Ben 1.12.2026: #348 bleibt einmalig)
    mainnet = ("""<section id="bch-mainnet"><h2>How long does Bitcoin Cash mainnet take for 1, 3 and 6 confirmations?</h2>
<p>We counted %s intervals from our own mainnet headers over %s, by header time, and set them beside the values computed for the 600 s target.</p>
<div class="tablewrap"><table><thead><tr><th scope="col">Wait for</th><th scope="col">usual, counted</th><th scope="col">usual, computed</th><th scope="col">9 of 10, counted</th><th scope="col">9 of 10, computed</th><th scope="col">99 of 100, counted</th><th scope="col">99 of 100, computed</th></tr></thead><tbody>%s</tbody></table></div>
</section>
""" % (betrag(bm["intervals"]), fz(bm["window"]), mt)) if bm else ""
    rate = 100.0 * zc["orphaned"] / (zc["chain_blocks"] + zc["orphaned"])
    zb = zc["zebra"]
    tiefe = "none was deeper than 1 block" if zc["max_depth"] <= 1 else "the deepest branch had %s blocks" % zc["max_depth"]
    uberlapp = (" The first run of this week started %s before the last run of weekly report %d ended, so a few blocks may be in both reports."
                % (dt_(zc["overlap_s"]), d["number"] - 1)) if zc["overlap_s"] else ""
    return """
<section id="zcash"><h2>How did Zcash mainnet run this week?</h2>
<p>We counted %s chain blocks and %s orphaned blocks, %s, at our one listener over %s. That is a lower bound, because a block that never reached us is not in the count. Of the orphaned blocks, %s came without a header, and %s.%s</p>
<p>Over %s we counted %s block intervals from our own headers, heights %s to %s. The median interval was %s, the mean %s, and %s of the intervals were longer than 75 s.</p>
</section>
<section id="zcash-wait"><h2>How long did Zcash take for 1, 3 and 6 confirmations?</h2>
<p>The time from one block until 1, 3 or 6 more blocks had followed it, by header time, counted. Usual means the median, 9 of 10 means the 90th percentile, 99 of 100 the 99th. The ideal chain is computed for exponential intervals at the 25 s target.</p>
<div class="tablewrap"><table><thead><tr><th scope="col">Wait for</th><th scope="col">usual</th><th scope="col">9 of 10 within</th><th scope="col">99 of 100 within</th><th scope="col">ideal, usual</th><th scope="col">ideal, 9 of 10</th><th scope="col">ideal, 99 of 100</th></tr></thead><tbody>%s</tbody></table></div>
</section>
<section id="zebra"><h2>Which Zebra versions did our listener meet?</h2>
<p>Of %s connections to Zebra nodes over %s listener runs, %s, or %s, reported version 7.1.0 or newer. Per run the share was between %s and %s. These are connections of one listener to nodes found through the DNS seeds, not a count of distinct nodes, and a release candidate or alpha of 7.1.0 does not count as 7.1.0.</p>
</section>
<section id="bch"><h2>How did Bitcoin Cash chipnet run this week?</h2>
<p>Over %s we counted %s intervals from our own headers, blocks %s to %s, with a median of %s and a mean of %s. Of these blocks, %s carry difficulty 1, a testnet rule that lets a block through after a long pause. They are part of every wait below, and mainnet has no such rule.</p>
</section>
<section id="bch-wait"><h2>How long did chipnet take for 1 to 120 confirmations?</h2>
<p>The waits come from the time our listener first saw each block, over %s, blocks %s to %s. Header time is given beside them, and the last column is computed for exponential intervals at the 60 s target.</p>
<div class="tablewrap"><table><thead><tr><th scope="col">Wait for</th><th scope="col">usual</th><th scope="col">9 of 10 within</th><th scope="col">99 of 100 within</th><th scope="col">by header time, usual</th><th scope="col">ideal 60 s chain, usual</th></tr></thead><tbody>%s</tbody></table></div>
</section>
%s<section id="gaps"><h2>Where is our data incomplete?</h2>
<p>Gaps in the Zcash listener, %s. Gaps in the chipnet listener, %s.%s Both listeners run in the cloud, on one network path each.</p>
<p>How we count is on %s, under %s.</p>
</section>
""" % (betrag(zc["chain_blocks"]), betrag(zc["orphaned"]), "%.2f %% of all blocks we saw" % rate, fz(zc["listener_window"]),
       betrag(zc["orphaned_without_header"]), tiefe, uberlapp,
       fz(zc["window"]), betrag(zc["intervals"]), betrag(zc["heights"][0]), betrag(zc["heights"][1]),
       dt_(zc["median_s"]), "%.2f s" % zc["mean_s"], "%.2f %%" % zc["over_75_pct"], zt,
       betrag(zb["connections"]), betrag(zb["runs"]), betrag(zb["at_least_7_1_0"]), "%.1f %%" % zb["pct"],
       "%.1f %%" % zb["run_min_pct"], "%.1f %%" % zb["run_max_pct"],
       fz(bc["window"]), betrag(bc["intervals"]), betrag(bc["heights"][0]), betrag(bc["heights"][1]),
       dt_(bc["median_s"]), "%.2f s" % bc["mean_s"], "%.1f %%" % bc["diff1_pct"],
       fz(bc["listener_window"]), betrag(bc["listener_heights"][0]), betrag(bc["listener_heights"][1]), bt,
       mainnet,
       luecken(zc["gaps"]), luecken(bc["gaps"]), (" " + E(bc["gap_note"])) if bc.get("gap_note") else "",
       a("/method", "our method page"), a("/method#ph-m-001", "PH-M-001"))

def verfahren_abschnitte():
    """die festen verfahrens-ids auf /method, aus report_waechter.VERFAHREN.
    Jeder report nennt die ids, die er nutzt (Ben, 4.11.2026)."""
    sys.path.insert(0, HERE)
    import report_waechter as rw
    teile = ['<section id="method-ids"><h2>Which method IDs do we use?</h2>\n'
             '<p>Each way of counting has a fixed ID. Every report and every measurement page names '
             'the IDs it uses, with a measurement uncertainty line for each number. An ID never '
             'changes its meaning. A changed method gets a new ID.</p>\n<ul class="list">%s</ul>\n'
             '<p>The same IDs are described in %s in %s, with the code as it is published.</p>\n</section>'
             % ("".join('<li>%s, %s</li>' % (a("#" + v["id"].lower(), v["id"]), E(v["name"].lower()))
                        for v in rw.VERFAHREN),
                a(rw.METHODS_MD, "METHODS.md"), a(rw.METHODS_REPO, "github.com/pulsehawk/methods"))]
    for v in rw.VERFAHREN:
        if v["id"] == "PH-M-006":
            code = ("The report rows are computed in %s. The implementation of the forecast itself in "
                    "github.com/pulsehawk/methods follows." % a(rw.REPORT_V1, "upgrade_report/report_v1.py"))
        elif rw.VERFAHREN_CODE.get(v["id"]):
            code = ("The calculation from our recorded data is in %s. The implementation that records the "
                    "data, our header client and listener, in github.com/pulsehawk/methods follows."
                    % a(rw.REPORT_V1, "upgrade_report/report_v1.py"))
        else:
            code = "The implementation in github.com/pulsehawk/methods follows."
        teile.append('<section id="%s"><h2>%s %s</h2>\n<p>%s</p>\n<p><b>Validation.</b> %s</p>\n'
                     '<p><b>Code.</b> %s</p>\n</section>'
                     % (v["id"].lower(), v["id"], E(v["name"]), E(v["was"]), E(v["validierung"]), code))
    return "\n".join(teile)


def lies_korrekturen():
    with open(os.path.join(REPO, KORREKTUREN), encoding="utf-8") as fh:
        eintraege = json.load(fh)["entries"]
    f = []
    for n, e in enumerate(eintraege, 1):
        if not RE_ISO.match(str(e.get("date", ""))):
            f.append("eintrag %d ohne datum" % n)
        for k in ("page", "wrong", "now", "reported_by"):
            if not e.get(k):
                f.append("eintrag %d ohne %s" % (n, k))
    if f:
        _rot(KORREKTUREN, f)
    return sorted(eintraege, key=lambda e: e["date"], reverse=True)


def umgeleitet(pfad):
    """true, wenn pfad (/x oder /x.html) eine weiterleitungsseite ist."""
    d = pfad.lstrip("/")
    return d in WEITERLEITUNGEN or d + ".html" in WEITERLEITUNGEN


def korrektur_eintrag(n, e):
    # eine umgeleitete seite steht nur als text, ohne link (WEITERLEITUNGEN)
    seiten_ = ", ".join(a(s.strip(), E(s.strip())) if s.strip().startswith("/") and not umgeleitet(s.strip())
                        else E(s.strip()) for s in e["page"].split(","))
    zeilen = [("Date", lang(e["date"])), ("Page", seiten_), ("What was wrong", E(e["wrong"])),
              ("Corrected to", E(e["now"])), ("Reported by", E(e["reported_by"]))]
    return ('<div class="tre" id="c-%03d"><dl>%s</dl></div>'
            % (n, "".join("<dt>%s</dt><dd>%s</dd>" % z for z in zeilen)))


REPRO_CSS = """
.unc{font-size:13px;color:var(--dim);margin-top:8px}.meth{font-size:14px;margin-top:8px}
.repro pre{background:var(--card);border-radius:10px;padding:14px 16px;overflow-x:auto;white-space:pre-wrap;
word-break:break-word;font:400 13.5px/1.55 var(--mono);color:var(--txt);margin-top:6px}
"""
MAINNET_UNSICHER = "data/zcash-nu7/mainnet-unsicherheit.json"


def zahl2(x):
    return ("%.2f" % x).rstrip("0").rstrip(".") if x >= 1 else "%.3f" % x


def anteil95(k, n):
    sys.path.insert(0, HERE)
    import unsicherheit
    return unsicherheit.anteil_intervall(k, n)


def testnet_intervalle():
    """95-%-intervalle der testnet-tabelle, aus der veroeffentlichten csv."""
    import csv as csv_
    sys.path.insert(0, HERE)
    import unsicherheit
    with open(os.path.join(REPO, ZCASH_CSV), newline="") as fh:
        w = [int(z["interval_s"]) for z in csv_.DictReader(fh) if z["interval_s"]]
    erg = unsicherheit.alle(w)
    n = len(w)
    erg["ueber75"] = unsicherheit.anteil_intervall(sum(x > 75 for x in w), n)
    erg["ueber150"] = unsicherheit.anteil_intervall(sum(x > 150 for x in w), n)
    return erg


def spanne(lo, hi, einheit):
    if lo == hi:
        return "%s %s" % (lo, einheit) if einheit != "%" else "%s%%" % lo
    return "%s to %s%s" % (lo, hi, "%" if einheit == "%" else " " + einheit)


def zi_zellen(zi):
    if not zi:
        return ["not computed"] * 6
    return [spanne("%.2f" % zi["mittel"][0], "%.2f" % zi["mittel"][1], "s"),
            spanne(*zi["p50"], "s"), spanne(*zi["p90"], "s"), spanne(*zi["p99"], "s"),
            spanne(zahl2(zi["ueber75"][0]), zahl2(zi["ueber75"][1]), "%"),
            spanne(zahl2(zi["ueber150"][0]), zahl2(zi["ueber150"][1]), "%")]


def abstand_text(dev):
    """abweichung gezaehlt minus prognose, immer aus sicht des blocks (Ben, 9.11.2026):
    '+7 min 46 s' -> 'the block came 7 min 46 s later'."""
    d = dev.strip()
    return "the block came %s %s" % (d.lstrip("+-−"), "later" if d.startswith("+") else "earlier")


def mainnet_unsicher(teil, st):
    """(kopfzelle, zellen mittel p50 p90 p99, unsicherheitszeile) fuer eine
    mainnet-tabelle. Die spalte steht nur, wenn die intervalle zum selben
    stand gerechnet sind wie die zahlen."""
    with open(os.path.join(REPO, MAINNET_UNSICHER), encoding="utf-8") as fh:
        u = json.load(fh).get(teil)
    if u and st and u["stand"] == st["stand"]:
        zellen = ["<td>%s</td>" % x for x in (
            spanne("%.2f" % u["mittel"][0], "%.2f" % u["mittel"][1], "s"),
            spanne(*u["p50"], "s"), spanne(*u["p90"], "s"), spanne(*u["p99"], "s"), "single value")]
        return ('<th scope="col">95% interval</th>', zellen,
                '<p class="unc">Measurement uncertainty. The interval column is the 95% range of each value, from '
                'rank statistics and the standard error. Header times are whole seconds set by the miners.</p>')
    return ("", [""] * 5,
            '<p class="unc">Measurement uncertainty. Header times are whole seconds set by the miners. The 95%% '
            'intervals for these values are not computed yet for the data as of %s.</p>' % (lang(st["stand"]) if st else ""))


def lies_mainnet_stand():
    pfad = os.path.join(REPO, ZCASH_STAND_DATEI)
    if not os.path.exists(pfad):
        return None
    with open(pfad, encoding="utf-8") as fh:
        return json.load(fh)


def utc_lang(s, mit_jahr=True):
    """'2026-11-06 02:21:52' -> '6 November 2026, 02:21 UTC'."""
    d = datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
    tag = "%d %s%s" % (d.day, MONATE[d.month - 1], " %d" % d.year if mit_jahr else "")
    return "%s, %02d:%02d UTC" % (tag, d.hour, d.minute)


def tempo_fenster(v):
    """die vollen utc-tage vor dem tag der spitze, wie in mainnet_auswertung.py."""
    ende = datetime.date.fromisoformat(v["spitze_utc"][:10]) - datetime.timedelta(days=1)
    return lang(ende.isoformat())


def zahl1(x):
    """75.34 bleibt 75.34, 17.0 bleibt 17.0, ganze zahlen mit tausenderkomma.
    mediane kommen als float, damit 53 neben 52.0 als 53.0 steht (stand 28.10.)."""
    if not isinstance(x, float):
        return betrag(x)
    t = ("%.2f" % x).rstrip("0")
    return t + "0" if t.endswith(".") else t


def zcash_mainnet_teile(st):
    """(fakten, abschnitte, faq-antwort aktivierung, faq-zusatz blockzeit, dateModified)"""
    sys.path.insert(0, HERE)
    import report_waechter as rw
    quelle = a(ZEBRA_700, "Zebra 7.0.0")
    zeilen = [("Mainnet activation height", "3,543,405",
               "source %s, checked 26 October 2026" % quelle)]
    abschnitte, faq_akt, faq_zeit = "", None, ""
    nach = st and st.get("nach_nu7")
    v = st and st.get("vorhersage")
    stand_text = lang(st["stand"]) if st else ""
    if nach:
        g, b = nach["gezaehlt"], nach["berechnet"]
        erster = nach.get("erster_nu7_block_utc")
        bis = st["bereich"]["bis_utc"]
        n = nach["bereich"]["bis_hoehe"] - nach["bereich"]["von_hoehe"] + 1
        if erster:
            zeilen.append(("NU7 activated on mainnet", utc_lang(erster).split(",")[0],
                           "counted, block 3,543,405 at %s" % utc_lang(erster)))
        zeilen.append(("Mainnet after NU7, median interval", "%s s" % zahl1(float(g["median_s"])),
                       "counted over %s intervals up to %s, computed %s s for an ideal 25 s chain"
                       % (betrag(n), utc_lang(bis), zahl1(float(b["median_s"])))))
        un = mainnet_unsicher("nach_nu7", st)
        e = st.get("einpendeln") or {}
        pendel = ""
        with open(os.path.join(REPO, MAINNET_UNSICHER), encoding="utf-8") as fh:
            e250 = json.load(fh).get("einpendeln_250")
        if e250 and e250.get("stand") == st["stand"]:
            # Bens kriterium (7.11.2026): mittel ueber die letzten 250 abstaende,
            # sein 95-%-intervall enthaelt die 25 s
            l_ = e250["letzte"]
            satz_l = ("The mean of the last %d intervals, up to block %s at %s, was %s s, 95%% "
                      "interval %s to %s s, counted."
                      % (e250["fenster"], betrag(l_["bis_hoehe"]), utc_lang(l_["bis_utc"]), "%.2f" % l_["mittel"],
                         "%.2f" % l_["intervall"][0], "%.2f" % l_["intervall"][1]))
            if l_["drin"]:
                pendel = ("<p>Block times have settled near 25 s, counted. %s The interval contains 25 s, "
                          "first so up to block %s at %s.</p>"
                          % (satz_l, betrag(e250["erstmals_bis_hoehe"]), utc_lang(e250["erstmals_utc"])))
            else:
                pendel = ("<p>Block times have not settled near 25 s yet, counted. %s The interval does not "
                          "contain the 25 s target.</p>" % satz_l)
        elif e.get("eingependelt_ab_block"):
            pendel = ("<p>Block times settled near 25 s after %s blocks, about %s hours after the "
                      "first NU7 block, counted%s.</p>"
                      % (betrag(e["bloecke_bis_eingependelt"]), zahl1(e["stunden_bis_eingependelt"]),
                         ", provisional while fewer than %s blocks confirm it" % betrag(e["halten_bloecke"])
                         if e.get("vorlaeufig") else ""))
        elif e.get("bloecke_nach_nu7"):
            pendel = ("<p>Block times had not settled near 25 s within the first %s blocks, counted."
                      % betrag(e["bloecke_nach_nu7"]))
            sw = (e.get("schwierigkeit_relativ_zu_vor_nu7") or {}).get("block_nu7_plus_100")
            if sw and e.get("berechnet_bei_gleicher_hashrate"):
                # warum das mittel noch ueber 25 s liegt (Ben, auftrag 6.11.2026)
                pendel += (" Difficulty 100 blocks in stood at %s of its old level, counted, against %s "
                           "for a 25 s target at the same hashrate, computed."
                           % (zahl2(sw), zahl2(e["berechnet_bei_gleicher_hashrate"])))
            pendel += "</p>"
        # unsere schaetzungen gegen die gezaehlte kopfzeit, aus dem track record
        tr_ = [x for x in lies_track_record() if x["art"] == "estimate" and x.get("result")
               and "3,543,405" in x["subject"]]
        schaetz = ""
        if tr_:
            tr_ = sorted(tr_, key=lambda x: x["estimate"]["as_of"])
            teile_ = ["%s than our forecast as of %s" % (abstand_text(x["deviation"])[len("the block came "):],
                                                          lang(x["estimate"]["as_of"])) for x in tr_]
            imband = sum(x["status"] == "in band" for x in tr_)
            schaetz = ("\n<section id=\"estimates-scored\"><h2>How close were our forecasts?</h2>\n"
                       "<p>By its counted header time, block 3,543,405 (ZIP 259) came %s. %s inside their 90%% "
                       "band, see our %s.</p>\n%s\n</section>"
                       % (", ".join(teile_[:-1]) + ", and " + teile_[-1] if len(teile_) > 1 else teile_[0],
                          ({2: "Both", 3: "All three", 4: "All four"}.get(len(tr_), "All") + " forecasts lay")
                          if imband == len(tr_) else "%d of %d forecasts lay" % (imband, len(tr_)),
                          a("/track-record", "track record"), rw.verfahren_html(["PH-M-001", "PH-M-006"])))
        abschnitte = """<section id="after-activation"><h2>First counted numbers after activation</h2>
<p>%s Up to %s we counted %s intervals on mainnet after NU7, with a mean of %s s and a median of %s s, against %s s for an ideal 25 s chain, computed.</p>
%s<div class="tablewrap"><table class="nums"><thead><tr><th scope="col">Block interval</th><th scope="col">Counted</th>%s<th scope="col">Computed at 25 s</th></tr></thead><tbody>
<tr id="mainnet-after-mean"><td class="c">Mean</td><td>%s s</td>%s<td>25 s</td></tr>
<tr id="mainnet-after-median"><td class="c">Median</td><td>%s s</td>%s<td>%s s</td></tr>
<tr><td class="c">p90</td><td>%s s</td>%s<td>%s s</td></tr>
<tr><td class="c">p99</td><td>%s s</td>%s<td>%s s</td></tr>
<tr><td class="c">Longest gap</td><td>%s s</td>%s<td>about %s s</td></tr>
</tbody></table></div>
<p class="src">Our own header client, Zcash mainnet, blocks %s to %s, as of %s.</p>
%s
%s
</section>""" % (("Block 3,543,405, the first NU7 block, has a header time of %s, counted." % utc_lang(erster)) if erster else "",
                 utc_lang(bis), betrag(n), zahl1(g["mittel_s"]), zahl1(float(g["median_s"])), zahl1(float(b["median_s"])),
                 pendel, un[0], zahl1(g["mittel_s"]), un[1][0], zahl1(float(g["median_s"])), un[1][1], zahl1(float(b["median_s"])),
                 zahl1(g["p90_s"]), un[1][2], zahl1(b["p90_s"]), zahl1(g["p99_s"]), un[1][3], zahl1(b["p99_s"]),
                 betrag(g["laengste_luecke_s"]), un[1][4], betrag(b["laengste_luecke_s"]),
                 betrag(nach["bereich"]["von_hoehe"]), betrag(nach["bereich"]["bis_hoehe"]), stand_text,
                 un[2], rw.verfahren_html(["PH-M-001"])) + schaetz
        faq_akt = ("It activated at block 3,543,405 on mainnet, the height fixed in Zebra 7.0.0. "
                   "We counted that block at %s." % utc_lang(erster)) if erster else None
        faq_zeit = (" On mainnet after NU7 we counted a median of %s s over %s intervals up to %s."
                    % (zahl1(float(g["median_s"])), betrag(n), utc_lang(bis)))
    elif v:
        zeilen.append(("Our forecast for block 3,543,405", "around %s" % utc_lang(v["median_utc"]).split(",")[0],
                       "computed from our counted pace, median %s, 90%% band %s to %s, as of %s"
                       % (utc_lang(v["median_utc"]).split(", ", 1)[1], utc_lang(v["band_5_utc"], False),
                          utc_lang(v["band_95_utc"], False), stand_text)))
        faq_akt = ("At block 3,543,405 on mainnet, the height fixed in Zebra 7.0.0. At the pace we "
                   "counted over the %d full UTC days up to %s, our forecast for that block is %s, "
                   "with 9 in 10 of our draws between %s and %s."
                   % (v["tempo_fenster_tage"], tempo_fenster(v), utc_lang(v["median_utc"]),
                      utc_lang(v["band_5_utc"], False), utc_lang(v["band_95_utc"], False)))
        abschnitte = """<section id="mainnet-forecast"><h2>When does NU7 reach Zcash mainnet?</h2>
<p>Block 3,543,405 is fixed in %s. On %s our header client stood at block %s, with %s blocks to go. At the pace we counted over the %d full UTC days up to %s, %s s per block, the median of %s draws puts block 3,543,405 at %s. That is our forecast.</p>
<p>Nine in ten draws fall between %s and %s. At exactly 75 s per block it would be %s. All three are forecasts computed from our count, not dates set by the project.</p>
<p class="src">Our own header client, Zcash mainnet, as of %s. Method in %s.</p>
<p class="unc">Measurement uncertainty. The 90%% band is the spread of the draws from the pace we counted. It does not cover a change in hashrate after %s, so we publish each new forecast with its date and score it on our %s.</p>
%s
</section>""" % (quelle, utc_lang(v["spitze_utc"]), betrag(v["spitze_hoehe"]), betrag(v["fehlend"]),
                 v["tempo_fenster_tage"], tempo_fenster(v), zahl1(v["tempo_mittel_s"]),
                 betrag(int(re.search(r"(\d+) ziehungen", v["methode"]).group(1))),
                 utc_lang(v["median_utc"]), utc_lang(v["band_5_utc"]), utc_lang(v["band_95_utc"]),
                 utc_lang(v["berechnet_75s_utc"]), stand_text, a("/method", "How we measure"),
                 stand_text, a("/track-record", "track record"), rw.verfahren_html(["PH-M-001", "PH-M-006"]))
    zeilen.append(("Block target spacing", "75 s to 25 s", "source %s" % a(ZIP_218, "ZIP 218")))
    zeilen.append(("Testnet after NU7, median interval", "17.0 s",
                   "counted over 49,202 intervals, 4 to 18 October 2026, computed 17.3 s for an ideal 25 s chain"))
    vor = st and st.get("vor_nu7")
    if vor and not nach:
        g, b = vor["gezaehlt"], vor["berechnet"]
        un = mainnet_unsicher("vor_nu7", st)
        abschnitte += """
<section id="mainnet-before"><h2>What is the Zcash block time before NU7?</h2>
<p>Before NU7 the mainnet targets 75 s per block. From %s to %s we counted %s intervals, with a mean of %s s and a median of %s s, close to an ideal 75 s chain.</p>
<div class="tablewrap"><table class="nums"><thead><tr><th scope="col">Block interval</th><th scope="col">Counted</th>%s<th scope="col">Computed at 75 s</th></tr></thead><tbody>
<tr id="mainnet-mean"><td class="c">Mean</td><td>%s s</td>%s<td>75 s</td></tr>
<tr id="mainnet-median"><td class="c">Median</td><td>%s s</td>%s<td>%s s</td></tr>
<tr><td class="c">p90</td><td>%s s</td>%s<td>%s s</td></tr>
<tr><td class="c">p99</td><td>%s s</td>%s<td>%s s</td></tr>
<tr><td class="c">Longest gap</td><td>%s s</td>%s<td>about %s s</td></tr>
</tbody></table></div>
<p class="src">Our own header client, Zcash mainnet, blocks %s to %s, as of %s.</p>
%s
%s
</section>""" % (lang(st["bereich"]["von_utc"][:10]), lang(st["bereich"]["bis_utc"][:10]), betrag(vor["abstaende"]),
                 zahl1(g["mittel_s"]), zahl1(float(g["median_s"])), un[0], zahl1(g["mittel_s"]), un[1][0],
                 zahl1(float(g["median_s"])), un[1][1],
                 zahl1(float(b["median_s"])), zahl1(g["p90_s"]), un[1][2], zahl1(b["p90_s"]), zahl1(g["p99_s"]), un[1][3],
                 zahl1(b["p99_s"]), betrag(g["laengste_luecke_s"]), un[1][4], betrag(b["laengste_luecke_s"]),
                 betrag(vor["bereich"]["von_hoehe"]), betrag(vor["bereich"]["bis_hoehe"]), stand_text,
                 un[2], rw.verfahren_html(["PH-M-001"]))
    fakten = ('<section id="in-short" class="facts"><h2>Zcash NU7 in short</h2><dl>%s</dl></section>'
              % "".join('<div><dt>%s</dt><dd class="fv">%s</dd><dd class="fq">%s</dd></div>' % z for z in zeilen))
    mod = max(ZCASH_TEXT_STAND, st["stand"]) if st else ZCASH_TEXT_STAND
    return fakten, abschnitte, faq_akt, faq_zeit, mod


def seiten():
    S = []
    up_meta, up = lies_upgrades()
    up_stand = max([e.get("checked", STAND) for e in up] + [up_meta.get("updated", STAND)])

    # 1 startseite in zwei schichten (Ben, 11.11.2026). Oben die zeitlose
    # schicht ohne zahl, die altern kann. Darunter die datierte schicht, ganz
    # aus data/reports.json, data/track-record.json, data/measurements.json und
    # data/citations.json. Keine zahl der datierten schicht steht hier im code.
    datiert.oder_abbruch()
    rep_neu = datiert.aufmacher_report()  # startseite zeigt den vollstaendigen report (Ben 2.12.2026)
    mess = datiert.lade(datiert.MESSUNGEN)["measurements"]
    track = datiert.lade(datiert.TRACK)
    gebaut = datiert.heute()
    # zeitlose fassung, wenn der neueste report aelter als die grenze ist
    # (Ben, 11.11.2026, teil 2): keine kopfzahl im latest report, messkacheln
    # mit werten aelter als die grenze entfallen zugunsten eines links auf /reports/
    ohne_zahl = datiert.zeitlos(gebaut)
    mess_start = [m for m in mess if not (ohne_zahl and m.get("value") is not None
                                          and not datiert.frisch(m["published"], gebaut))]
    # die messkacheln sind seit 21.12.2026 durch die drei upgrade-karten ersetzt
    # (Ben); die kacheln stehen weiter auf /reports/
    zcash_t = next((m for m in mess_start if m["id"] == "zcash-nu7-testnet"), None)
    puls = puls_figur(zcash_t) if zcash_t else ""
    S.append(dict(
        datei="index.html", pfad="/", og="home",
        lastmod=max(rep_neu["published"], track["updated"], max(m["published"] for m in mess)),
        title="Bitcoin Cash and Zcash upgrades, measured | PulseHawk",
        desc=("PulseHawk counts block times before and after each Bitcoin Cash and Zcash network "
              "upgrade with own header clients. Dated numbers and raw data."),
        h1="Upgrades on Bitcoin Cash and Zcash, measured independently",
        lead=("We follow every network change on Bitcoin Cash and Zcash through five fixed stages, from "
              "the forecast to 30 days after. We count block times ourselves, with our own header clients, "
              "never from third party dashboards, and publish every number with its date and raw data."),
        body="""
<p class="acts hero-acts">%s %s</p>
<section class="zeitlos"><div class="stmt"><h2>What does independent mean?</h2><div>
<p class="gross">A grant pays for the measurement, never for the result.</p>
<p>The method is published before anyone pays, a result is never changed for the client who paid for it, and every report names who paid. When a grant funds ongoing measurement, every result and its raw data are published openly for the whole ecosystem. The rules are on our %s page.</p>
<p>To commission a measurement, tell us the network, what you want measured and when, at %s. We reply within one business day.</p>
</div></div></section>
<div class="datiert">
<section class="dlatest" id="latest-report"><h2>What did we publish last?</h2>
%s
</section>
%s
<section id="upgrades"><h2>Which upgrades do we follow?</h2>
<p class="sub">Each upgrade has one fixed page with five stages, and each stage shows only what is in a published file.</p>
<div class="dgrid"><!--UPGRADE_KARTEN--></div>
%s
</section>
%s
</div>
<section><h2>What can we measure for you?</h2>
<div class="lst">%s</div>
<p class="small">Custom scope, on request. %s</p>
</section>
<section class="ende"><h2>How do we start?</h2><div>
<p>Tell us the network, what you want measured and when. We reply from %s within one business day.</p>
<p class="acts">%s %s</p>
</div></section>
<p class="gebaut">pages built %s</p>
""" % (a("/contact", "Request a measurement", "btn"),
       a(rep_neu["path"], "See the latest report", "btn ghost"),
       a("/independence", "independence"), a("mailto:" + KONTAKT_MAIL, E(KONTAKT_MAIL)),
       datiert.report_karte(rep_neu, a, ohne_zahl=ohne_zahl),
       datiert.prognose_block(track, a),
       puls,
       zitat_zeilen(lies_zitate(), hoechstens=3),
       leistungen(), "%s." % a("/contact", "Ask for a quote"),
       E(KONTAKT_MAIL), a("/contact", "Request a measurement", "btn"),
       a("mailto:" + KONTAKT_MAIL, E(KONTAKT_MAIL), "btn ghost"),
       datiert.lang(gebaut)),
        faqs=[],
        schema=[],
        css=HOME_CSS, bodyclass="home", script=HOME_JS,
    ))

    # 2 tps
    tps_faq = [
        ("Why is measured TPS usually lower than claimed TPS?",
         "A claim often comes from a lab test with simple transfers on a few nodes close "
         "together. A public network carries mixed transactions over real distances. Both "
         "numbers can be honest, they just describe different conditions. We show both and name the conditions."),
        ("Can you verify a TPS claim on a network that is new to you?",
         "Yes. We set up our own node or header client for the job. The setup time is part of the agreed window."),
        ("Will the result be published?",
         "Yes. Results are published as measured. You see them before publication and can correct facts, not findings."),
    ]
    S.append(dict(
        datei="tps-verification.html", pfad="/tps-verification", og="tps-verification", lastmod=PREIS_FREI_STAND,
        title="TPS verification, claimed vs measured | PulseHawk",
        desc=("Independent TPS verification. We check a TPS claim against real network "
              "throughput in our own measurement and publish claimed vs measured, dated."),
        h1="Independent TPS verification, claimed vs measured",
        lead=("A TPS claim is a number from a test. We verify the TPS claim against what "
              "the network does in our own measurement, inside a dated window, and set real TPS vs "
              "claimed TPS side by side with the raw data."),
        body="""
<section><h2>How does a TPS verification work?</h2>
%s
</section>
<section><h2>How is it scoped?</h2>
%s
<p>Longer windows or a measured testnet stress test are custom scope, on request.</p>
</section>
<section><h2>Is it the right fit?</h2>
%s
</section>
%s
<p class="cta">%s %s</p>
""" % (schritte([
            ("The claim.", "You send the TPS number and where it was published, a paper, a dashboard or a post."),
            ("The conditions.", "We write down what stands behind the claim, transaction type and size, number of nodes, network and date."),
            ("The measurement.", "We count ourselves, with our own node or header client, over an agreed window in UTC. Transactions per minute, blocks per second and confirmation time."),
            ("The note.", "You get a dated note with claimed and measured numbers next to each other, plus the CSV."),
        ]), angebot_html(),
            box(["Teams that want to check their own TPS number before they publish it",
                 "Foundations and grant committees that need a neutral view of a claim",
                 "Exchanges and integrators that plan capacity"],
                ["Teams that need their code reviewed",
                 "Anyone who needs a number before the network runs",
                 "Questions about price or market"]),
            faq_html(tps_faq), sample_button(), contact_button()),
        faqs=tps_faq,
        schema=[service_schema("TPS verification", "/tps-verification",
                               "Claimed vs measured TPS from our own measurement, with dated raw data.")],
    ))

    # 3 launch
    launch_faq = [
        ("Can you measure our testnet stress test?",
         "Yes. We watch the stress test with our own nodes or header clients and count what reaches the "
         "network. The load comes from your test, our part is the count."),
        ("How early should we book?",
         "Two weeks before launch is enough for most networks. That leaves time to set up our measurement and record the week before."),
        ("What if the launch date moves?",
         "The measurement moves with it. The price stays the same as long as the scope does."),
    ]
    S.append(dict(
        datei="launch-measurement.html", pfad="/launch-measurement", og="launch-measurement", lastmod=PREIS_FREI_STAND,
        title="Testnet and mainnet launch measurement | PulseHawk",
        desc=("Testnet stress test measurement and mainnet launch metrics. The first week "
              "after launch against the week before, from our own measurement, with raw data."),
        h1="Testnet and mainnet launch measurement",
        lead=("The first week after a launch shows how a network holds up under real "
              "load. We measure that week ourselves and set it against the week "
              "before, so your mainnet launch metrics come with a baseline."),
        body="""
<section><h2>What happens in the launch week?</h2>
%s
</section>
<section><h2>What do we count?</h2>
<p>Blocks per second and per minute, the block time distribution, transactions per minute, confirmation time, fees, stale and orphaned blocks and the propagation delay. The full list is in our %s.</p>
<p>For a new chain the week before is the last testnet week. For a testnet stress test measurement it is the quiet week before the test.</p>
</section>
<section><h2>How is it scoped?</h2>
%s
</section>
<section><h2>Is it the right fit?</h2>
%s
</section>
%s
<p class="cta">%s %s</p>
""" % (schritte([
            ("Before.", "Our measurement runs from the week before launch and records a baseline."),
            ("Launch.", "We count through the first week after launch, block by block."),
            ("After.", "You get a before and after report with charts, the CSV and the method version."),
            ("Publication.", "Results are published as measured, after you have seen them."),
        ]), a("/method", "method"), angebot_html(),
            box(["Core teams launching a testnet or mainnet",
                 "Foundations that fund a launch and want an outside count",
                 "Teams planning a public testnet stress test"],
                ["Teams that need a code or security review",
                 "A count that has to stay private for good",
                 "Questions about price or market"]),
            faq_html(launch_faq), sample_button(), contact_button()),
        faqs=launch_faq,
        schema=[service_schema("Launch measurement", "/launch-measurement",
                               "The first week after a testnet or mainnet launch against the week before, from our own measurement.")],
    ))

    # 4 upgrade readiness and network health, strategie v2 (Ben, 9.11.2026).
    # Gleiche URL, keine neue Seite. Kein Formular, keine Preise.
    upg_faq = [
        ("How long before the upgrade should measurement start?",
         "Four weeks before activation gives a clean baseline. Shorter works too, the report then says how long the baseline was."),
        ("Do you cover the testnet activation as well?",
         "Yes, and it is often the better test, because problems show there first. Many teams book both."),
        ("Where can we see upcoming hard forks?",
         'In our <a href="/upgrades">network upgrade calendar</a>. Every entry links to its source.'),
    ]
    # der beleg aus dem track record: alle prognosen fuer block 3,543,405
    nu7_tr = [x for x in lies_track_record() if x["art"] == "estimate" and "3,543,405" in x["subject"]]
    nu7_drin = sum(x["status"] == "in band" for x in nu7_tr)
    zahlwort = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}
    nu7_satz = ("%s of %s published forecasts landed inside their 90%% band"
                % (zahlwort.get(nu7_drin, str(nu7_drin)).capitalize(), zahlwort.get(len(nu7_tr), str(len(nu7_tr)))))
    betreff = "scope for <network> upgrade"
    mail_betreff = "mailto:%s?subject=%s" % (KONTAKT_MAIL, betreff.replace(" ", "%20").replace("<", "%3C").replace(">", "%3E"))
    S.append(dict(
        datei="upgrade-monitoring.html", pfad="/upgrade-monitoring", og="upgrade-monitoring", lastmod=STARTSEITE_V3_STAND,
        title="Upgrade readiness and network health | PulseHawk",
        desc=("Upgrade readiness and network health from our own measurement. Version share, an "
              "activation forecast with bands, a watch, a report and monthly checks."),
        h1="Upgrade readiness and network health",
        lead=("Before an upgrade we measure whether the network is ready. Around activation we keep watch, "
              "afterwards we report what changed, and between upgrades we check the health of the network "
              "every month."),
        body="""
<section id="parts"><h2>What do you get?</h2>
<ul class="list">
<li><b>Readiness.</b> The share of peers on the new software version, read at the handshake, and %s.</li>
<li><b>Watch.</b> From 24 hours before to 72 hours after activation our listener follows the chain, and an alert goes to a named person on your team when one of our signals fires.</li>
<li><b>Report after the upgrade.</b> An Upgrade Report with seven fixed values under our published %s, with the raw data and the commands to count it again.</li>
<li><b>Monthly network health.</b> Block intervals, the longest gaps, reorgs and peer versions every month, each against its target and dated.</li>
<li><b>Orphaned blocks.</b> Blocks our listener heard that did not end up in the chain, counted per window. A count from one observation point is a lower bound, because a block that never reaches our listener cannot be counted.</li>
</ul>
<p>Beyond upgrades we also offer %s and %s, under the same rules.</p>
</section>
<section id="proof"><h2>What have we shown so far?</h2>
<p>Zcash NU7 (ZIP 259) activated on mainnet at block 3,543,405 on 6 November 2026, 02:34 UTC by header time, counted. %s, each scored on our %s.%s</p>
<p>Our %s for it follows the same specification.</p>
</section>
<section id="independence"><h2>How do we stay independent?</h2>
<p>We publish the method before anyone pays. A result is never changed for the client who paid for it. Every report names who paid. The full rules are on our %s page.</p>
</section>
<section id="start"><h2>How do we start?</h2>
<p>Write to %s with the subject “%s”. Name the network, the upgrade and its height or date, and we reply within one business day with questions or a scope.</p>
<p class="cta">%s</p>
</section>
%s
""" % (("a forecast of the activation time with an 80% and a 95% band, dated and updated as activation "
        "comes closer" if BAENDER_80_95_BESTAETIGT else
        "a forecast of the activation time with a dated band, scored against the block afterwards"),
       a("/standard/upgrade-report/", "specification"),
       a("/tps-verification", "TPS verification"), a("/launch-measurement", "launch measurement"),
       nu7_satz, a("/track-record", "track record"),
       (" Our NU7 forecasts used a 90% band. From the next upgrade on we publish an 80% and a 95% band."
        if BAENDER_80_95_BESTAETIGT else ""),
       a("/reports/zcash-nu7", "Upgrade Report PH-UR-2026-001"), a("/independence", "independence"),
       a(mail_betreff, E(KONTAKT_MAIL)), E(betreff), a(mail_betreff, "Write to us", "btn"),
       faq_html(upg_faq)),
        faqs=upg_faq,
        schema=[service_schema("Upgrade readiness and network health", "/upgrade-monitoring",
                               "Version share, activation forecast, watch, upgrade report, monthly network health and "
                               "orphaned blocks, from our own measurement. A count of orphaned blocks from one "
                               "observation point is a lower bound.")],
    ))

    # 5 method
    m_faq = [
        ("What is a stale block rate?",
         "The share of valid blocks that did not end up in the main chain, in % of all "
         "blocks we saw in the window. If it rises after an upgrade, blocks reach parts of the network too late."),
        ("How do you measure propagation delay?",
         "Each of our measurement points records when a block first arrives. The gap between "
         "the first and the last point is the propagation delay for that block. We report median and p90 for the window."),
        ("Can we repeat your measurement?",
         "Yes. The method is on this page and the raw data is in the CSV. Two people with the same window should get the same numbers."),
    ]
    S.append(dict(
        datei="method.html", pfad="/method", og="method", lastmod=GLAUB_STAND,
        title="How we measure blockchains | PulseHawk",
        desc=("Our open method. Block time distribution, stale block rate, propagation "
              "delay, confirmation time and fees, from our own measurement in dated windows."),
        h1="How we measure",
        lead=("Every number we publish comes from our own measurement, inside a stated window, "
              "with a method anyone can repeat. This page lists what we count, the rules we "
              "publish by and what falls outside our work. "
              '<span id="version">%s</span>.' % METHODE),
        body="""
%s
<section><h2>Where do the numbers come from?</h2>
<p>We measure ourselves, from full nodes we run or from our own header clients connected directly to network peers. Each report says which. We do not publish their addresses, hostnames or locations, so nobody can tune a network around our measurement.</p>
<p>Third party explorers serve as a cross check, never as the source of a published number.</p>
</section>
<section><h2>What is a measurement window?</h2>
<p>Each measurement has a fixed start and end in UTC, agreed before it starts. Before and after comparisons use two windows of the same length. Every published number names its window and the method version it was counted with.</p>
</section>
<section><h2>What do we count?</h2>
<ul class="list">
<li><b>Blocks per second and per minute.</b></li>
<li><b>Block time distribution.</b> Median, p90, p99 and the longest gap between two blocks.</li>
<li><b>Transactions per minute.</b></li>
<li><b>Confirmation and acceptance time.</b> From first sight of a transaction to its first block, and to the depth the network counts as final.</li>
<li><b>Fees.</b> Per transaction and per block.</li>
<li><b>Stale and orphaned blocks.</b> The stale block rate in %% of all blocks seen.</li>
<li><b>Propagation delay.</b> The gap between the first and the last of our measurement points to see a block.</li>
<li><b>Difficulty adjustment.</b> How fast difficulty follows a change in hashrate.</li>
</ul>
</section>
%s
<section><h2>What are the rules we publish by?</h2>
<div class="rules">
<div><h3>No source, no number</h3><p>A number without its window and raw data does not get published. If we counted something ourselves, we show how.</p></div>
<div><h3>What happened, not why</h3><p>A chain shows what the network did. It does not show intent. We report blocks and transactions, readers draw their own conclusions.</p></div>
<div><h3>No price statements</h3><p>No price targets, no buy or sell calls, and no deals that would give us a reason for either.</p></div>
<div><h3>Public results stay free</h3><p>Published measurements and their raw data stay free to read and download.</p></div>
</div>
</section>
<section id="sample-report"><h2>What is in a report?</h2>
<ol class="steps">
<li><b>Summary.</b> The answer in a few sentences, with dates.</li>
<li><b>Window.</b> Start and end in UTC, network, node software versions.</li>
<li><b>Charts and tables.</b> Median, p90, p99 and the longest gap, before and after.</li>
<li><b>Method.</b> The method version used, with any deviation named.</li>
<li><b>Raw data.</b> A CSV with every block and timestamp we counted.</li>
</ol>
<p>%s</p>
</section>
<section><h2>What do we not do?</h2>
<p>We do not review or audit code. We do not audit security. We make no statements about prices. We do not run validators or mine for clients, and we never publish node IPs or hostnames.</p>
</section>
%s
<p class="cta">%s</p>
""" % (zitier_kasten("cite-method", "measurement method version 1", "2026-10-16",
                     "/method#version", verb="published"),
       verfahren_abschnitte(),
       "The first public sample report, Zcash NU7 on testnet, follows on 18 October 2026, 12:00 Berlin time."
       if not ZCASH_OFFEN else
       "The first public sample report is %s, published on 18 October 2026." % a("/zcash-nu7", "Zcash NU7 on testnet"),
       faq_html(m_faq), contact_button()),
        faqs=m_faq,
        schema=[],
    ))

    # 6 independence, kurz und sachlich (Ben, 2.11.2026); korrekturen auf
    # /corrections (Ben, 4.11.2026)
    S.append(dict(
        datei="independence.html", pfad="/independence", og="independence", lastmod=KORR_STAND,
        title="Our independence rules | PulseHawk",
        desc=("Five rules for every PulseHawk measurement. Data published whatever the result, "
              "paid work marked as paid, price fixed in advance, no client tokens."),
        h1="How we stay independent",
        lead=("A measurement is only worth something if the result could have gone the other way. "
              "These rules apply to every report and every paid measurement."),
        body="""
<section id="rules"><h2>What are the rules?</h2>
<ol class="rules-list">
<li>Data is published whatever the result. Clients see a result before publication and can correct facts, not findings.</li>
<li>Paid measurements are marked as paid, on the report and on its page.</li>
<li>The price never depends on the result. It is set in the offer, before the first block is counted.</li>
<li>We hold no client tokens. A payment in a client's own token is converted when it arrives.</li>
<li>Corrections are public and dated, on our %s page.</li>
</ol>
</section>
<section id="funding"><h2>How is PulseHawk funded?</h2>
<p>PulseHawk is run by Vizora Digital UG (haftungsbeschränkt). It is funded by fees for paid measurements.</p>
</section>
<section id="corrections"><h2>Where are corrections listed?</h2>
<p>Every correction to a published page gets a dated entry on our %s page, with what was wrong, the corrected text and who reported it. Our forecasts are scored against the result on our %s.</p>
</section>
<p>The rules for every report type are in the %s.</p>
%s
""" % (a("/corrections", "corrections"), a("/corrections", "corrections"), a("/track-record", "track record"),
       a("/standard/", "PulseHawk Measurement Framework"),
       zitat_abschnitt(lies_zitate(), sid="cited-by")),
        faqs=[],
        schema=["ARTICLE:2026-10-16:%s" % KORR_STAND],
    ))

    # PH-UR-2026-002, follow-up nach 30 tagen (Ben 1.12.2026)
    if os.path.isfile(os.path.join(REPO, FOLLOWUP_DATEI)):
        sys.path.insert(0, HERE)
        import report_waechter as rw
        with open(os.path.join(REPO, FOLLOWUP_DATEI), encoding="utf-8") as fh:
            fu = json.load(fh)
        with open(os.path.join(REPO, FOLLOWUP_CSV), "rb") as fh:
            fu_sha = hashlib.sha256(fh.read()).hexdigest()
        S.append(dict(
            datei="reports/zcash-nu7-30-days.html", pfad="/reports/zcash-nu7-30-days", og="standard", lastmod=fu["published"],
            # css der report-seiten, sonst schiebt der befehlsblock "reproduce this" die seite breit (11.12.2026)
            css=rw.REPORT_CSS,
            title="Zcash NU7 after 30 days, PH-UR-2026-002 | PulseHawk",
            desc=("Zcash mainnet 30 days before and after NU7. Block intervals, waits for 1 to 130 confirmations, "
                  "orphaned blocks and peers, counted beside computed."),
            h1="Zcash NU7 after 30 days, follow-up report",
            lead=("PulseHawk follow-up report PH-UR-2026-002 to PH-UR-2026-001, with the definitions of specification v1.0. "
                  "We count Zcash mainnet over 30 days on each side of the NU7 (ZIP 259) activation, from our own headers and listener."),
            body=followup_seite(fu, fu_sha),
            faqs=[],
            schema=["ARTICLE:%s:%s" % (fu["published"], fu["published"])],
            vier=dict(titel="Zcash NU7 after 30 days, follow-up report", kennung="PH-UR-2026-002",
                      stichtag=stichtag(*(r["window"]["to_utc"] for r in datiert.lade(datiert.REPORTS)["reports"]
                                          if r["path"] == "/reports/zcash-nu7-30-days"))),
        ))

    # wochenberichte, zcash und bitcoin cash (Ben 20.11.2026), je datei in data/weekly eine seite
    for name in sorted(os.listdir(os.path.join(REPO, "data", "weekly"))):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(REPO, "data", "weekly", name), encoding="utf-8") as fh:
            woche = json.load(fh)
        tag = name[:-5]
        neu2 = woche.get("format", 1) >= 2
        S.append(dict(
            datei="weekly/%s.html" % tag, pfad="/weekly/%s" % tag, og="standard", lastmod=woche["published"],
            title="Weekly report %d, Zcash and Bitcoin Cash | PulseHawk" % woche["number"],
            # ohne mainnet-daten nennt die beschreibung kein mainnet (Ben 6.12.2026)
            desc=(("Zcash orphaned blocks and confirmation waits, Bitcoin Cash chipnet waits up to 120 blocks, "
                   "and mainnet waits counted beside computed, every gap named.") if neu2 and woche.get("bch_mainnet") else
                  ("Zcash orphaned blocks, confirmation waits and Zebra versions, Bitcoin Cash chipnet waits up to 120 "
                   "blocks, counted by our listeners, every gap named.") if neu2 else
                  ("Zcash orphaned blocks and block intervals, Bitcoin Cash chipnet waits for 1, 3, 6 and 12 "
                   "confirmations, counted by our listeners, with every gap named.")),
            h1="Weekly report %d, Zcash and Bitcoin Cash" % woche["number"],
            lead=("What two networks did in the week to %s, counted from our own headers and listeners. "
                  "Every number names its window, and every gap in our data is listed." % datiert.lang(woche["published"])),
            body=woche_seite2(woche) if neu2 else woche_seite(woche),
            faqs=[],
            schema=["ARTICLE:%s:%s" % (woche["published"], woche["published"])],
            # stichtag ist das ende des spaetesten fensters der datei
            vier=dict(titel="Weekly report %d, Zcash and Bitcoin Cash" % woche["number"],
                      stichtag=stichtag(*re.findall(r'"to_utc": "([^"]+)"', json.dumps(woche)))),
        ))

    # /reports/, uebersicht aus data/reports.json und data/measurements.json
    # (Ben, 11.11.2026). Eine neue veroeffentlichung ist ein neuer eintrag dort.
    reps_alle = sorted(datiert.lade(datiert.REPORTS)["reports"], key=lambda r: r["published"], reverse=True)
    S.append(dict(
        datei="reports/index.html", pfad="/reports/", og="standard",
        lastmod=max([r["published"] for r in reps_alle] + [m["published"] for m in mess]),
        title="Reports and measurements | PulseHawk",
        desc=("Every PulseHawk report and measurement with its window, date and raw data. Each report "
              "follows a published method version and names its CSV with sha256."),
        h1="Reports and measurements",
        lead=("Every report follows a published method version and comes with its raw data. Every number "
              "carries the window it was counted over and the date it was published."),
        css=HOME_CSS_DATIERT,
        body="""
<section id="reports"><h2>Which reports have we published?</h2>
%s
</section>
<section id="measurements"><h2>Which other measurements can you read?</h2>
<div class="dgrid">%s</div>
</section>
<section id="weekly"><h2>Which weekly reports have we published?</h2>
<p>Every week we publish what Zcash mainnet and Bitcoin Cash did, with every gap in our data named.</p>
<ul class="list">%s</ul>
</section>
<p>How we count is on %s. The rules for every report type are in the %s.</p>
""" % ("".join(datiert.report_karte(r, a).replace("Latest report, ", "Report ", 1) if i else datiert.report_karte(r, a)
               for i, r in enumerate(reps_alle)),
       "".join(datiert.messung_karte(m, a) for m in mess),
       "".join("<li>%s, published %s</li>" % (a(w["pfad"], E(w["titel"])), datiert.lang(w["published"])) for w in wochen_liste()),
       a("/method", "our method page"), a("/standard/", "PulseHawk Measurement Framework")),
        faqs=[],
        schema=[{"@type": "CollectionPage", "@id": SITE + "/reports/#page", "url": SITE + "/reports/",
                 "name": "Reports and measurements", "isPartOf": {"@id": ORG_ID},
                 "dateModified": schema_zeit(max(r["published"] for r in reps_alle)),
                 "hasPart": [{"@type": "Dataset", "name": r["title"], "identifier": r["id"],
                              "url": SITE + r["path"], "datePublished": schema_zeit(r["published"])}
                             for r in reps_alle]}],
    ))

    # 6a track record, 6b corrections, 6c about (Ben, 4.11.2026)
    tr = lies_track_record()
    tr_schaetz = sorted((e for e in tr if e["art"] == "estimate"), key=lambda e: e["estimate"]["as_of"])
    tr_vergl = [e for e in tr if e["art"] == "comparison"]
    tr_zahl = {st: sum(e["status"] == st for e in tr) for st in TR_STATUS}
    # die rubrik ist leer, seit TE-001 nicht mehr auf der seite steht; lies_te
    # prueft die datei trotzdem, ein spaeterer eintrag faellt sonst nicht auf
    if lies_te():
        raise SystemExit("data/track-record-events.json hat eintraege, die seite zeigt seit 21.12.2026 nur den umzugssatz")
    S.append(dict(
        datei="track-record.html", pfad="/track-record", og="method", lastmod=TR_STAND,
        title="Track record of our forecasts | PulseHawk",
        desc=("Every PulseHawk forecast and comparison, scored against the counted result. "
              "With link, date, our value, the window, deviation and status for each entry."),
        h1="Track record",
        lead=("Every forecast we publish, and every comparison of our count with a published value, "
              "gets an entry here. Each entry links the place it was first published, with its date, "
              "and stays open until there is a counted result."),
        css=TR_CSS,
        body="""
<section id="scoring"><h2>How is an entry scored?</h2>
<ul class="list">
<li><b>In band.</b> For a forecast, the counted result fell inside the 90%% band we published. For a comparison, the published value lies inside the 95%% interval of our count.</li>
<li><b>Outside.</b> The result fell outside. For a comparison this is a finding about the network, which did not run at its published value.</li>
<li><b>Open.</b> There is no counted result yet. An open entry never shows a result.</li>
<li><b>Interval score.</b> For each scored forecast, the width of its band plus 20 times the distance by which the block missed a 90%% band, after Gneiting and Raftery (2007). Lower is better, and a forecast inside its band scores its width.</li>
</ul>
<p>The list has %d entries, %d in band, %d outside and %d open. Entries are never removed. A mistake in an entry is fixed on our %s page.</p>
</section>
<section id="estimates"><h2>Our forecasts</h2>
<div class="trl">%s</div>
</section>
<section id="comparisons"><h2>Our count against a published value</h2>
<div class="trl">%s</div>
</section>
<section id="protocol-events"><h2>Scheduled protocol events</h2>
<p>%s</p>
</section>
<p>How each number is counted is on %s, under the method IDs named in each entry.</p>
""" % (len(tr), tr_zahl["in band"], tr_zahl["outside"], tr_zahl["open"], a("/corrections", "corrections"),
       "".join(tr_eintrag(e) for e in tr_schaetz), "".join(tr_eintrag(e) for e in tr_vergl),
       E(TE_UMZUG_SATZ),
       a("/method#method-ids", "our method page")),
        faqs=[],
        schema=["ARTICLE:%s:%s" % (GLAUB_STAND, TR_STAND)],
    ))

    korr = lies_korrekturen()
    S.append(dict(
        datei="corrections.html", pfad="/corrections", og="independence", lastmod=KORR_STAND,
        title="Corrections | PulseHawk",
        desc=("Every correction to a PulseHawk page, dated. What was wrong, the corrected "
              "text and who reported it. Found an error? Write to us and we add it here."),
        h1="Corrections",
        lead=("Every correction to a published page or post gets a dated entry here, newest first. "
              "Entries are never removed."),
        css=TR_CSS,
        body="""
<section id="log"><h2>Which corrections have we made?</h2>
<p id="te-001">%s</p>
<div class="trl">%s</div>
</section>
<section id="report"><h2>How do I report an error?</h2>
<p>Write to %s with the page and what you think is wrong. If we correct it, the entry names you as the reporter, with the public name you choose, or PulseHawk if you prefer.</p>
<p>How our own forecasts turned out is on our %s.</p>
</section>
""" % (E(TE_UMZUG_SATZ), "".join(korrektur_eintrag(len(korr) - i, e) for i, e in enumerate(korr)),
       a("mailto:" + KONTAKT_MAIL, E(KONTAKT_MAIL)), a("/track-record", "track record")),
        faqs=[],
        schema=["ARTICLE:%s:%s" % (GLAUB_STAND, max([KORR_STAND] + [e["date"] for e in korr]))],
    ))

    about_schema = [{"@type": "AboutPage", "@id": SITE + "/about#page", "url": SITE + "/about",
                     "name": "About PulseHawk", "about": {"@id": ORG_ID},
                     "dateModified": schema_zeit(ABOUT_STAND)}]
    gruender = ""
    if GRUENDER == "GRUENDER":
        print("warnung: /about ohne gruender, GRUENDER ist noch der platzhalter (Ben entscheidet)")
    else:
        about_schema.append({"@type": "Person", "@id": SITE + "/about#founder", "name": GRUENDER,
                             "jobTitle": "Founder", "worksFor": {"@id": ORG_ID},
                             "image": SITE + GRUENDER_BILD})
        about_schema[0]["mainEntity"] = {"@id": SITE + "/about#founder"}
        if not os.path.exists(os.path.join(REPO, GRUENDER_BILD.lstrip("/"))):
            raise SystemExit("portraet fehlt %s" % GRUENDER_BILD)
        gruender = ('<div class="founder" id="founder"><img src="%s" width="200" height="200" '
                    'alt="%s, founder of PulseHawk"><div><p class="fname">%s</p>'
                    '<p>Founder of PulseHawk</p></div></div>\n'
                    % (GRUENDER_BILD, E(GRUENDER, quote=True), E(GRUENDER)))
    S.append(dict(
        datei="about.html", pfad="/about", og="home", lastmod=ABOUT_STAND,
        css=ABOUT_CSS,
        title="About PulseHawk",
        desc=("Who runs PulseHawk and who pays us. Fees for paid measurements, the price fixed "
              "before the first block, no tokens held. We measure, others decide."),
        h1="About PulseHawk",
        lead="PulseHawk measures how blockchains behave and reports what it counted. Others decide what follows from it.",
        body="""
<section id="who"><h2>Who runs PulseHawk?</h2>
%s<p>PulseHawk is a brand of Vizora Digital UG (haftungsbeschränkt), Düsseldorf, Germany. Reach us at %s. The legal details are in our %s.</p>
</section>
<section id="paid"><h2>Who pays us?</h2>
<ul class="list">
<li>Our income is fees for paid measurements. A paid measurement is marked as paid.</li>
<li>We hold no tokens of the networks we measure. A payment in a client's own token is converted when it arrives.</li>
<li>The price is fixed in the offer, before the measurement starts, and never depends on the result.</li>
<li>A result of “did not pass” is a valid result. It is published like any other.</li>
</ul>
</section>
<section id="role"><h2>What is our role?</h2>
<p>We measure and report, others decide. A report says what we counted, in which window and with which method. Whether an upgrade ships, a grant is paid or a claim holds is for the people who asked.</p>
</section>
<section id="check"><h2>Where can you check our work?</h2>
<ul class="list">
<li>%s, with a fixed ID for each way of counting.</li>
<li>%s, every forecast scored against the counted result.</li>
<li>%s, every correction, dated.</li>
<li>%s, the code to repeat our counts.</li>
</ul>
</section>
""" % (gruender, a("mailto:" + KONTAKT_MAIL, E(KONTAKT_MAIL)), a("/impressum.html", "Impressum"),
       a("/method", "Our method"), a("/track-record", "Our track record"), a("/corrections", "Our corrections"),
       a("https://github.com/pulsehawk/methods", "github.com/pulsehawk/methods")),
        faqs=[],
        schema=about_schema,
    ))

    # 7 upgrades. Tabellen kommend, wartend und aktiviert, damit kein Abschnitt
    # ueber 250 Woerter kommt (16.11.2026). Jede Zeile hat ihr eigenes
    # Pruefdatum in data/upgrades.json, die Seite nennt nur die letzte Aenderung.
    u_faq = [
        ("Why does an upgrade show not set?",
         "Because the project has not announced a date or block height yet. The calendar only shows dates the project itself has published."),
        ("How often is the calendar updated?",
         "When a source changes. The date each entry was checked is part of the data, and the page shows when it last changed."),
    ]
    # vergangene termine ohne bestaetigung stehen in einem eigenen abschnitt,
    # nicht unter "coming" (Ben, 21.12.2026)
    # der kalender zeigt nur Bitcoin Cash und Zcash (Ben, 21.12.2026); die
    # anderen eintraege bleiben in data/upgrades.json, stehen aber nicht online
    up_kal = [e for e in up if e["chain"] in KALENDER_KETTEN]
    up_offen = [e for e in up_kal if e["status"] != "activated"]
    up_wartend = [e for e in up_offen if upgrade_stand(e)[0] == WARTET]
    up_kommend = [e for e in up_offen if upgrade_stand(e)[0] != WARTET]
    up_wartet_html = ("""<section id="awaiting"><h2>Which upgrades await confirmation?</h2>
<p>The scheduled time of these upgrades has passed, but the project has not confirmed the activation yet. An entry moves to the activated table once a source from the project confirms it.</p>
%s
</section>
""" % kalender_tabelle(up_wartend)) if up_wartend else ""
    S.append(dict(
        datei="upgrades.html", pfad="/upgrades", og="upgrades", lastmod=up_stand,
        title="Network upgrade calendar | PulseHawk",
        desc=("Network upgrade calendar for Bitcoin Cash and Zcash. Testnet and mainnet "
              "dates, status and the official source for every entry, checked and dated."),
        h1="Network upgrade calendar",
        lead=("Every scheduled change on Bitcoin Cash and Zcash, each with the official source it "
              "comes from. A date shows as not set until the project announces one. Last "
              "updated on %s." % lang(up_stand)),
        body="""
<section><h2>Which upgrades are coming?</h2>
%s
<p class="note">%d entries on this page, last updated on %s. Around marks an approximate date, for example from an announced block height. Measured by us means we measured that upgrade ourselves and a case page follows.</p>
</section>
%s<section><h2>Which upgrades have activated?</h2>
%s
</section>
<section><h2>How does an upgrade get on this calendar?</h2>
<p>Only with a source from the project itself, a specification, release notes or an official announcement. Each entry keeps the date its source was last checked, and a changed date replaces the old one on the same row.</p>
</section>
<section><h2>Want an upgrade measured?</h2>
<p>We measure readiness before activation and report what changed after it. See %s.</p>
</section>
%s
<p class="cta">%s</p>
""" % (kalender_tabelle(up_kommend), len(up_kal), lang(up_stand), up_wartet_html,
       kalender_tabelle([e for e in up_kal if e["status"] == "activated"]),
       a("/upgrade-monitoring", "upgrade readiness"), faq_html(u_faq), contact_button()),
        faqs=u_faq,
        schema=["ARTICLE:2026-10-16:%s" % up_stand],
    ))

    # 8 zcash nu7, endzahlen vom 18.10.2026 (Ben). Alle Zahlen sind eigene
    # Messung; "expected" ist eine ideale Kette mit 25 s Mittel (Exponential-
    # verteilung): Median 25 ln2, p90 25 ln10, p99 25 ln100, ueber 75 s e^-3,
    # ueber 150 s e^-6, laengste Luecke etwa 25 (ln n + 0,577).
    pdf = os.path.exists(os.path.join(REPO, ZCASH_PDF))
    csv = os.path.exists(os.path.join(REPO, ZCASH_CSV))
    # Abschnitt aus #29, hier im Generator, damit ein Neubau ihn nicht loescht.
    # Darunter die Lizenzzeile (Ben, 22.10.2026). Die CSV selbst bleibt reine
    # Daten mit einer Spaltenzeile, ohne Kopftext.
    dl_teile = []
    if csv:
        dl_teile.append(
            '<p>The file comes from our own header client, which fetched every block header '
            'directly from testnet peers over P2P, checked the hash linkage and the proof of '
            'work against nBits, and compared 500 hashes with two further Zebra peers. It does '
            'not check block contents or Equihash solutions, and it does not come from nodes '
            'of our own.</p>\n<ul class="list">\n'
            '<li><b>height</b> is the block height on the Zcash testnet, from 4,465,026 to '
            '4,514,228.</li>\n'
            '<li><b>timestamp</b> is the block header timestamp in Unix seconds, which count '
            'in UTC.</li>\n'
            '<li><b>interval_s</b> is that timestamp minus the timestamp of the parent block, '
            'in seconds. It stays empty for 4,465,026, because the first counted interval is '
            'that of 4,465,027.</li>\n</ul>\n'
            '<p class="cta"><a class="btn" href="/%s" '
            'download>Download CSV, 49,203 blocks, about 1 MB</a></p>\n'
            '<p class="small">Data from PulseHawk, licensed CC BY 4.0. Cite as PulseHawk '
            '(2026), Zcash NU7 testnet block intervals, cut-off 18 October 2026.</p>\n'
            '<p class="src" style="overflow-wrap:anywhere">Our own measurement, Zcash NU7 '
            'testnet, headers from testnet peers, blocks 4,465,026 to 4,514,228, snapshot 18 '
            'October 2026, 06:00 UTC. SHA-256 %s.</p>' % (ZCASH_CSV, ZCASH_CSV_SHA256))
    if pdf:
        dl_teile.append('<p class="cta">%s</p>' % a("/" + ZCASH_PDF, "Download the sample report (PDF)",
                                                   "btn"))
    downloads = ('<section id="download"><h2>Download the raw intervals</h2>\n%s\n</section>'
                 % "\n".join(dl_teile)) if dl_teile else ""
    # CSV-zeile im zitierkasten, mit derselben klasse wie der download-knopf,
    z_csv = ('<a href="/%s" download>Download the CSV</a>, '
             '49,203 blocks up to 18 October 2026, licensed CC BY 4.0.' % ZCASH_CSV) if csv else ""
    quelle = ('<p class="src">Our own measurement, Zcash NU7 testnet, headers from testnet '
              'peers, blocks 4,465,026 to 4,514,228, snapshot 18 October 2026, 06:00 UTC.</p>')
    # messunsicherheit, methoden und reproduce (Ben, 4.11.2026)
    sys.path.insert(0, HERE)
    import report_waechter as rw
    zi = testnet_intervalle() if csv else None
    unc_test = ('<p class="unc">Measurement uncertainty. The interval column is the 95% range of each value, '
                'from rank statistics, the standard error or a Wilson interval. Header times are whole seconds '
                'set by the miners.</p>')
    unc_orph = ('<p class="unc">Measurement uncertainty. The 95%% Wilson interval for 5 of 780 is %s to %s%%. '
                'A block our listener never heard of is not counted, so the share is a lower bound for what the '
                'whole network saw.</p>' % tuple("%.2f" % x for x in anteil95(5, 780)))
    z_stand = lies_mainnet_stand()
    z_fakten, z_mainnet, z_faq_akt, z_faq_zeit, z_mod = zcash_mainnet_teile(z_stand)
    z_faq = [
        ("When did Zcash NU7 activate?",
         z_faq_akt or "At block 3,543,405 on mainnet, the height fixed in Zebra 7.0.0."),
        ("What is the Zcash block time after NU7?",
         "The block target spacing dropped from 75 s to 25 s with NU7, per ZIP 218. On the testnet "
         "after NU7 we counted a mean of 23.68 s and a median of 17.0 s over 49,202 intervals, "
         "4 to 18 October 2026." + z_faq_zeit),
        ("How long do 500 blocks take after NU7?",
         "At exactly 25 s, 500 blocks take 12,500 s, about 3.5 hours, computed. On the testnet after "
         "NU7 we counted a median of 3.46 hours for 500 consecutive blocks, 4 to 18 October 2026. "
         "At the old 75 s target they take about 10.4 hours, computed."),
        ("Did the NU7 testnet hit 25 second blocks?",
         "Yes, close to it. Over 49,202 intervals from 4 to 18 October 2026 we counted a mean of "
         "23.68 s against the 25 s target, about 5% faster, and a median of 17.0 s against 17.3 s "
         "computed for an ideal 25 s chain."),
    ]
    S.append(dict(
        datei="zcash-nu7.html", pfad="/zcash-nu7", og="zcash-nu7", lastmod=z_mod,
        title="Zcash NU7 block times, expected vs counted | PulseHawk",
        desc=(("Zcash NU7 activated at block 3,543,405 on 6 November 2026 and cut the block time from 75 s "
               "to 25 s. First mainnet numbers and testnet block times, counted.")
              if z_stand and z_stand.get("nach_nu7") else
              ("Zcash NU7 activates at block 3,543,405 and cuts the block time from 75 s to 25 s. "
               "Our forecast, mainnet and testnet block times counted, 500 block spans.")),
        h1="Zcash NU7 block times, expected and counted",
        lead=(("Zcash NU7 cut the block target spacing from 75 s to 25 s, per ZIP 218. On mainnet it activated "
               "at block 3,543,405, per ZIP 259, with a header time of %s, counted. On the testnet after NU7 we "
               "counted a median interval of 17.0 s over 49,202 intervals from 4 to 18 October 2026, close to an "
               "ideal 25 s chain." % utc_lang(z_stand["nach_nu7"]["erster_nu7_block_utc"]))
              if z_stand and z_stand.get("nach_nu7") and z_stand["nach_nu7"].get("erster_nu7_block_utc") else
              ("Zcash NU7 cuts the block target spacing from 75 s to 25 s, per ZIP 218. On mainnet it activates "
               "at block 3,543,405, per ZIP 259. On the testnet after NU7 we counted a median interval of 17.0 s "
               "over 49,202 intervals from 4 to 18 October 2026, close to an ideal 25 s chain.")),
        css=ZCASH_FACTS_CSS + REPRO_CSS,
        body="""
%s
%s
<section id="testnet"><h2>Does NU7 hit 25 second blocks on testnet?</h2>
<p>Yes. The mean interval was 23.68 s, so blocks came about 5%% faster than the target. The median of 17.0 s is what a 25 s chain should show, because most blocks arrive early and a few arrive late.</p>
<div class="tablewrap"><table class="nums"><thead><tr><th scope="col">Block interval</th><th scope="col">Counted</th><th scope="col">95%% interval</th><th scope="col">Computed at 25 s</th></tr></thead><tbody>
<tr id="mean"><td class="c">Mean</td><td>23.68 s</td><td>%s</td><td>25 s</td></tr>
<tr id="median"><td class="c">Median</td><td>17.0 s</td><td>%s</td><td>17.3 s</td></tr>
<tr id="p90"><td class="c">p90</td><td>52 s</td><td>%s</td><td>57.6 s</td></tr>
<tr id="p99"><td class="c">p99</td><td>109 s</td><td>%s</td><td>115.1 s</td></tr>
<tr id="over-75s"><td class="c">Over 75 s</td><td>3.59%%</td><td>%s</td><td>4.98%%</td></tr>
<tr id="over-150s"><td class="c">Over 150 s</td><td>0.203%%</td><td>%s</td><td>0.248%%</td></tr>
<tr id="longest-gap"><td class="c">Longest gap</td><td>451 s</td><td>single value</td><td>about 284 s</td></tr>
</tbody></table></div>
<p class="note">Computed means an ideal chain with a 25 s mean, where intervals follow an exponential distribution.</p>
%s
%s
%s
%s
</section>
<section id="slow-blocks"><h2>How often is a block slower than the old 75 s target?</h2>
<p>In 3.59%% of intervals, against 4.98%% for an ideal 25 s chain. Before NU7 the target itself was 75 s. Gaps over 150 s came in 0.203%% of intervals, against 0.248%% expected.</p>
<p>The longest gap was 451 s, longer than the roughly 284 s an ideal chain would show over the same number of blocks. No block timestamp went backwards.</p>
%s
<p class="unc">Measurement uncertainty. The 95%% intervals for both shares are in the table above. The longest gap is a single counted value.</p>
%s
</section>
<section id="difficulty"><h2>How fast does difficulty follow hashrate?</h2>
<p>We found 6 hashrate jumps of 2x or more, and 5 of them caught up. The other one was followed by the next jump 200 blocks later, before it could catch up. For those five the difficulty came within ±15 %% of the new level after a median of 960 blocks, or about 2.7 hours when measured in time, and the longest catch-up took 1,839 blocks.</p>
%s
<p class="unc">Measurement uncertainty. Five catch-ups are too few for an interval, so the median of 960 blocks is a single counted value. Difficulty is read from the nBits field of each header and is exact.</p>
%s
</section>
<section id="confirmations"><h2>How long do confirmations take?</h2>
<p>Thirty blocks at 25 s spanned a median of 730 s and a p99 of 1,187 s. For perfect 25 s blocks the p99 would be about 1,105 s, so the measured value sits above that, partly because of the hashrate jumps (1,154 s without the windows around them), and still well below the 1,409 s for ten blocks at 75 s.</p>
%s
<p class="unc">Measurement uncertainty. Spans of 30 blocks overlap and are not independent, so they get no sample interval. Each span carries the whole second resolution of two header times.</p>
%s
</section>
<section id="orphaned"><h2>How many blocks were orphaned?</h2>
<p>From 17 October 2026, 14:51 to 20:21 UTC our listener recorded every block announced to it. Five of the 780 did not land in the chain, 0.64%%, and each of them at depth 1.</p>
<p class="src">Our own listener, Zcash NU7 testnet, window 17 October 2026, 14:51 to 20:21 UTC.</p>
%s
%s
</section>
<section><h2>How we measured</h2>
<p>Our own header client followed the Zcash testnet from the activation of NU7 (ZIP 259) at block 4,465,026 to block 4,514,228, the snapshot of 18 October 2026, 06:00 UTC, fetching headers directly from testnet peers and checking hash linkage and proof of work. That is 49,203 blocks. We checked 500 of them against two Zebra peers, and all 500 hashes matched, so we saw no fork in the blocks we compared.</p>
<p>Intervals come from consecutive block timestamps. Method in %s, version 1.</p>
</section>
%s
%s
%s
<p class="cta">%s</p>
""" % (z_fakten, z_mainnet, *zi_zellen(zi), quelle, unc_test, rw.verfahren_html(["PH-M-001"]),
       zitier_kasten("cite-zcash", "Zcash NU7 testnet block intervals", "2026-10-18",
                     "/zcash-nu7#mean", csv=z_csv),
       quelle, rw.verfahren_html(["PH-M-001"]), quelle, rw.verfahren_html(["PH-M-001"]),
       quelle, rw.verfahren_html(["PH-M-001"]), unc_orph, rw.verfahren_html(["PH-M-002", "PH-M-005"]),
       a("/method", "How we measure"), rw.reproduzieren_html(rw.lies_reproduzieren("zcash-nu7")), downloads,
       faq_html(z_faq), contact_button("Request a measurement for your upgrade")),
        faqs=z_faq,
        schema=["ARTICLE:2026-10-18:%s" % z_mod, {
            "@type": "Dataset",
            "name": "Zcash NU7 testnet block intervals",
            "description": ("Block intervals on the Zcash testnet from the NU7 activation at "
                            "block 4,465,026 to block 4,514,228, 49,203 blocks, measured by "
                            "PulseHawk from testnet block headers, snapshot 18 October 2026 06.00 UTC. Mean, "
                            "median, p90, p99, share over 75 s and 150 s, longest gap, "
                            "difficulty response and orphaned blocks."),
            "url": SITE + "/zcash-nu7",
            "creator": {"@id": ORG_ID},
            "isAccessibleForFree": True,
            "license": "https://creativecommons.org/licenses/by/4.0/",
            "datePublished": schema_zeit("2026-10-18"),
            "temporalCoverage": "2026-10-04T18:21:45Z/2026-10-18T05:59:48Z",
            "dateModified": schema_zeit("2026-10-18"),
            "measurementTechnique": ("Own header client fetching headers directly from testnet "
                                     "peers over P2P, hash linkage and proof of work checked, "
                                     "timestamps of consecutive blocks, 500 hashes compared "
                                     "with two Zebra peers"),
            "variableMeasured": ["block interval", "difficulty", "orphaned blocks"],
            "keywords": ["zcash nu7 block time", "zcash 25 second blocks", "nu7 testnet"],
            # die CSV erst, wenn sie unter reports/ liegt
            **({"distribution": {"@type": "DataDownload", "encodingFormat": "text/csv",
                                 "contentUrl": SITE + "/" + ZCASH_CSV}} if csv else {}),
        }],
        noindex=not ZCASH_OFFEN,
        # stichtag ist der juengste mainnet-stand, sonst der testnet-schnitt
        vier=dict(titel="Zcash NU7 block times, expected and counted",
                  stichtag=stichtag("2026-10-18", z_stand and z_stand["bereich"]["bis_utc"])),
    ))

    # 8b feste stufen je upgrade (Ben, 21.12.2026): /zcash-nu7 bekommt den
    # abschnitt oben, /zcash-nu8 und /bitcoin-cash-2027 sind neu.
    heute_iso = datiert.heute().isoformat()
    tag = datetime.timedelta(days=1)
    reps = {r["id"]: r for r in datiert.lade(datiert.REPORTS)["reports"]}
    up_id = {e["id"]: e for e in up}
    tr_alle = lies_track_record()
    nu7_prog = sorted((x for x in tr_alle if x["art"] == "estimate" and "3,543,405" in x["subject"]),
                      key=lambda x: x["published"])
    u7 = up_id["zcash-nu7-mainnet"]
    r1, r2 = reps["PH-UR-2026-001"], reps["PH-UR-2026-002"]
    nu7_stufen = {
        "forecast": "%d forecasts for block 3,543,405, published %s to %s, %d of them in band, see %s." % (
            len(nu7_prog), lang(nu7_prog[0]["published"]), lang(nu7_prog[-1]["published"]),
            sum(x["status"] == "in band" for x in nu7_prog), a("/track-record#estimates", "our track record")),
        "activation": "%s, %s, see %s." % (lang(u7["date"]), E(u7["time_note"]), a(r1["path"], E(r1["id"]))),
        "24h": "No separate count for this stage. %s counts the blocks up to %s." % (
            a(r1["path"], E(r1["id"])), utc_lang(r1["window"]["to_utc"].replace("T", " ").rstrip("Z"))),
        "7d": "No separate count for this stage.",
        "30d": "%s, %s, published %s." % (a(r2["path"], E(r2["id"])), E(r2["title"]), lang(r2["published"])),
    }
    z_seite = next(x for x in S if x["datei"] == "zcash-nu7.html")
    z_seite["body"] = "\n" + stufen_html(nu7_stufen) + z_seite["body"]
    z_seite["css"] = z_seite.get("css", "") + STUFEN_CSS

    # /zcash-nu8, erster fall des musters. Zahlen aus der csv im repo.
    n8 = nu8_zaehlung()
    n8_tag = n8["zeit"].date()
    n8_prog = [x for x in tr_alle if "3,685,000" in x["subject"]]
    n8_24, n8_7 = nu8_stufe("24h"), nu8_stufe("7d")
    # jede gezaehlte stufe zaehlt fuer die frische der startseite (datiert.STUFEN_DATEIEN, Ben 24.12.2026)
    fehlt_ = [x[0] for x in NU8_STUFEN_DATEIEN.values() if x[0] not in datiert.STUFEN_DATEIEN]
    weg_ = [x for x in datiert.STUFEN_DATEIEN if not os.path.isfile(os.path.join(REPO, x))]
    if fehlt_ or weg_:
        raise SystemExit("datiert.STUFEN_DATEIEN passt nicht zu den stufen, fehlt %s, datei fehlt %s" % (fehlt_, weg_))
    v, nach = n8["davor"], n8["danach"]
    n8_akt = ("Block 3,685,000 on %s by header time, counted. Median of the 100 intervals before %.1f s and "
              "after %.1f s, counted, against %.1f s computed for an ideal 25 s chain."
              % (utc_zeit(n8["zeit"]), v["median"], nach["median"], n8["ideal"]))
    nu8_stufen = {
        "forecast": ("%d forecasts, see %s." % (len(n8_prog), a("/track-record", "our track record"))) if n8_prog
        else "No forecast published for this upgrade.",
        "activation": n8_akt,
        "24h": '%s %s' % (n8_24[0], a("#stage-24h", "Counted numbers below.")),
        "7d": '%s %s' % (n8_7[0], a("#stage-7d", "Counted numbers below.")),
        "30d": stufe_offen((n8_tag + 30 * tag).isoformat(), heute_iso),
    }
    n8_csv = (" The data file with all 201 block times is %s." % a(NU8_METHODS_CSV, "in our methods repository")
              if NU8_METHODS_CSV else
              " The data file with all 201 block times follows in our public methods repository and will be linked here.")
    S.append(dict(
        datei="zcash-nu8.html", pfad="/zcash-nu8", og="zcash-nu8", lastmod=NU8_STUFEN_STAND,
        title="Zcash NU8 block times after 7 days, counted | PulseHawk",
        desc=("Zcash NU8 activated at block 3,685,000 on 17 December 2026. Block times and six confirmation "
              "waits after 24 hours and 7 days, counted from our own headers."),
        h1="Zcash NU8, measured independently",
        lead=("Zcash NU8 activated at block 3,685,000, per ZIP 280, with a header time of %s, counted from our "
              "own block headers. This page follows the upgrade through five fixed stages, and each stage shows "
              "only what is in a published file." % utc_zeit(n8["zeit"])),
        css=STUFEN_CSS + REPRO_CSS,
        body="""
%s
<section id="stage-24h"><h2>What did the first 24 hours show?</h2>
<p>%s</p>
<p>%s</p>
</section>
<section id="stage-7d"><h2>What did the first seven days show?</h2>
<p>%s</p>
<p>%s</p>
</section>
<section id="activation"><h2>How did block times change at activation?</h2>
<p>Over the %d intervals up to block 3,685,000 the median was %.1f s, counted. Over the %d intervals after it the median was %.1f s, counted. An ideal chain at the 25 s target spacing of ZIP 218 has a median of %.1f s, computed. The longest interval after activation was %d s, counted.</p>
<p class="unc">Measurement uncertainty. The 95%% range of the median is %d to %d s before and %d to %d s after, from rank statistics. The two ranges overlap, so 100 intervals on each side do not show a change. Header times are whole seconds set by the miners.</p>
<p class="meth">Methods used %s.</p>
</section>
<section id="reproduce"><h2>How can you check these numbers?</h2>
<p>The 100 intervals on each side of block 3,685,000 come from the header times of blocks 3,684,900 to 3,685,100, the 24 hour and 7 day stages from blocks 3,660,834 to 3,709,193 with every height present. Any Zcash node returns these headers by height. Our header client fetched them over the peer network and checked the chaining, the proof of work against the target and the Zebra checkpoints. A wait for six confirmations runs from the header time of the block before the block that holds a payment to the header time of the fifth block after it.%s</p>
</section>
<section><h2>Which source sets the activation height?</h2>
<p>%s sets block 3,685,000 as the NU8 activation height on mainnet. The 30 day stage compares 30 days after activation with the 30 days before, like our %s.</p>
</section>
""" % (stufen_html(nu8_stufen), n8_24[0], n8_24[1], n8_7[0], n8_7[1], v["n"], v["median"], nach["n"], nach["median"], n8["ideal"], nach["max"],
       v["ki"][0], v["ki"][1], nach["ki"][0], nach["ki"][1], a("/method#ph-m-001", "PH-M-001"), n8_csv,
       a(NU8_ZIP, "ZIP 280, Deployment of the NU8 Network Upgrade"),
       a(r2["path"], "follow-up report for NU7")),
        faqs=[],
        schema=["ARTICLE:%s:%s" % (NU8_STUFEN_STAND, NU8_STUFEN_STAND)],
        crumbs=[("Zcash NU8", "/zcash-nu8")],
        vier=dict(titel="Zcash NU8 block times after 7 days, counted", stichtag="2026-12-24"),
    ))

    # /bitcoin-cash-2027. Termin aus data/upgrades.json, aktivierung ueber die
    # median time past; alles weitere offen, mit geplantem datum als estimate.
    b27 = up_id["bch-2027-mainnet"]
    b27_tag = datetime.date.fromisoformat(b27["date"])
    bch_stufen = {
        "forecast": stufe_offen("2027-02-14", heute_iso, art="by").replace("Open, planned by", "Open, forecast band planned by"),
        "activation": ('<span class="offen">Open, expected around %s, an estimate. The first block whose median time '
                       'past reaches %s, %s starts the new rules, per %s.</span>'
                       % (lang(b27["date"]), lang(b27["date"]), E(b27["time_note"].split(" by ")[0]),
                          a(b27["source"], E(b27["source_title"])))),
        "24h": stufe_offen((b27_tag + tag).isoformat(), heute_iso),
        "7d": stufe_offen((b27_tag + 7 * tag).isoformat(), heute_iso),
        "30d": stufe_offen((b27_tag + 30 * tag).isoformat(), heute_iso),
    }
    S.append(dict(
        datei="bitcoin-cash-2027.html", pfad="/bitcoin-cash-2027", og="bitcoin-cash-2027", lastmod=BCH27_STAND,
        title="Bitcoin Cash 2027, block times counted | PulseHawk",
        desc=("Bitcoin Cash in May 2027, followed through five fixed stages from forecast to 30 days. "
              "Each stage shows only what is in a published file, the rest is open."),
        h1="Bitcoin Cash 2027, measured independently",
        lead=("Bitcoin Cash Node v29.2.0 sets the next consensus change of Bitcoin Cash for the first block whose "
              "median time past reaches %s, 12:00 UTC. This page follows it through five fixed stages, and each "
              "stage shows only what is in a published file." % lang(b27["date"])),
        css=STUFEN_CSS,
        body="""
%s
<section><h2>Why does the date depend on median time past?</h2>
<p>Bitcoin Cash starts new rules by the median header time of the last 11 blocks, not by a block height. The exact block is known only when that median reaches the time set in the node software. Until then every date on this page is an estimate.</p>
</section>
<section><h2>Want this counted for you?</h2>
<p>We count block times before and after a change, with our own header client, and publish every number with its date. See %s.</p>
</section>
<p class="cta">%s</p>
""" % (stufen_html(bch_stufen), a("/upgrade-monitoring", "upgrade readiness"), contact_button()),
        faqs=[],
        schema=["ARTICLE:%s:%s" % (BCH27_STAND, BCH27_STAND)],
        crumbs=[("Bitcoin Cash 2027", "/bitcoin-cash-2027")],
    ))

    # karten der startseite, nur Zcash NU7, Zcash NU8 und Bitcoin Cash 2027
    # (Ben, 21.12.2026). Die saetze kommen aus denselben daten wie die stufen.
    def u_karte(kid, titel, pfad, saetze):
        return ('<div class="dkarte dz" id="%s"><h3>%s</h3>%s<p>%s</p></div>'
                % (kid, a(pfad, E(titel)), "".join("<p>%s</p>" % x for x in saetze),
                   a(pfad, "Open the page with all five stages")))
    u_karten = "".join([
        u_karte("u-zcash-nu7", "Zcash NU7", "/zcash-nu7", [
            "Activated at block 3,543,405 on %s, per ZIP 259, counted." % lang(u7["date"]),
            "The 30 day report %s was published on %s." % (E(r2["id"]), lang(r2["published"]))]),
        u_karte("u-zcash-nu8", "Zcash NU8", "/zcash-nu8", [
            "Activated at block 3,685,000 on %s, per ZIP 280, counted." % lang(n8_tag.isoformat()),
            "The 30 day count is open, planned around %s, an estimate." % lang((n8_tag + 30 * tag).isoformat())]),
        u_karte("u-bitcoin-cash-2027", "Bitcoin Cash 2027", "/bitcoin-cash-2027", [
            "Bitcoin Cash Node v29.2.0 sets the next consensus change for the first block whose median time "
            "past reaches %s, 12:00 UTC." % lang(b27["date"]),
            "All five stages are open, the forecast band is planned by %s, an estimate." % lang("2027-02-14")]),
    ])
    start = next(x for x in S if x["datei"] == "index.html")
    if start["body"].count("<!--UPGRADE_KARTEN-->") != 1:
        raise SystemExit("startseite ohne platz fuer die upgrade-karten")
    start["body"] = start["body"].replace("<!--UPGRADE_KARTEN-->", u_karten)

    # 9 die fallseiten zu Kaspa und Alexandria sind entfernt: PulseHawk misst
    # nur noch Bitcoin Cash und Zcash (Ben, 20.12.2026). /cases/kaspa und
    # /cases/alexandria leiten auf /reports/ (WEITERLEITUNGEN).

    # 10 contact
    c_faq = [
        ("What happens after I send the form?",
         "We reply from hello@pulsehawk.io within one business day, with questions or a written offer."),
    ]
    if BREVO_FORM_URL:
        # mit Brevo zaehlt der Tracker das Absenden ueber die Klasse, genau
        # einmal. BREVO_JS schickt das Formular per fetch und zeigt die
        # Erfolgsmeldung hier auf der Seite, statt auf eine Brevo-Seite zu
        # wechseln. Es meldet selbst kein Ereignis, sonst zaehlte es doppelt.
        form_open = ('<form id="kontakt" class="form" method="post" '
                     'action="%s" data-brevo>' % E(BREVO_FORM_URL, quote=True))
    else:
        # ohne Brevo traegt das Formular KEINE Klasse: MAILTO_JS haelt das
        # Absenden an, meldet "Contact Form" selbst und oeffnet das
        # Mailprogramm. Klasse und eigener Aufruf zusammen zaehlten doppelt.
        form_open = ('<form class="form" method="post" '
                     'enctype="text/plain" action="mailto:%s?subject=Measurement%%20request" '
                     'data-mailto="%s">' % (E(KONTAKT_MAIL), E(KONTAKT_MAIL)))
    # kein budget-feld mehr (Ben, 19.12.2026). Die Brevo-Liste kennt BUDGET; das
    # formular schickt einen festen neutralen wert, falls Brevo das feld verlangt.
    BUDGET_FEST = "not asked"
    S.append(dict(
        datei="contact.html", pfad="/contact", og="contact",
        title="Request a measurement | PulseHawk",
        desc=("Request an independent blockchain measurement. Tell us the network, what to "
              "measure and when. We reply to each request by email within one business day."),
        h1="Request a measurement",
        lead=("Three questions and your email. Tell us which network, what you want measured "
              "and when, and we answer with questions or an offer. You can also write to %s."
              % a("mailto:" + KONTAKT_MAIL, E(KONTAKT_MAIL))),
        body="""
<section><h2>What should we measure?</h2>
%s
<label for="f-network">Network</label>
<input id="f-network" name="NETWORK" type="text" maxlength="200" required autocomplete="off" placeholder="Zcash testnet, Bitcoin Cash mainnet">
<label for="f-scope">What to measure</label>
<textarea id="f-scope" name="SCOPE" rows="4" maxlength="200" required placeholder="A TPS claim, a launch week, an upcoming hard fork"></textarea>
<label for="f-when">When</label>
<input id="f-when" name="TIMING" type="text" maxlength="200" required placeholder="Two weeks around a hard fork">
<input type="hidden" name="BUDGET" value="%s">
<label for="f-email">Your email</label>
<input id="f-email" name="EMAIL" type="email" required autocomplete="email">
<input type="text" name="email_address_check" value="" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
<input type="hidden" name="locale" value="en">
<input type="hidden" name="html_type" value="simple">
<button type="submit" class="btn">Send request</button>
<p class="small">We use your details only to answer this request. See %s.</p>
</form>
<div id="f-ok" class="okmsg" role="status" tabindex="-1" hidden><b>Thank you.</b> Your request has arrived. We reply from %s within one business day.</div>
<p id="f-err" class="errmsg" role="alert" hidden>Your request did not go through. Please try again or write to %s.</p>
</section>
<section><h2>Who is your contact?</h2>
<div class="person"><img src="/hawk.png" alt="" width="48" height="51" loading="lazy"><div><b>Your contact</b><br>Ben, founder<br>%s · %s</div></div>
</section>
%s
""" % (form_open, E(BUDGET_FEST, quote=True),
       a("/datenschutz.html", "privacy"), E(KONTAKT_MAIL), a("mailto:" + KONTAKT_MAIL, E(KONTAKT_MAIL)),
       a("https://x.com/pulsehawkio", "x.com/pulsehawkio"),
       a("mailto:" + KONTAKT_MAIL, E(KONTAKT_MAIL)), faq_html(c_faq)),
        faqs=c_faq,
        schema=[],
        script=BREVO_JS if BREVO_FORM_URL else MAILTO_JS,
    ))

    # 12/13 rechtliches, inhalt wie bisher, absender pulsehawk.io
    S.append(dict(
        datei="impressum.html", pfad="/impressum.html", og="home",
        title="Impressum, legal notice | PulseHawk",
        desc="Legal notice for pulsehawk.io under Section 5 DDG. Vizora Digital UG, Düsseldorf.",
        h1="Legal notice",
        lead="Impressum, information required under German law, Section 5 DDG.",
        body=IMPRESSUM % {"mail": a("mailto:" + KONTAKT_MAIL, E(KONTAKT_MAIL))},
        faqs=[], schema=[], noindex=True, legal=True,
    ))
    S.append(dict(
        datei="datenschutz.html", pfad="/datenschutz.html", og="home", lastmod=DATENSCHUTZ_STAND,
        title="Datenschutz, privacy policy | PulseHawk",
        desc="Privacy policy for pulsehawk.io. Hosting, contact form, reach measurement with Cloudflare Web Analytics without cookies.",
        h1="Privacy policy",
        lead="Datenschutzerklärung. Last updated on %s." % lang(DATENSCHUTZ_STAND),
        body=DATENSCHUTZ % {"mail": a("mailto:" + KONTAKT_MAIL, E(KONTAKT_MAIL))},
        faqs=[], schema=[], noindex=True, legal=True,
    ))
    # 13 measurement framework und report-typen (Ben, 2.11.2026)
    import report_waechter as rw
    import upgrade_report as ur
    reihen = "".join(
        '<tr><td class="c">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
        % (a("/standard/%s/" % t["slug"], E(t["name"])), t["praefix"],
           ("v" + t["version"]) if t["version"] else "not yet", t["status"]) for t in rw.TYPEN)
    saetze = "".join("<li><b>%s.</b> %s</li>" % (E(t["name"]), t["satz"]) for t in rw.TYPEN)
    S.append(dict(
        datei="standard/index.html", pfad="/standard/", og="standard", lastmod=FRAMEWORK_STAND,
        title="Measurement Framework for chain reports | PulseHawk",
        desc=("The rules every PulseHawk report follows, whatever it measures. Marked values, UTC "
              "windows, raw data with sha256, fixed IDs and five report types."),
        h1="PulseHawk Measurement Framework",
        lead=("The framework sets the rules every PulseHawk report follows, whatever it measures. "
              "Each report type adds its own specification with its own version."),
        body="""
<section id="rules"><h2>Which rules apply to every report?</h2>
<ul class="list">
<li><b>Marked values.</b> Every value is marked counted, source or computed. Counted is our own count, source is a value we take over and name, computed is arithmetic from counted or source values.</li>
<li><b>Window and n.</b> Every value states its window in UTC and the n it rests on.</li>
<li><b>Raw data.</b> Every report publishes its data as a CSV, with the sha256 of the file and the method version.</li>
<li><b>Fixed ID.</b> Every report has a fixed ID, such as PH-UR-2026-001, and a permanent address under pulsehawk.io/reports.</li>
<li><b>How to cite.</b> Every report carries a citation in plain text and in BibTeX, with ID, title, date, address and method version.</li>
<li><b>Neutral values.</b> A report shows measured values only, with no grades and no words like good or bad.</li>
</ul>
</section>
<section id="checks"><h2>What is checked before a report is published?</h2>
<p>One shared set of checks runs for every report type. If a check fails, no page is built and we are alerted.</p>
<ul class="list">
<li>Every value carries its marking, its window and its n.</li>
<li>Every value on the page is computed again from the CSV and must match exactly.</li>
<li>Percentiles rise in order, counts are never negative, and the window fits the event.</li>
<li>Reference values such as a target interval come from two independent sources, a protocol constant and a release.</li>
<li>No IP address, hostname, peer address or key appears on the page or in the CSV.</li>
<li>The text follows our writing rules.</li>
<li>A self test feeds the checks wrong data on purpose, and every check has to fire.</li>
</ul>
<p>Every report is also reviewed before it is merged.</p>
</section>
<section id="independence"><h2>How do independence and corrections work?</h2>
<p>The rules on our %s apply to every report. Corrections are public and dated in the %s.</p>
</section>
<section id="types"><h2>Which report types are there?</h2>
<div class="tablewrap"><table class="nums"><thead><tr><th scope="col">Report type</th><th scope="col">ID prefix</th><th scope="col">Specification</th><th scope="col">Status</th></tr></thead><tbody>%s</tbody></table></div>
<ul class="list">%s</ul>
</section>
<section id="versions"><h2>How do versions work?</h2>
<p>Each specification has its own version. Every change to how a value is computed raises it. Old versions stay online at their own address, such as %s, and a report names the version it follows and keeps it.</p>
<p>The framework changelog has one entry, dated %s, the first version with five report types, one of them active.</p>
</section>
""" % (a("/independence", "independence page"), a("/independence#corrections", "correction log"),
       reihen, saetze, a(ur.versionspfad("1.0"), "/standard/upgrade-report/v1-0"), lang(FRAMEWORK_STAND)),
        faqs=[], schema=["ARTICLE:%s:%s" % (FRAMEWORK_STAND, FRAMEWORK_STAND)],
        crumbs=[("Measurement Framework", "/standard/")],
    ))
    aktuell, datum_akt, _ = ur.VERSIONEN[-1]
    spez = dict(
        og="standard",
        title="Upgrade Report specification v%s | PulseHawk" % aktuell,
        desc=("How PulseHawk measures a network upgrade on PoW and DAG chains. Seven fixed values "
              "from 24 hours before to 72 hours after the activation height."),
        h1="PulseHawk Upgrade Report, specification v%s" % aktuell,
        faqs=[],
    )
    S.append(dict(spez,
        datei="standard/upgrade-report/index.html", pfad="/standard/upgrade-report/",
        lastmod=max(datum_akt, VIER_FELDER_STAND),
        lead=("This specification fixes how a PulseHawk Upgrade Report is measured, computed and "
              "published. Version %s, dated %s, ID prefix PH-UR. Every report names the version it follows."
              % (aktuell, lang(datum_akt))),
        body=ur.spezifikation_html(aktuell) + VIER_FELDER_STANDARD % (aktuell, lang(VIER_FELDER_STAND))
             + '<p>Older and current versions stay online, version %s at %s. The shared rules are in the %s.</p>'
             % (aktuell, a(ur.versionspfad(aktuell), ur.versionspfad(aktuell)), a("/standard/", "Measurement Framework")),
        schema=["ARTICLE:%s:%s" % (ur.VERSIONEN[0][1], max(datum_akt, VIER_FELDER_STAND))],
        crumbs=[("Measurement Framework", "/standard/"), ("Upgrade Report", "/standard/upgrade-report/")],
    ))
    for v, d, _ in ur.VERSIONEN:
        S.append(dict(spez,
            datei=ur.versionspfad(v).lstrip("/") + ".html", pfad=ur.versionspfad(v), lastmod=d,
            h1="PulseHawk Upgrade Report, specification v%s" % v,
            title="Upgrade Report specification v%s | PulseHawk" % v,
            lead=("Version %s of the Upgrade Report specification, as published on %s. It stays online "
                  "unchanged so that every report that follows it can be checked against it." % (v, lang(d))),
            body=ur.spezifikation_html(v) + "<p>The current version is at %s.</p>"
                 % a("/standard/upgrade-report/", "/standard/upgrade-report/"),
            # canonical auf die aktuelle fassung statt noindex (Ben, 17.11.2026)
            schema=["ARTICLE:%s:%s" % (d, d)], canonical="/standard/upgrade-report/",
            crumbs=[("Measurement Framework", "/standard/"), ("Upgrade Report", "/standard/upgrade-report/"),
                    ("v" + v, ur.versionspfad(v))],
        ))
    for t in rw.TYPEN:
        if t["status"] == "active":
            continue
        S.append(dict(
            datei="standard/%s/index.html" % t["slug"], pfad="/standard/%s/" % t["slug"], og="standard",
            lastmod=FRAMEWORK_STAND,
            title="%s, planned | PulseHawk" % t["name"], desc=t["satz"], h1=t["name"],
            lead=t["satz"],
            body=("<section><h2>What is the status?</h2><p>Planned, with the ID prefix %s. Its specification "
                  "follows on this page with version 1.0. Until then no report of this type exists.</p>"
                  "<p>The shared rules are in the %s.</p></section>"
                  % (t["praefix"], a("/standard/", "Measurement Framework"))),
            faqs=[], schema=["ARTICLE:%s:%s" % (FRAMEWORK_STAND, FRAMEWORK_STAND)], noindex=True,
            crumbs=[("Measurement Framework", "/standard/"), (t["name"], "/standard/%s/" % t["slug"])],
        ))
    # die reports, nur wenn der waechter alles gruen meldet
    S += rw.alle(render, ZCASH_FACTS_CSS)

    return S


MAILTO_JS = """
<script>
(function(){var f=document.querySelector('form[data-mailto]');if(!f)return;
f.addEventListener('submit',function(e){e.preventDefault();if(!f.reportValidity())return;
var g=function(n){var x=f.elements[n];return x?x.value:'';};
var b='Network '+g('NETWORK')+'\\nWhat to measure '+g('SCOPE')+'\\nWhen '+g('TIMING')+'\\nEmail '+g('EMAIL');
location.href='mailto:'+f.getAttribute('data-mailto')+'?subject='+encodeURIComponent('Measurement request')+'&body='+encodeURIComponent(b);});})();
</script>"""

# Brevo per fetch an die Action-URL mit isAjax=1, wie Brevos eigenes
# Formularskript. Erfolg, wenn die Antwort lesbar ist und nicht
# success false meldet. Bei einem Fehler bleibt das Formular stehen und
# nennt die Mailadresse; es wird nie ein zweites Mal von selbst geschickt,
# damit kein Kontakt doppelt ankommt. Ohne fetch schickt der Browser das
# Formular klassisch ab (dann mit Brevos eigener Seite).
BREVO_JS = """
<script>
(function(){var f=document.querySelector('form[data-brevo]');if(!f||!window.fetch||!window.URLSearchParams)return;
var ok=document.getElementById('f-ok'),err=document.getElementById('f-err'),btn=f.querySelector('button[type=submit]');
f.addEventListener('submit',function(e){e.preventDefault();if(btn.disabled)return;btn.disabled=true;err.hidden=true;
var u=f.action+(f.action.indexOf('?')<0?'?':'&')+'isAjax=1';
fetch(u,{method:'POST',body:new URLSearchParams(new FormData(f)),mode:'cors',credentials:'omit'})
.then(function(r){return r.text().then(function(t){var j=null;try{j=JSON.parse(t)}catch(x){}if(!r.ok||(j&&j.success===false))throw new Error('brevo');});})
.then(function(){f.hidden=true;ok.hidden=false;ok.focus();},function(){err.hidden=false;btn.disabled=false;});});})();
</script>"""

# Knopf "copy" im zitierkasten. Erst die Clipboard-API (Chrome, Safari ab
# 13.1, im Klick selbst aufgerufen), sonst ein unsichtbares Textfeld mit
# execCommand. Klappt beides nicht, bleibt der Satz markiert zum Kopieren.
KOPIER_JS = """
<script>
(function(){var bs=document.querySelectorAll('button[data-copy]');
function zeig(b,ok){var s=b.parentNode.querySelector('.vh');b.textContent=ok?'copied':'copy';if(s)s.textContent=ok?'Copied to clipboard':'';if(ok)setTimeout(function(){zeig(b,false)},2000)}
function mark(c){var r=document.createRange();r.selectNodeContents(c);var g=window.getSelection();g.removeAllRanges();g.addRange(r)}
function alt(t,b,c){var x=document.createElement('textarea'),ok=false;x.value=t;x.setAttribute('readonly','');x.style.cssText='position:fixed;top:0;left:0;opacity:0';document.body.appendChild(x);x.select();x.setSelectionRange(0,t.length);try{ok=document.execCommand('copy')}catch(e){}document.body.removeChild(x);b.focus();if(ok)zeig(b,true);else mark(c)}
for(var i=0;i<bs.length;i++)bs[i].addEventListener('click',function(){var b=this,c=document.getElementById(b.getAttribute('data-copy')),t=c.textContent;
if(navigator.clipboard&&navigator.clipboard.writeText&&window.isSecureContext){navigator.clipboard.writeText(t).then(function(){zeig(b,true)},function(){alt(t,b,c)})}else alt(t,b,c)})})();
</script>"""

IMPRESSUM = """
<section><h2>Site operator</h2>
<address><b>Vizora Digital UG (haftungsbeschränkt)</b><br>Marc-Chagall-Straße 54<br>40477 Düsseldorf<br>Germany</address>
<p>PulseHawk is a brand of Vizora Digital UG (haftungsbeschränkt).</p>
</section>
<section><h2>Represented by</h2><p>Managing Director Benjamin Alkanli</p></section>
<section><h2>Contact</h2><p>Email %(mail)s</p></section>
<section><h2>Commercial register</h2>
<p>Registered in the German commercial register (Handelsregister).<br>Register court Amtsgericht Düsseldorf<br>Registration number HRB 112321</p></section>
<section><h2>VAT ID</h2><p>VAT identification number pursuant to Section 27a of the German VAT Act (UStG) DE461539305</p></section>
<section><h2>Responsible for content, Section 18 (2) MStV</h2><p>Benjamin Alkanli<br>Marc-Chagall-Straße 54<br>40477 Düsseldorf, Germany</p></section>
<section><h2>EU dispute resolution</h2>
<p>The European Commission provides a platform for online dispute resolution at <a href="https://ec.europa.eu/consumers/odr/" rel="noopener">ec.europa.eu/consumers/odr</a>. We are neither willing nor obliged to participate in dispute resolution proceedings before a consumer arbitration board.</p></section>
<section><h2>Liability for content</h2>
<p>As a service provider, we are responsible for our own content on these pages in accordance with general law. However, we are not obliged to monitor transmitted or stored third party information or to investigate circumstances that indicate illegal activity. Obligations to remove or block the use of information under general law remain unaffected.</p></section>
<section><h2>Liability for links</h2>
<p>This site contains links to external third party websites over whose content we have no control. We therefore cannot accept any liability for such external content. The respective provider or operator of the linked pages is always responsible for their content.</p></section>
<section><h2>Copyright</h2>
<p>The content and works created by the site operator on these pages are subject to German copyright law. Reproduction, editing, distribution and any kind of use beyond the limits of copyright law require the written consent of the respective author or creator.</p></section>
<section><h2>No investment advice</h2>
<p>All content on pulsehawk.io is provided for informational purposes only. It does not constitute financial, investment, legal or tax advice, and it is not a recommendation to buy or sell any asset.</p></section>
"""

DATENSCHUTZ = """
<section><h2>1. Controller</h2>
<address><b>Vizora Digital UG (haftungsbeschränkt)</b><br>Marc-Chagall-Straße 54<br>40477 Düsseldorf, Germany<br>Email %(mail)s</address>
<p>pulsehawk.io is the site of PulseHawk, a brand of Vizora Digital UG that measures how blockchains behave under load. This policy explains what personal data is processed when you use it, under the EU General Data Protection Regulation (GDPR).</p>
</section>
<section><h2>2. Hosting on GitHub Pages</h2>
<p>This website is hosted on GitHub Pages, a service of GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA. When you visit the site, GitHub collects technically necessary data, in particular your IP address, in server logs in order to deliver the website and keep the service secure. We have no access to these logs and do not analyze them.</p>
<p>Legal basis is Art. 6 (1)(f) GDPR, our legitimate interest in providing the website securely and efficiently. GitHub is certified under the EU U.S. Data Privacy Framework. More in the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">GitHub Privacy Statement</a>.</p>
</section>
<section><h2>3. Reach measurement with Cloudflare Web Analytics, without cookies</h2>
<p>We measure the reach of this website with Cloudflare Web Analytics, a service of Cloudflare, Inc., 101 Townsend St, San Francisco, CA 94107, USA. With each page a small script loads from static.cloudflareinsights.com and sends its measurements to Cloudflare. Cloudflare states that Web Analytics uses no client side state such as cookies or localStorage, does not fingerprint visitors through their IP address, user agent or other data, and does not collect or use the personal data of visitors. Cloudflare also states that it does not track individual visitors across websites.</p>
<p>Collected are visits and page views, the page address, the referring page, the country, the device type, the browser, the operating system and timing values such as page load time and Core Web Vitals, which the script reads through the Performance API of your browser. Legal basis is Art. 6 (1)(f) GDPR, our legitimate interest in knowing how far the site reaches and which pages are used. For transfers to the USA Cloudflare relies on its certification under the EU U.S. Data Privacy Framework. More in the <a href="https://www.cloudflare.com/privacypolicy/" rel="noopener">Cloudflare privacy policy</a> and the <a href="https://developers.cloudflare.com/web-analytics/about/" rel="noopener">Web Analytics documentation</a>.</p>
</section>
<section><h2>4. Contact form and email</h2>
<p>If you send the contact form or write to us, we process your email address and what you tell us about your project, only to answer your request. The contact form is sent through Brevo, a service of Brevo GmbH, Köpenicker Straße 126, 10179 Berlin, Germany, which transmits and stores your entries on our behalf in our contact list.</p>
<p>Legal basis is Art. 6 (1)(b) GDPR, steps prior to entering into a contract, and Art. 6 (1)(f) GDPR. We delete the data when the request is closed and no retention duty applies. More in the <a href="https://www.brevo.com/legal/privacypolicy/" rel="noopener">Brevo privacy policy</a>.</p>
</section>
<section><h2>5. Fonts</h2>
<p>All fonts are served from pulsehawk.io itself. No request goes to a font provider.</p>
</section>
<section><h2>6. SSL encryption</h2>
<p>This website uses SSL/TLS encryption. Data you send to us cannot be read by third parties in transit.</p>
</section>
<section><h2>7. Cookies</h2>
<p>This website uses <b>no cookies</b>.</p>
</section>
<section><h2>8. Your rights</h2>
<p>Regarding your personal data, you have the right to access (Art. 15 GDPR), rectification (Art. 16 GDPR), erasure (Art. 17 GDPR), restriction of processing (Art. 18 GDPR), data portability (Art. 20 GDPR), to object to processing (Art. 21 GDPR) and to withdraw consent with effect for the future (Art. 7 (3) GDPR). To exercise any of these rights, email %(mail)s.</p>
</section>
<section><h2>9. Right to lodge a complaint</h2>
<p>You have the right to lodge a complaint with a data protection supervisory authority. The authority responsible for us is the State Commissioner for Data Protection and Freedom of Information of North Rhine Westphalia (LDI NRW), <a href="https://www.ldi.nrw.de" rel="noopener">www.ldi.nrw.de</a>. You may also contact the supervisory authority of your own EU member state.</p>
</section>
<section><h2>10. Changes</h2>
<p>We may update this privacy policy if the legal situation or this website changes. The version published here always applies.</p>
</section>
"""


# --- gestalt -------------------------------------------------------------

CSS = """
@font-face{font-family:Archivo;font-weight:800;font-style:normal;font-display:swap;src:url(/assets/fonts/archivo-latin-800-normal.woff2) format('woff2')}
@font-face{font-family:'IBM Plex Sans';font-weight:400;font-style:normal;font-display:swap;src:url(/assets/fonts/ibm-plex-sans-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'IBM Plex Sans';font-weight:600;font-style:normal;font-display:swap;src:url(/assets/fonts/ibm-plex-sans-latin-600-normal.woff2) format('woff2')}
@font-face{font-family:'IBM Plex Mono';font-weight:400;font-style:normal;font-display:swap;src:url(/assets/fonts/ibm-plex-mono-latin-400-normal.woff2) format('woff2')}
:root{--bg:#080B0F;--card:#0D1116;--line:#1C2228;--txt:#F2F5F4;--dim:#A9B7B4;--teal:#49EACB;--mono:'IBM Plex Mono',ui-monospace,Menlo,monospace}
*{box-sizing:border-box;margin:0;padding:0}
[hidden]{display:none!important}
html{-webkit-text-size-adjust:100%}
body{background:var(--bg);color:var(--txt);font:400 16px/1.6 'IBM Plex Sans',system-ui,-apple-system,'Segoe UI',sans-serif}
a{color:var(--teal)}
a:focus-visible,summary:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:2px solid var(--teal);outline-offset:2px}
.skip{position:absolute;left:-9999px}.skip:focus{left:16px;top:8px;background:var(--teal);color:#080B0F;padding:6px 10px;z-index:9}
.wrap{max-width:860px;margin:0 auto;padding:0 20px}
header.top{border-bottom:1px solid var(--line)}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-top:14px;padding-bottom:14px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--txt);font:800 20px/1 Archivo,sans-serif;letter-spacing:.2px}
.brand img{width:30px;height:32px}
nav.main ul{list-style:none;display:flex;gap:4px 16px;flex-wrap:wrap}
nav.main a{color:var(--dim);text-decoration:none;font-size:14px;padding:6px 0;display:inline-block}
nav.main a:hover,nav.main a[aria-current]{color:var(--teal)}
nav.main a.nc{color:var(--teal);font-weight:600}
main{padding:44px 0 24px}
.crumbs{font-size:13px;color:var(--dim);margin-bottom:18px}.crumbs a{color:var(--dim)}
h1{font:800 clamp(30px,5.4vw,46px)/1.12 Archivo,sans-serif;letter-spacing:-.5px;max-width:20ch}
.lead{font-size:18px;line-height:1.6;color:var(--txt);margin-top:18px;max-width:64ch}
h2{font:800 23px/1.25 Archivo,sans-serif;margin:46px 0 14px;letter-spacing:-.2px}
h3{font-size:16px;font-weight:600;color:var(--txt)}
p{color:var(--dim);margin-top:12px;max-width:68ch}
p b,li b{color:var(--txt);font-weight:600}
.note,.src,.small{font-size:14px}
.src{font-family:var(--mono);font-size:12.5px;color:var(--dim)}
.chips{list-style:none;display:flex;flex-wrap:wrap;gap:8px;margin-top:24px}
.chips li{font:400 13px var(--mono);color:var(--teal);border:1px solid rgba(73,234,203,.35);border-radius:999px;padding:5px 12px}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:16px}
.cards.two{grid-template-columns:repeat(2,1fr)}.cards.one{grid-template-columns:1fr}
.card{display:flex;flex-direction:column;gap:8px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px;text-decoration:none}
.card:hover{border-color:rgba(73,234,203,.5)}
.ct{font-weight:600;color:var(--txt);font-size:16px}.cd{color:var(--dim);font-size:14.5px;line-height:1.55;flex:1}
.cp{font:400 13px var(--mono);color:var(--teal)}
.btn{display:inline-block;background:var(--teal);color:#06110E;font-weight:600;text-decoration:none;border-radius:8px;padding:11px 18px;font-size:15px;border:1px solid var(--teal);cursor:pointer;font-family:inherit;margin:4px 8px 4px 0}
.btn:hover{filter:brightness(1.08)}
.btn.ghost{background:transparent;color:var(--teal)}
.btn.off{opacity:.55;cursor:default}
.cta{margin-top:22px}
.steps,.list,.rules-list{margin:12px 0 0 22px;color:var(--dim)}
.steps li,.list li,.rules-list li{margin-top:8px;max-width:68ch}
.rules-list li{color:var(--txt);font-size:17px;padding-left:4px}
.rules{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px}
.rules>div,.price,.fit>div{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.rules p{font-size:14.5px;margin-top:6px}
.price{border-color:rgba(73,234,203,.4)}.pl{font:400 12px var(--mono);color:var(--dim);text-transform:uppercase;letter-spacing:1px}
.pv{font:800 26px/1.2 Archivo,sans-serif;margin-top:6px}.price p{font-size:14px}
.fit{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.fit ul{margin:8px 0 0 18px;color:var(--dim);font-size:14.5px}.fit li{margin-top:6px}
.faq details{border-top:1px solid var(--line);padding:12px 0}
.faq details:last-child{border-bottom:1px solid var(--line)}
.faq summary{cursor:pointer;list-style:none}.faq summary::-webkit-details-marker{display:none}
.faq summary h3{display:inline;font-size:16px}
.faq summary::after{content:"+";float:right;color:var(--teal);font-family:var(--mono)}
.faq details[open] summary::after{content:"\\2212"}
.tablewrap{overflow-x:auto;margin-top:14px;border:1px solid var(--line);border-radius:12px}
table{border-collapse:collapse;width:100%;font-size:14px;min-width:720px}
th{font:400 12px var(--mono);color:var(--dim);text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);text-transform:uppercase;letter-spacing:.5px}
td{padding:11px 12px;border-bottom:1px solid var(--line);color:var(--dim);vertical-align:top}
td.c{color:var(--txt);font-weight:600}tr:last-child td{border-bottom:0}
table.nums{min-width:0}
.form{display:grid;gap:6px;max-width:560px;margin-top:8px}
.form label{font-size:14px;color:var(--txt);margin-top:10px;font-weight:600}
.form input,.form select,.form textarea{background:var(--card);color:var(--txt);border:1px solid #2A333B;border-radius:8px;padding:11px 12px;font:inherit;width:100%}
.form textarea{resize:vertical}.form ::placeholder{color:#7E8C89}
.form .btn{justify-self:start;margin-top:16px}
.hp{position:absolute;left:-9999px;width:1px;height:1px;opacity:0}
.okmsg{background:var(--card);border:1px solid rgba(73,234,203,.5);border-radius:12px;padding:16px 18px;max-width:560px;color:var(--dim);margin-top:8px}.okmsg b{color:var(--teal)}
.errmsg{color:#FFB4A8;font-size:14.5px}
.person{display:flex;gap:14px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;max-width:560px;color:var(--dim)}
.person b{color:var(--txt)}
address{font-style:normal;color:var(--dim);margin-top:10px}
footer.foot{border-top:1px solid var(--line);margin-top:56px}
footer.foot .wrap{display:flex;justify-content:space-between;gap:10px 20px;flex-wrap:wrap;padding-top:20px;padding-bottom:36px;font-size:13.5px;color:var(--dim)}
footer.foot a{color:var(--dim)}footer.foot a:hover{color:var(--teal)}
.cite{background:var(--card);border:1px solid rgba(73,234,203,.4);border-radius:12px;padding:14px 16px;margin-top:16px;max-width:68ch}
.card .cite{margin-top:4px;background:var(--bg)}.card.wide{grid-column:1/-1}
.cite .ch{margin:0;font:400 12px var(--mono);color:var(--dim);text-transform:uppercase;letter-spacing:1px}
.cr{display:flex;gap:12px;align-items:flex-start;margin-top:8px}
.cr code{flex:1;font:400 14px/1.5 var(--mono);color:var(--txt);overflow-wrap:anywhere}
.cb{flex:none;background:transparent;color:var(--teal);border:1px solid var(--teal);border-radius:6px;padding:4px 12px;min-height:32px;font:400 13px var(--mono);cursor:pointer}
.cb:hover{background:rgba(73,234,203,.1)}
.cite .small{margin-top:8px}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.kick{margin-top:46px;font:400 13px var(--mono);color:var(--teal)}.kick+h2{margin-top:6px}
[id]{scroll-margin-top:16px}
tr:target td{background:rgba(73,234,203,.08)}.card:target{border-color:var(--teal)}
@media (max-width:760px){.cards,.cards.two,.rules,.fit{grid-template-columns:1fr}
nav.main{width:100%;overflow-x:auto}nav.main ul{flex-wrap:nowrap;white-space:nowrap;gap:16px;padding-bottom:4px}
main{padding-top:30px}.lead{font-size:17px}}
"""

# Cloudflare Web Analytics statt des frueheren Zaehldienstes (Ben, 12.11.2026). Das Snippet genau
# so wie von Cloudflare ausgegeben, direkt vor dem schliessenden body-Tag jeder
# Seite. Das Token ist oeffentlich, kein Secret. Cloudflare wertet keine
# eigenen Ereignisse und keine UTM-Parameter aus, das ist bekannt (Ben).
CF_BEACON = ("<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
             "data-cf-beacon='{\"token\": \"55800041c417470ba238caa057511116\"}'></script><!-- End Cloudflare Web Analytics -->")


def fuss():
    # keine kaspa pulse auf pulsehawk.io, die marken sind getrennt (Ben, 3.11.2026)
    return ('<footer class="foot"><div class="wrap"><div>PulseHawk, a Vizora Digital UG brand</div>'
            '<div><a href="/about">About</a> · <a href="/standard/">Measurement Framework</a>'
            ' · <a href="/independence">Independence</a> · <a href="/track-record">Track record</a>'
            ' · <a href="/corrections">Corrections</a> · <a href="/impressum.html">Impressum</a> · <a href="/datenschutz.html">Datenschutz</a>'
            ' · <a href="/contact">Contact</a></div></div></footer>')


def kopfleiste(pfad):
    teile = []
    for href, name in NAV:
        cur = ' aria-current="page"' if href == pfad else ""
        teile.append('<li><a href="%s"%s>%s</a></li>' % (href, cur, name))
    cur = ' aria-current="page"' if pfad == "/contact" else ""
    teile.append('<li><a class="nc" href="/contact"%s>Contact</a></li>' % cur)
    return ('<header class="top"><div class="wrap"><a class="brand" href="/">'
            '<img src="/hawk.png" alt="" width="30" height="32">PulseHawk</a>'
            '<nav class="main" aria-label="Main"><ul>%s</ul></nav></div></header>'
            % "".join(teile))


def crumbs(seite):
    if seite["pfad"] == "/":
        return "", None
    kette = [("Home", "/")] + seite.get("crumbs", [(seite["h1"], seite["pfad"])])
    html_ = '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % " · ".join(
        a(h, E(n)) if i < len(kette) - 1 else '<span aria-current="page">%s</span>' % E(n)
        for i, (n, h) in enumerate(kette))
    schema = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n,
         "item": SITE + ("/" if h == "/" else h)} for i, (n, h) in enumerate(kette)]}
    return html_, schema


def render(seite):
    can = SITE + seite.get("canonical", seite["pfad"])
    og = SITE + "/og/%s.png" % seite["og"]
    graph = [ORG]
    for s in seite["schema"]:
        if isinstance(s, str) and s.startswith("ARTICLE:"):
            _, pub, mod = s.split(":")
            graph.append(article_schema(seite, pub, mod))
        else:
            graph.append(s)
    if seite["faqs"]:
        graph.append(faq_schema(seite["faqs"]))
    cr_html, cr_schema = crumbs(seite)
    if cr_schema and not seite.get("legal"):
        graph.append(cr_schema)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph},
                    ensure_ascii=False, indent=1)
    robots = "noindex, follow" if seite.get("noindex") else "index, follow, max-image-preview:large"
    vier = ""
    css2 = seite.get("css", "")
    if seite.get("vier"):
        import report_waechter as rw
        vier = vier_felder(seite) + "\n"
        css2 += rw.VIER_CSS
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{can}">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="preload" href="/assets/fonts/archivo-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/ibm-plex-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<meta name="theme-color" content="#080B0F">
<meta property="og:type" content="website">
<meta property="og:site_name" content="PulseHawk">
<meta property="og:title" content="{ogtitle}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{can}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@pulsehawkio">
<script type="application/ld+json">
{ld}
</script>
<style>{css}{css2}</style>
</head>
<body{bk}>
<a class="skip" href="#inhalt">Skip to content</a>
{kopf}
<main id="inhalt"><div class="wrap">
{crumbs}
<h1>{h1}</h1>
<p class="lead">{lead}</p>
{vier}{body}
</div></main>
{fuss}{script}
{beacon}
</body>
</html>
""".format(title=E(seite["title"]), desc=E(seite["desc"], quote=True), robots=robots,
           can=can, og=og, ogtitle=E(seite["h1"], quote=True), beacon=CF_BEACON,
           ld=ld, css=re.sub(r"\n", "", CSS), css2=re.sub(r"\n", "", css2), vier=vier,
           bk=' class="%s"' % seite["bodyclass"] if seite.get("bodyclass") else "", kopf=kopfleiste(seite["pfad"]),
           crumbs=cr_html, h1=seite["h1"], lead=seite["lead"], body=seite["body"].strip(),
           fuss=fuss(), script=seite.get("script", "") + (
               KOPIER_JS if "data-copy=" in seite["body"] + seite["lead"] + vier else ""))


# --- sitemap, robots, llms ----------------------------------------------

# alte seiten, die auf /method weiterleiten (Ben, 27.10.2026). nicht in der
# sitemap, von keiner seite verlinkt.
WEITERLEITUNGEN = {d: "/method" for d in (
    "bitcoin-halving-to-top.html", "bitcoin-top-to-bottom.html",
    "bitcoin-drawdown.html", "bitcoin-bull-run-length.html",
    "gold-in-bitcoin-bear-markets.html", "bitcoin-dominance.html",
    "markets.html", "what-if.html", "archive.html")}
# die fallseiten zu Kaspa und Alexandria leiten auf /reports/, ohne hinweis
# auf eine andere marke (Ben, 21.12.2026)
WEITERLEITUNGEN.update({d: "/reports/" for d in ("cases/kaspa.html", "cases/alexandria.html")})
WEITERLEITUNG_TITEL = {"/method": "PulseHawk, how we measure", "/reports/": "PulseHawk reports"}
WEITERLEITUNG_GRUND = {
    "/method": "Die Seite stammt aus der frueheren DAY-Serie und leitet seit\n  dem 27.10.2026 auf /method weiter (Ben).",
    "/reports/": "Die Seite ist seit dem Umbau auf Bitcoin Cash und Zcash entfernt\n  und leitet auf /reports/ weiter (Ben, 21.12.2026).",
}


def weiterleitung_html(ziel):
    """wie die kurzlinks in kaspa-pulse: meta refresh 0, canonical, noindex,
    ohne javascript, ein link fuer alle, die keine weiterleitung folgen."""
    url = SITE + ziel
    titel = WEITERLEITUNG_TITEL[ziel]
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url=%(z)s">
<link rel="canonical" href="%(u)s">
<title>%(t)s</title>
<!--
  Weiterleitung, gebaut von scripts/b2b_pages.py (WEITERLEITUNGEN). Nicht von
  Hand aendern. %(g)s Nicht in der sitemap.xml.
-->
</head>
<body><a href="%(z)s">%(t)s</a></body>
</html>
""" % {"z": ziel, "u": url, "t": titel, "g": WEITERLEITUNG_GRUND[ziel]}


def indexiert(s):
    """in sitemap und llms.txt nur seiten, die fuer sich selbst stehen: kein
    noindex und kein canonical auf eine andere seite."""
    return not s.get("noindex") and s.get("canonical", s["pfad"]) == s["pfad"]


def sitemap(S):
    zeilen = []
    for s in S:
        if not indexiert(s):
            continue
        zeilen.append("  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n  </url>"
                      % (SITE, s["pfad"], s.get("lastmod", STAND)))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n'
            % "\n".join(zeilen))


ROBOTS = """User-agent: *
Allow: /

User-agent: GPTBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

Sitemap: https://pulsehawk.io/sitemap.xml
"""


def llms(S):
    teile = ["# PulseHawk", "",
             "> Independent blockchain measurement under load, on Bitcoin Cash and Zcash. "
             "PulseHawk does its own measurement with its own nodes or header clients, publishes an open method, dates every number "
             "and releases the raw data. A brand of Vizora Digital UG (haftungsbeschränkt), "
             "Düsseldorf, Germany.", "",
             "Services, each scoped per network and window. Ask for a quote at %s/contact" % SITE,
             "- TPS verification",
             "- Launch measurement",
             "- Upgrade monitoring, ongoing measurement",
             "- Custom scope, on request", "", "## Pages", ""]
    for s in S:
        if not indexiert(s):
            continue
        teile.append("- [%s](%s%s): %s" % (s["h1"], SITE, s["pfad"], s["desc"]))
    teile += ["", "## Contact", "", "- %s" % KONTAKT_MAIL, "- https://x.com/pulsehawkio", ""]
    return "\n".join(teile)


def og_html(seite):
    return """<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}
body{{width:1200px;height:630px;overflow:hidden;background:#080B0F;background-image:radial-gradient(ellipse 80% 70% at 85% 10%,rgba(73,234,203,.16),transparent 60%)}}
.o{{padding:72px 80px;height:630px;display:flex;flex-direction:column;justify-content:space-between}}
.b{{display:flex;align-items:center;gap:18px;font:800 38px Archivo}} .b img{{width:64px;height:68px}}
.t{{font:800 66px/1.08 Archivo;color:#F2F5F4;max-width:1000px;letter-spacing:-1px;text-wrap:balance}}
.s{{font:400 24px 'IBM Plex Mono';color:#49EACB}}
</style></head><body><div class="o"><div class="b"><img src="{repo}/hawk.png">PulseHawk</div>
<div class="t">{h1}</div><div class="s">own measurement · open method · dated numbers · raw data</div></div></body></html>
""".format(css=CSS.replace("url(/assets", "url(%s/assets" % REPO), repo=REPO, h1=seite["h1"])


# --- pruefung ------------------------------------------------------------

def main(argv):
    S = seiten()
    if "--og" in argv:
        ziel = argv[argv.index("--og") + 1]
        os.makedirs(ziel, exist_ok=True)
        fertig = set()
        for s in S:
            if s["og"] in fertig or s.get("legal"):
                continue
            fertig.add(s["og"])
            with open(os.path.join(ziel, s["og"] + ".html"), "w", encoding="utf-8") as fh:
                fh.write(og_html(s))
        print("og-vorlagen in %s" % ziel)
        return 0
    if "--check" not in argv:
        for s in S:
            pfad = os.path.join(REPO, s["datei"])
            os.makedirs(os.path.dirname(pfad), exist_ok=True)
            with open(pfad, "w", encoding="utf-8") as fh:
                fh.write(render(s))
        with open(os.path.join(REPO, "sitemap.xml"), "w", encoding="utf-8") as fh:
            fh.write(sitemap(S))
        for d, ziel in sorted(WEITERLEITUNGEN.items()):
            with open(os.path.join(REPO, d), "w", encoding="utf-8") as fh:
                fh.write(weiterleitung_html(ziel))
        # keine seite darf eine weitergeleitete adresse verlinken
        for s_ in S:
            roh = render(s_)
            for d in WEITERLEITUNGEN:
                for form in ('href="/%s"' % d, 'href="/%s"' % d[:-5], 'href="%s/%s"' % (SITE, d),
                             'href="%s/%s"' % (SITE, d[:-5])):
                    if form in roh:
                        raise SystemExit("%s verlinkt %s" % (s_["datei"], form))
        with open(os.path.join(REPO, "robots.txt"), "w", encoding="utf-8") as fh:
            fh.write(ROBOTS)
        with open(os.path.join(REPO, "llms.txt"), "w", encoding="utf-8") as fh:
            fh.write(llms(S))
        print("%d seiten geschrieben" % len(S))
    sys.path.insert(0, HERE)
    import b2b_check
    return b2b_check.main([s["datei"] for s in S])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
