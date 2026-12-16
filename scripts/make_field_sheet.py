"""Printable field kit (one page + a log sheet) and a fillable phone log.

    python scripts/make_field_sheet.py [START_DATE] [DAYS]

Defaults: today (Pacific time) and 14 days. Sunset and civil dusk are for
Pasadena City Hall; vantage points and bearings come from
data/field/vantage_points.csv. Nothing here records or invents observations.
"""
from __future__ import annotations

import datetime as dt
from html import escape
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
from astral import Observer
from astral.sun import sun
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfgen import canvas
from reportlab.platypus import (PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "field-kit"
OUT.mkdir(parents=True, exist_ok=True)
TZ = ZoneInfo("America/Los_Angeles")
CITY_HALL = (34.14784, -118.14331)
INK, INK2, RULE, TINT = colors.HexColor("#191919"), colors.HexColor("#666666"), \
    colors.HexColor("#cfcfcf"), colors.HexColor("#f2f2f2")

DEJAVU = Path("/usr/share/fonts/truetype/dejavu")
if not (DEJAVU / "DejaVuSans.ttf").exists():
    raise SystemExit("needs DejaVu Sans (fonts-dejavu-core)")
pdfmetrics.registerFont(TTFont("DejaVu", str(DEJAVU / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(DEJAVU / "DejaVuSans-Bold.ttf")))
registerFontFamily("DejaVu", normal="DejaVu", bold="DejaVu-Bold", italic="DejaVu", boldItalic="DejaVu-Bold")
FONT = "DejaVu"

S = dict(
    h1=ParagraphStyle("h1", fontName=FONT, fontSize=13.5, leading=17, textColor=INK),
    sub=ParagraphStyle("sub", fontName=FONT, fontSize=7.6, leading=10, textColor=INK2),
    h2=ParagraphStyle("h2", fontName=FONT, fontSize=9.2, leading=12, textColor=INK, spaceBefore=5,
                      spaceAfter=2),
    body=ParagraphStyle("body", fontName=FONT, fontSize=7.4, leading=9.6, textColor=INK,
                        alignment=TA_LEFT),
    cell=ParagraphStyle("cell", fontName=FONT, fontSize=6.9, leading=8.6, textColor=INK),
    small=ParagraphStyle("small", fontName=FONT, fontSize=6.4, leading=8, textColor=INK2),
)
ORDER_SOLO = ["V2", "V5", "V1", "V3", "V4"]


def evenings(start: dt.date, days: int) -> list[dict]:
    rows = []
    for k in range(days):
        d = start + dt.timedelta(days=k)
        s = sun(Observer(*CITY_HALL), date=d, tzinfo=TZ)
        ss, dusk = s["sunset"], s["dusk"]
        rows.append(dict(date=d, arrive=ss - dt.timedelta(minutes=60), start=ss - dt.timedelta(minutes=45),
                         sunset=ss, dusk=dusk))
    return rows


def t(x):
    return x.strftime("%H:%M")




def grid(data, widths, header_rows=1, zebra=True, font_size=6.9):
    tb = Table(data, colWidths=widths, repeatRows=header_rows)
    st = [("FONTNAME", (0, 0), (-1, -1), FONT), ("FONTSIZE", (0, 0), (-1, -1), font_size),
          ("TEXTCOLOR", (0, 0), (-1, -1), INK), ("TEXTCOLOR", (0, 0), (-1, header_rows - 1), INK2),
          ("LINEBELOW", (0, header_rows - 1), (-1, header_rows - 1), 0.6, INK2),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1.6),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6), ("LEFTPADDING", (0, 0), (-1, -1), 3),
          ("RIGHTPADDING", (0, 0), (-1, -1), 3)]
    if zebra:
        for r in range(header_rows, len(data)):
            if (r - header_rows) % 2 == 1:
                st.append(("BACKGROUND", (0, r), (-1, r), TINT))
    tb.setStyle(TableStyle(st))
    return tb


