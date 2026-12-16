"""Printable field kit (one page + a log sheet) and a fillable phone log.

    python scripts/make_field_sheet.py [START_DATE] [DAYS]

Defaults: today (Pacific time) and 14 days. Sunset and civil dusk are for
Pasadena City Hall; vantage points and bearings come from
data/field/vantage_points.csv. Nothing here records or invents observations.
"""
from __future__ import annotations

import datetime as dt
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

FONT_FILES = ["/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
              "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]
for f in FONT_FILES:
    if Path(f).exists():
        pdfmetrics.registerFont(TTFont("CJK", f, subfontIndex=0))
        FONT = "CJK"
        break
else:
    raise SystemExit("needs a CJK font (WenQuanYi Zen Hei or Noto Sans CJK)")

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
VIEW_ZH = {"open": "开阔", "partly open": "部分遮挡", "limited": "受限"}
NOTE_ZH = {
    "V1": "公园小、大树多。站在公园东侧草坪。朝市政厅（南偏西）低处被树和房子挡住，鹦鹉要飞高或到头顶才看得见。",
    "V2": "Monte Vista St 和 E Villa St 之间的棒球场。站在球场东侧，朝西南偏西看过球场。南边 250 米是 210 号高速，有噪音。",
    "V3": "Marengo Ave 和 Allendale Rd 路口的球场。站在球场南侧（靠 Allendale Rd），朝北看过球场；北边远处是 Blair 高中和市中心楼群。",
    "V4": "W California Blvd 南边的小圆形草坪，四周是树，西边紧挨公寓楼，东北方向是 Huntington 医院高楼。只能看头顶的天空。",
    "V5": "在 Arroyo Seco 河谷底的球场。站在球场东侧。朝市政厅（东偏南）方向，河谷东坡 200 米内升高约 40 米，鹦鹉会很早消失在坡顶，记下它们越过坡顶的方位。",
}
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


WD = "一二三四五六日"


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
        P("帕萨迪纳鹦鹉 · 日落罗盘观测野外工具包", "h1"),
        P(f"{start:%Y-%m-%d} 至 {end:%Y-%m-%d} · 目标：记下傍晚鹦鹉群飞走的罗盘方位，看它们是不是都飞向帕萨迪纳市政厅。"
          "表里的方位是预测，你读到的才是数据。", "sub"),
        Spacer(1, 4),
    ]
    # --- sunset table, two side-by-side halves
    head = ["日期", "到场", "开始记录", "日落", "结束(民用昏影)"]
    half = (len(ev) + 1) // 2
    def rows(chunk):
        return [head] + [[f"{e['date']:%m-%d} 周{WD[e['date'].weekday()]}", t(e["arrive"]), t(e["start"]),
                          t(e["sunset"]), t(e["dusk"])] for e in chunk]
    cw = [0.78 * inch, 0.5 * inch, 0.62 * inch, 0.5 * inch, 0.9 * inch]
    left, right = grid(rows(ev[:half]), cw), grid(rows(ev[half:]), cw)
    story += [P("1 · 每晚时间（太平洋时间，按市政厅计算）", "h2"),
              Table([[left, right]], colWidths=[W / 2, W / 2],
                    style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]),
              P("2025 年市政厅的 eBird 清单中位数在日落前 23 分钟开始。日落后天很快变暗，提前到场找好站位、校准罗盘。", "small")]
    # --- vantage table
    vh = [P("点", "cell"), P("公园 · 站位", "cell"), P("距市政厅", "cell"),
          P("飞向市政厅时你会读到(磁)", "cell"), P("飞向旧点 La Pintoresca 时(磁)", "cell"),
          P("卫星图视野", "cell"), P("站位说明（2026-12-15 Google 卫星图检查，未实地看过）", "cell")]
    vrows = [vh]
    for r in vp.itertuples():
        vrows.append([P(f"<b>{r.vantage_id}</b>", "cell"),
                      P(f"{r.name}<br/>{r.lat:.4f}, {r.lon:.4f}", "cell"),
                      P(f"{r.dist_to_city_hall_m/1000:.1f} km", "cell"),
                      P(f"<b>{r.bearing_mag_to_city_hall:.0f}°</b>", "cell"),
                      P(f"{r.bearing_mag_to_old_site:.0f}°", "cell"),
                      P(VIEW_ZH.get(r.imagery_view, r.imagery_view), "cell"),
                      P(NOTE_ZH[r.vantage_id], "cell")])
    story += [P("2 · 五个观测点", "h2"),
              grid(vrows, [0.28 * inch, 1.12 * inch, 0.52 * inch, 0.78 * inch, 0.86 * inch, 0.55 * inch,
                           W - 4.11 * inch]),
              P("磁方位已减去 WMM2025 磁偏角（东偏 11.3°）。罗盘直接读，不要自己换算。V3 两种假设只差 9°，分不开，但能定距离。", "small")]
    # --- how to
    how = [
        "<b>一个人做：</b>每晚只去一个点，按 " + " → ".join(ORDER_SOLO) +
        " 的顺序轮换；V1、V5、V2 上两种假设差 47° 到 81°，最好分。两个人以上：同一晚分站不同的点，效果最好。",
        "<b>检查罗盘：</b>如果站位看得见市政厅的穹顶，先对它读一次，应接近下表“飞向市政厅”那一栏；差超过 5°，先看身边有没有铁器。",
        "<b>站位：</b>离汽车、铁杆、铁栏杆、变电箱至少 5 米；读数时手机、钥匙、望远镜离开罗盘。",
        "<b>选群：</b>挑方向稳定、直线飞的鹦鹉群，不要追在原地盘旋的。",
        "<b>读数：</b>一直看到它们落到天际线下或消失，沿罗盘对准消失的那一点，读<b>磁方位</b>到 1°。",
        "<b>误差：</b>干净的读数记 5；鸟群转弯或你读得匆忙记 10。",
        "<b>不要做：</b>不放录音、不用闪光、不进私人院子、不拍人脸和车牌；红冠亚马逊鹦鹉是 IUCN 濒危物种，不公开具体栖息树。",
    ]
    story += [P("3 · 怎么读一个方位", "h2")] + [P("· " + h) for h in how]
    cols = [("时间", "鸟群消失的时刻，24 小时制"), ("点", "V1–V5"), ("磁方位", "罗盘读数 0–359"),
            ("误差", "5 或 10"), ("群大小", "1 / 2-5 / 6-20 / 21-50 / 51-200 / >200"),
            ("高度", "低（低于屋顶）/ 中 / 高"), ("稳定", "一直直线飞 = y"), ("备注", "风、鹰、分群等")]
    story += [P("4 · 每一行记什么", "h2"),
              grid([["栏", "怎么填"]] + [[a, b] for a, b in cols], [0.7 * inch, W - 0.7 * inch], font_size=6.8),
              P("回家后把记录抄进仓库的 data/field/observations.csv（另附手机可填的 phone-log.pdf），"
                "再运行 python scripts/field_triangulation.py。同一晚有两个以上点的读数才会画出定位图；"
                "一个人每晚换一个点时，加 --pool 把几晚合在一起算（前提是这几晚鹦鹉睡在同一个地方）。", "small")]
    # --- page 2: log
    story += [PageBreak(), P("观测记录 · 日期 ________  点 V__  天气/风 ______________  开始 ____  结束 ____", "h2"),
              Spacer(1, 3)]
    lh = ["#", "时间", "磁方位°", "误差°", "群大小", "高度", "稳定 y/n", "备注"]
    lw = [0.3, 0.6, 0.75, 0.55, 0.85, 0.6, 0.65]
    lw = [x * inch for x in lw] + [W - sum(x * inch for x in [0.3, 0.6, 0.75, 0.55, 0.85, 0.6, 0.65])]
    log = Table([lh] + [[str(i)] + [""] * 7 for i in range(1, 31)], colWidths=lw, rowHeights=[14] + [21.5] * 30)
    log.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), FONT), ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                             ("TEXTCOLOR", (0, 0), (-1, 0), INK2), ("TEXTCOLOR", (0, 1), (0, -1), INK2),
                             ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
                             ("LINEBELOW", (0, 0), (-1, 0), 0.8, INK2), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story += [log, Spacer(1, 4),
              P("GPS：在每个站位用手机记一次经纬度和精度，抄进 observations.csv 的 lat、lon、gps_accuracy_m。", "small")]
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
        c.drawString(m, y0, "鹦鹉日落方位 · 手机记录")
        c.setFont(FONT, 7); c.setFillColor(INK2)
        c.drawString(m, y0 - 12, "点开方框就能填。存好后把内容抄进 observations.csv。")
        y = y0 - 34
        x = m
        for label, name, w in [("日期", "date", 1.05), ("点 V", "vantage", 0.4), ("天气/风", "weather", 0.62)]:
            c.setFont(FONT, 7.5); c.setFillColor(INK); c.drawString(x, y + 3, label)
            lw = pdfmetrics.stringWidth(label, FONT, 7.5) + 4
            form.textfield(name=f"p{page}_{name}", x=x + lw, y=y - 2, width=w * inch, height=16,
                           fontSize=10, borderColor=RULE, fillColor=colors.white, borderWidth=0.6)
            x += lw + w * inch + 0.1 * inch
        return y - 30
    y = header()
    fields = [("时间", "time", 0.8), ("磁方位°", "bearing", 0.8), ("误差°", "err", 0.55),
              ("群大小", "size", 0.9), ("高度", "height", 0.6), ("稳定y/n", "stable", 0.6)]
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
        c.setFont(FONT, 6.5); c.setFillColor(INK2); c.drawString(m + 0.32 * inch, yy + 18, "备注")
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