def field_kit(start, days, vp):
    ev = evenings(start, days)
    end = ev[-1]["date"]
    doc = SimpleDocTemplate(str(OUT / "field-kit.pdf"), pagesize=letter, leftMargin=0.5 * inch,
                            rightMargin=0.5 * inch, topMargin=0.42 * inch, bottomMargin=0.4 * inch,
                            title="Pasadena parrot sunset compass field kit")
    W = letter[0] - 1.0 * inch
    P = lambda s, st="body": Paragraph(s, S[st])
    story = [
        P("Pasadena parrots · sunset compass field kit", "h1"),
        P(f"{start:%b %d} to {end:%b %d, %Y} · Goal: read the compass bearing on which each parrot flock leaves at dusk, "
          "to test whether they all head for Pasadena City Hall. Bearings in the tables are predictions; "
          "only what you read is data.", "sub"),
        Spacer(1, 4),
    ]
    # --- sunset table, two side-by-side halves
    head = ["date", "arrive", "start log", "sunset", "stop (civil dusk)"]
    half = (len(ev) + 1) // 2
    def rows(chunk):
        return [head] + [[f"{e['date']:%a %b %d}", t(e["arrive"]), t(e["start"]),
                          t(e["sunset"]), t(e["dusk"])] for e in chunk]
    cw = [0.78 * inch, 0.5 * inch, 0.62 * inch, 0.5 * inch, 0.9 * inch]
    left, right = grid(rows(ev[:half]), cw), grid(rows(ev[half:]), cw)
    story += [P("1 · Times each evening (Pacific time, computed for City Hall)", "h2"),
              Table([[left, right]], colWidths=[W / 2, W / 2],
                    style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]),
              P("Half of all big dusk counts on eBird started between 47 and 13 minutes before sunset. Light fades fast after sunset, "
                "so arrive early to find your spot and check the compass.", "small")]
    # --- vantage table
    vh = [P("#", "cell"), P("park · position", "cell"), P("to City Hall", "cell"),
          P("you read if flocks fly to City Hall (mag.)", "cell"), P("you read if they fly to La Pintoresca (mag.)", "cell"),
          P("view in satellite imagery", "cell"),
          P("where to stand (Google satellite imagery, 2026-12-15; not yet checked on site)", "cell")]
    vrows = [vh]
    for r in vp.itertuples():
        vrows.append([P(f"<b>{r.vantage_id}</b>", "cell"),
                      P(f"{r.name}<br/>{r.lat:.4f}, {r.lon:.4f}", "cell"),
                      P(f"{r.dist_to_city_hall_m/1000:.1f} km", "cell"),
                      P(f"<b>{r.bearing_mag_to_city_hall:.0f}°</b>", "cell"),
                      P(f"{r.bearing_mag_to_old_site:.0f}°", "cell"),
                      P(r.imagery_view, "cell"),
                      P(escape(r.imagery_note), "cell")])
    story += [P("2 · The five parks", "h2"),
              grid(vrows, [0.3 * inch, 1.12 * inch, 0.52 * inch, 0.8 * inch, 0.86 * inch, 0.55 * inch,
                           W - 4.15 * inch]),
              P("Magnetic bearings already subtract the WMM2025 declination (11.3° E). Read the compass as is; "
                "do not convert. At V3 the two predictions differ by only 9°, so V3 mainly fixes the distance.", "small")]
    # --- how to
    how = [
        "<b>On your own:</b> one park per evening, in the order " + " → ".join(ORDER_SOLO) +
        ". At V1, V5 and V2 the two predictions differ by 47° to 81°, the clearest test. "
        "Two or more people: stand at different parks on the same evening.",
        "<b>Check the compass:</b> if you can see the City Hall dome, take a bearing on it first; it should be close "
        "to the City Hall column below. If it is off by more than 5°, look for steel nearby.",
        "<b>Where to stand:</b> at least 5 m from cars, steel poles, railings and transformers. Keep phone, keys "
        "and binoculars away from the compass while you read.",
        "<b>Which flock:</b> one flying a steady, straight line; skip birds circling in place.",
        "<b>Reading:</b> follow the flock until it drops below the skyline or you lose it, sight along the compass "
        "at that point and read the <b>magnetic</b> bearing to 1°.",
        "<b>Error:</b> write 5 for a clean reading, 10 if the flock curved or you were rushed.",
        "<b>Please don't:</b> play calls, use flash, enter private yards, or photograph faces or licence plates. "
        "Red-crowned Amazons are IUCN Endangered; do not publish exact roost trees.",
    ]
    story += [P("3 · How to read a bearing", "h2")] + [P("· " + h) for h in how]
    cols = [("time", "when the flock vanished, 24-hour clock"), ("spot", "V1–V5"),
            ("bearing", "magnetic compass reading, 0–359"), ("error", "5 or 10"),
            ("flock size", "1 / 2-5 / 6-20 / 21-50 / 51-200 / >200"),
            ("height", "low (below rooftops) / mid / high"), ("steady", "y if it held a straight line"),
            ("notes", "wind, hawk, flock split ...")]
    story += [P("4 · What to write in each row", "h2"),
              grid([["column", "what to write", "column", "what to write"]] +
                   [[cols[k][0], cols[k][1], cols[k + 4][0], cols[k + 4][1]] for k in range(4)],
                   [0.65 * inch, W / 2 - 0.65 * inch, 0.65 * inch, W / 2 - 0.65 * inch], font_size=6.8),
              P("At home, copy the rows into data/field/observations.csv (or fill in phone-log.pdf on your phone) "
                "and run python scripts/field_triangulation.py. A location is drawn once two or more parks have "
                "readings on the same evening. One person visiting one park per evening can add --pool to combine "
                "evenings, which assumes the parrots used the same roost on all of them.", "small")]
    # --- page 2: log
    story += [PageBreak(), P("Field log · date ________  spot V__  weather/wind ______________  start ____  stop ____", "h2"),
              Spacer(1, 3)]
    lh = ["#", "time", "bearing °", "error °", "flock size", "height", "steady y/n", "notes"]
    lw = [0.3, 0.6, 0.75, 0.55, 0.85, 0.6, 0.65]
    lw = [x * inch for x in lw] + [W - sum(x * inch for x in [0.3, 0.6, 0.75, 0.55, 0.85, 0.6, 0.65])]
    log = Table([lh] + [[str(i)] + [""] * 7 for i in range(1, 31)], colWidths=lw, rowHeights=[14] + [21.5] * 30)
    log.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), FONT), ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                             ("TEXTCOLOR", (0, 0), (-1, 0), INK2), ("TEXTCOLOR", (0, 1), (0, -1), INK2),
                             ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
                             ("LINEBELOW", (0, 0), (-1, 0), 0.8, INK2), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story += [log, Spacer(1, 4),
              P("GPS: at each spot, note your phone's latitude, longitude and accuracy once, for the lat, lon and "
                "gps_accuracy_m columns of observations.csv.", "small")]
    doc.build(story)


def phone_log(start, days, vp, n_rows=12):
    """Fillable PDF sized like a phone screen: one block per flock."""
    PW, PH = 3.6 * inch, 7.8 * inch
    c = canvas.Canvas(str(OUT / "phone-log.pdf"), pagesize=(PW, PH))
    c.setTitle("Parrot sunset bearings: phone log")
    form = c.acroForm
    m, y0 = 0.22 * inch, PH - 0.3 * inch
    per_page, page = 4, 0
    def header():
        c.setFont(FONT, 11); c.setFillColor(INK)
        c.drawString(m, y0, "Parrot sunset bearings · phone log")
        c.setFont(FONT, 7); c.setFillColor(INK2)
        c.drawString(m, y0 - 12, "Tap a box to type. Copy the rows into observations.csv later.")
        y = y0 - 34
        x = m
        for label, name, w in [("date", "date", 0.95), ("spot V", "vantage", 0.35), ("weather", "weather", 0.62)]:
            c.setFont(FONT, 7.5); c.setFillColor(INK); c.drawString(x, y + 3, label)
            lw = pdfmetrics.stringWidth(label, FONT, 7.5) + 4
            form.textfield(name=f"p{page}_{name}", x=x + lw, y=y - 2, width=w * inch, height=16,
                           fontSize=10, borderColor=RULE, fillColor=colors.white, borderWidth=0.6)
            x += lw + w * inch + 0.1 * inch
        return y - 30
    y = header()
    fields = [("time", "time", 0.8), ("bearing °", "bearing", 0.8), ("error °", "err", 0.55),
              ("flock size", "size", 0.9), ("height", "height", 0.6), ("steady y/n", "stable", 0.6)]
    for i in range(1, n_rows + 1):
        if (i - 1) % per_page == 0 and i > 1:
            c.showPage(); page += 1; y = header()
        c.setStrokeColor(RULE); c.line(m, y + 10, PW - m, y + 10)
        c.setFont(FONT, 9); c.setFillColor(INK); c.drawString(m, y - 2, f"#{i}")
        x, yy = m + 0.32 * inch, y - 6
        for k, (label, name, w) in enumerate(fields):
            if k == 3:
                x, yy = m + 0.32 * inch, yy - 34
            c.setFont(FONT, 6.5); c.setFillColor(INK2); c.drawString(x, yy + 18, label)
            form.textfield(name=f"r{i}_{name}", x=x, y=yy, width=w * inch, height=16, fontSize=10,
                           borderColor=RULE, fillColor=colors.white, borderWidth=0.6)
            x += w * inch + 0.08 * inch
        yy -= 34
        c.setFont(FONT, 6.5); c.setFillColor(INK2); c.drawString(m + 0.32 * inch, yy + 18, "notes")
        form.textfield(name=f"r{i}_note", x=m + 0.32 * inch, y=yy, width=PW - 2 * m - 0.32 * inch, height=16,
                       fontSize=9, borderColor=RULE, fillColor=colors.white, borderWidth=0.6)
        y = yy - 28
    c.showPage(); c.save()


def main():
    today = dt.datetime.now(TZ).date()
    start = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else today
    days = int(sys.argv[2]) if len(sys.argv) > 2 else 14
    vp = pd.read_csv(ROOT / "data" / "field" / "vantage_points.csv")
    field_kit(start, days, vp)
    phone_log(start, days, vp)
    print(f"wrote docs/field-kit/field-kit.pdf and phone-log.pdf for {start} + {days} days")


if __name__ == "__main__":
    main()
