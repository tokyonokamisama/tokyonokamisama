"""文学版（bungaku）の挿絵をすべて作り直すスクリプト。

    python3 scripts/bungaku/build.py

文言を変えたいときは、このファイルの上のほうにある文字列を書き換えて再実行する。
出力先: assets/bungaku/*.svg
"""
from __future__ import annotations

import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from tategaki import Doc  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "bungaku")

# ---------------------------------------------------------------- palette
PAPER = "#f3ecdd"      # 生成り
PAPER_DEEP = "#e8dcc4"
INK = "#26221f"        # 墨
INK_SOFT = "#6a5f53"
SHU = "#b8432f"        # 朱
GOLD = "#b8975a"       # 金茶

# ---------------------------------------------------------------- 文言
TITLE = "東京の神様"
TITLE_LATIN = "TOKYO NO KAMISAMA"
AUTHOR = "Tokyo"
IMPRINT = "神様文庫"
EPIGRAPH = "月が綺麗ですね。"
EPIGRAPH_BY = "――伝・夏目漱石"
EPIGRAPH_NOTE = "I love you を、ある文豪はこう訳したという。"

PROLOGUE_TITLE = "序　あるいは自己紹介"
PROLOGUE = [
    "吾輩は見習いである。腕前はまだ無い。",
    "長いコンパイルを抜けると、そこはエラーであった。",
    "恥の多いコードを書いて来ました。",
    "それでも、夜が明ければまた書くのだ。",
    "機械に言葉を教え、暮らしにスイッチを付け、好きな世界を写したい。",
    "どれも未完の原稿である。",
    "見習いの神様、ただいま修行中。",
]
RED_NOTES = [  # 編集者の赤字 (列番号, 文言)
    (14, "※「長いコンパイル」の行、川端先生に似ていませんか。"),
    (15, "※「恥の多い」の行、太宰先生に似すぎ。要相談。"),
]

BOOKS = [  # 書名, 著者, 地色, 文字色, 幅, 高さ
    ("こころ", "夏目漱石", "#8b3a3f", PAPER, 58, 318),
    ("吾輩は猫である", "夏目漱石", "#34445c", PAPER, 62, 332),
    ("夢十夜", "夏目漱石", "#5b4a6b", PAPER, 50, 296),
    ("舞姫", "森鷗外", "#cdbd9f", INK, 52, 306),
    ("たけくらべ", "樋口一葉", "#b5636a", PAPER, 50, 300),
    ("羅生門", "芥川龍之介", "#3d3a36", PAPER, 60, 324),
    ("檸檬", "梶井基次郎", "#d8b84a", INK, 46, 290),
    ("銀河鉄道の夜", "宮沢賢治", "#1f3a5a", PAPER, 64, 336),
    ("山月記", "中島敦", "#6b6f4a", PAPER, 52, 310),
    ("走れメロス", "太宰治", "#a5432f", PAPER, 54, 300),
    ("人間失格", "太宰治", "#2b2826", PAPER, 58, 326),
    ("桜の森の満開の下", "坂口安吾", "#dcbcb9", INK, 60, 338),
    ("雪国", "川端康成", "#ebe7df", INK, 52, 304),
]
LYING_BOOKS = [("源氏物語", "紫式部", "#4b5d4f"), ("枕草子", "清少納言", "#8c6d8e")]

HAIKU = [  # 季節, 上五, 中七下五, 作者, 短冊の色
    ("春", "菜の花や", "月は東に日は西に", "与謝蕪村", "#efd9d5"),
    ("夏", "閑さや", "岩にしみ入る蝉の声", "松尾芭蕉", "#d3e3df"),
    ("秋", "柿くへば", "鐘が鳴るなり法隆寺", "正岡子規", "#ead6ad"),
    ("冬", "是がまあ", "つひの栖か雪五尺", "小林一茶", "#e4e4e2"),
]

COLOPHON_ROWS = [
    ("初　版", "二〇二六年十一月八日　月下工房版"),
    ("第二版", "二〇二六年十二月三日　文学版"),
    ("著　者", AUTHOR),
    ("発行所", "GitHub　tokyonokamisama"),
    ("装　幀", "明朝体・原稿用紙・朱印"),
]
COLOPHON_NOTE = "落丁・乱丁本は、プルリクエストにてお取り替えいたします。"
PRICE = "定価　好奇心ひとつ"


# ---------------------------------------------------------------- helpers
def paper_defs(seed=3):
    return f"""
<filter id="grain" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="3" seed="{seed}"/>
  <feColorMatrix type="matrix" values="0 0 0 0 .38  0 0 0 0 .30  0 0 0 0 .20  .9 0 0 0 -.38"/>
</filter>
<filter id="fiber" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency=".012 .2" numOctaves="2" seed="{seed + 4}"/>
  <feColorMatrix type="matrix" values="0 0 0 0 .55  0 0 0 0 .46  0 0 0 0 .33  0 0 .9 0 -.48"/>
</filter>
<radialGradient id="vignette" cx=".5" cy=".5" r=".75">
  <stop offset=".6" stop-color="#7a6040" stop-opacity="0"/>
  <stop offset="1" stop-color="#7a6040" stop-opacity=".16"/>
</radialGradient>
<filter id="stamp" x="-10%" y="-10%" width="120%" height="120%">
  <feTurbulence type="fractalNoise" baseFrequency=".75" numOctaves="2" seed="11" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="2.6" xChannelSelector="R" yChannelSelector="G" result="d"/>
  <feComponentTransfer in="n" result="m"><feFuncA type="discrete" tableValues="0 .7 1 1 1 1 1"/></feComponentTransfer>
  <feComposite in="d" in2="m" operator="in"/>
</filter>"""


def paper(doc: Doc, color=PAPER, rx=14):
    w, h = doc.w, doc.h
    doc.add(f'<rect width="{w}" height="{h}" rx="{rx}" fill="{color}"/>')
    doc.add(f'<rect width="{w}" height="{h}" rx="{rx}" filter="url(#fiber)" opacity=".28"/>')
    doc.add(f'<rect width="{w}" height="{h}" rx="{rx}" filter="url(#grain)" opacity=".55"/>')
    doc.add(f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#vignette)"/>')


def seal(doc: Doc, x, y, size, columns, rot=0, color=SHU, white=True):
    """朱印. columns: right-to-left list of strings (each read top-to-bottom)."""
    n = len(columns)
    rows = max(len(c) for c in columns)
    fs = size * (0.78 / max(n, rows))
    pad = size * 0.07
    g = [f'<g transform="rotate({rot} {x + size / 2:.1f} {y + size / 2:.1f})" filter="url(#stamp)">']
    if white:
        g.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{size * .08:.1f}" fill="{color}"/>')
    else:
        g.append(f'<rect x="{x + pad / 2}" y="{y + pad / 2}" width="{size - pad}" height="{size - pad}" '
                 f'rx="{size * .06:.1f}" fill="none" stroke="{color}" stroke-width="{size * .07:.1f}"/>')
    start = len(doc.body)
    colw = (size - 2 * pad) / n
    for i, col in enumerate(columns):
        cx = x + size - pad - colw * (i + 0.5)
        h = len(col) * fs * 1.04
        top = y + (size - h) / 2
        doc.vtext(col, cx, top, fs, fill=("#fbf3ea" if white else color), weight="Bold", pitch=1.04)
    inner_parts = doc.body[start:]
    del doc.body[start:]
    g.extend(inner_parts)
    g.append("</g>")
    doc.add("".join(g))


def save(doc: Doc, name: str, extra_defs=""):
    os.makedirs(OUT, exist_ok=True)
    svg = doc.render(defs_extra=paper_defs() + extra_defs)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(svg)
    print(f"{name:<16} {len(svg) / 1024:7.1f} KB  glyphs={len(doc.glyphs)}")


# ---------------------------------------------------------------- 表紙
def cover():
    d = Doc(1200, 600, f"表紙：『{TITLE}』{AUTHOR} 著 ／ {EPIGRAPH}{EPIGRAPH_BY}")
    paper(d)
    # faint writing guides
    d.add('<g stroke="#7a6040" stroke-opacity=".07">' +
          "".join(f'<path d="M{x} 60V540"/>' for x in range(300, 900, 40)) + "</g>")
    # frames
    d.add(f'<rect x="22" y="22" width="1156" height="556" rx="6" fill="none" stroke="{INK}" stroke-opacity=".55" stroke-width="1.4"/>')
    d.add(f'<rect x="30" y="30" width="1140" height="540" rx="4" fill="none" stroke="{INK}" stroke-opacity=".35" stroke-width=".7"/>')
    # moon
    d.defs.append('<radialGradient id="moon" cx=".45" cy=".42" r=".6"><stop stop-color="#fbf5e8"/>'
                  '<stop offset=".7" stop-color="#efe2c6"/><stop offset="1" stop-color="#e3d0aa"/></radialGradient>'
                  '<radialGradient id="halo" r=".5"><stop offset=".6" stop-color="#e7d6b2" stop-opacity=".55"/>'
                  '<stop offset="1" stop-color="#e7d6b2" stop-opacity="0"/></radialGradient>')
    d.add('<circle cx="560" cy="292" r="246" fill="url(#halo)"/>')
    d.add('<circle cx="560" cy="292" r="184" fill="url(#moon)"/>')
    d.add(f'<circle cx="560" cy="292" r="184" fill="none" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1.2"/>')
    d.add(f'<circle cx="560" cy="292" r="193" fill="none" stroke="{GOLD}" stroke-opacity=".25" stroke-width=".8" stroke-dasharray="2 6"/>')
    # epigraph on the moon
    d.vtext(EPIGRAPH, 592, 134, 42, fill=INK, pitch=1.04)
    d.vtext(EPIGRAPH_BY, 526, 318, 16, fill=INK_SOFT)
    d.htext(EPIGRAPH_NOTE, 560, 534, 15, fill=INK_SOFT, anchor="middle", tracking=.06)
    # title block (right)
    d.add(f'<path d="M952 70V530" stroke="{SHU}" stroke-opacity=".7"/><path d="M958 70V530" stroke="{SHU}" stroke-opacity=".35"/>')
    d.vtext(TITLE, 1078, 70, 86, fill=INK, weight="Bold", pitch=1.02)
    d.htext(TITLE_LATIN, 1146, 72, 12, fill=INK_SOFT, tracking=.42,
            extra=' transform="rotate(90 1146 72)"')
    d.vtext(f"{AUTHOR}　著", 1000, 300, 25, fill=INK)
    seal(d, 974, 452, 54, ["東京"], rot=-3)
    # imprint (left)
    d.add(f'<path d="M248 70V530" stroke="{INK}" stroke-opacity=".5"/><path d="M242 70V530" stroke="{INK}" stroke-opacity=".25"/>')
    d.vtext(IMPRINT, 176, 78, 30, fill=INK, weight="Bold")
    d.vtext("第二版　文学版", 118, 82, 15, fill=INK_SOFT)
    d.add(f'<circle cx="146" cy="440" r="30" fill="none" stroke="{INK}" stroke-width="1.6"/>'
          f'<circle cx="146" cy="440" r="24" fill="none" stroke="{INK}" stroke-opacity=".5" stroke-width=".7"/>'
          f'<mask id="cr"><rect x="110" y="400" width="80" height="80" fill="#fff"/><circle cx="154" cy="434" r="13" fill="#000"/></mask>'
          f'<circle cx="146" cy="440" r="15" fill="{SHU}" mask="url(#cr)"/>')
    d.htext("KAMISAMA BUNKO", 146, 500, 11, fill=INK_SOFT, anchor="middle", tracking=.3)
    save(d, "cover.svg")


# ---------------------------------------------------------------- 原稿用紙
def layout_paragraph(text, rows=20, indent=1):
    HANG, NOSTART = "、。」』", "ーっゃゅょぁぃぅぇぉッャュョァィゥェォ"
    lines, cur = [], [""] * indent
    for ch in text:
        if len(cur) >= rows:
            if ch in HANG:
                cur.append(ch)
                continue
            if ch in NOSTART:
                carry = cur.pop()
                lines.append(cur)
                cur = [carry]
            else:
                lines.append(cur)
                cur = []
        cur.append(ch)
    lines.append(cur)
    return lines


def genko():
    d = Doc(1200, 680, "原稿用紙：序 あるいは自己紹介 ―― " + "".join(PROLOGUE))
    paper(d, color="#f5efe3")
    cell, gap, zhu, rows = 25, 8, 34, 20
    hw = 10 * cell + 9 * gap
    xr, top = 968, 86
    bottom = top + rows * cell
    red = "#c4553e"

    def col_x(c):  # left x of column c (0 = rightmost)
        half_right = xr if c < 10 else xr - hw - zhu
        k = c % 10
        return half_right - (k + 1) * cell - k * gap

    # paper clip + page label
    d.add('<path d="M246 40v58a12 12 0 0 0 24 0V48a7 7 0 0 0-14 0v46" fill="none" stroke="#8d9096" stroke-width="3" stroke-linecap="round"/>')
    grid = [f'<g fill="none" stroke="{red}" stroke-opacity=".62">']
    xl_all = col_x(19)
    grid.append(f'<rect x="{xl_all - 7}" y="{top - 7}" width="{xr - xl_all + 14}" height="{rows * cell + 14}" stroke-width="1.6"/>')
    for c in range(20):
        x = col_x(c)
        grid.append(f'<rect x="{x}" y="{top}" width="{cell}" height="{rows * cell}" stroke-width=".9"/>')
        grid.append("".join(f'<path d="M{x} {top + r * cell}h{cell}"/>' for r in range(1, rows)))
    zx = xr - hw - zhu
    grid.append(f'<path d="M{zx + 4} {top}V{bottom}M{zx + zhu - 4} {top}V{bottom}" stroke-width=".9"/>')
    grid.append("</g>")
    d.add("".join(grid))
    mx = zx + zhu / 2
    d.add(f'<path d="M{mx - 11} {top + 60}h22v12l-11-6-11 6z" fill="{red}" fill-opacity=".75"/>')
    d.vtext(TITLE, mx, top + 96, 11, fill=red, opacity=.8)
    d.vtext("原稿用紙", mx, bottom - 64, 10, fill=red, opacity=.7)
    d.htext("20×20", xl_all - 7, bottom + 26, 12, fill=red, opacity=.75)
    d.htext("No. 1", xr + 7, bottom + 26, 12, fill=red, opacity=.75, anchor="end")

    # text columns
    cols: list[list[str]] = []
    cols.append([""] * 2 + list(PROLOGUE_TITLE))
    cols.append([""] * (rows - 1 - len(TITLE)) + list(TITLE))
    cols.append([])
    for p in PROLOGUE:
        cols.extend(layout_paragraph(p, rows))
    ink = []
    for c, line in enumerate(cols):
        x = col_x(c)
        for r, ch in enumerate(line):
            if not ch:
                continue
            if r >= rows:  # hanging punctuation below the last cell
                ink.append(d.vglyph_cell(ch, x + cell / 2, top + (rows - 1) * cell + 12, cell, 19))
            else:
                ink.append(d.vglyph_cell(ch, x + cell / 2, top + r * cell, cell, 19))
    d.add(f'<g fill="{INK}">{"".join(ink)}</g>')

    # 赤字: circle 恥 in the "恥の多い" column
    for c, line in enumerate(cols):
        if "恥" in line:
            r = line.index("恥")
            cx, cy = col_x(c) + cell / 2, top + r * cell + cell / 2
            d.add(f'<ellipse cx="{cx}" cy="{cy}" rx="17" ry="16" fill="none" stroke="{SHU}" stroke-width="1.8" '
                  f'transform="rotate(-12 {cx} {cy})" stroke-linecap="round" stroke-dasharray="96 8"/>')
            nx = col_x(RED_NOTES[1][0]) + cell / 2
            d.add(f'<path d="M{cx - 18} {cy - 4}C{cx - 120} {cy - 40} {nx + 90} {top - 30} {nx + 4} {top + 8}" '
                  f'fill="none" stroke="{SHU}" stroke-width="1.2" stroke-opacity=".8"/>')
    for c, note in RED_NOTES:
        d.vtext(note, col_x(c) + cell / 2, top + 14, 15, fill=SHU)
    seal(d, col_x(18) - 10, top + 318, 70, ["未完"], rot=-8, white=False)
    d.vtext("修行中につき", col_x(18) + cell / 2 + 6, top + 404, 13, fill=SHU, opacity=.85)
    # margin label
    d.vtext(f"{TITLE}　第一葉", 1040, 96, 15, fill=INK_SOFT)
    save(d, "genko.svg")


# ---------------------------------------------------------------- 本棚
def bookshelf():
    d = Doc(1200, 480, "本棚：" + "、".join(f"『{b[0]}』{b[1]}" for b in BOOKS + LYING_BOOKS) +
            "。積んだ本の上に檸檬、端に名前のまだ無い猫。")
    paper(d, color="#efe6d3")
    d.defs.append('<linearGradient id="spine" x2="1"><stop stop-color="#000" stop-opacity=".22"/>'
                  '<stop offset=".14" stop-color="#fff" stop-opacity=".10"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/>'
                  '<stop offset=".86" stop-color="#000" stop-opacity=".05"/><stop offset="1" stop-color="#000" stop-opacity=".26"/></linearGradient>'
                  '<linearGradient id="wood" x2="0" y2="1"><stop stop-color="#8a6243"/><stop offset=".3" stop-color="#6e4b31"/>'
                  '<stop offset="1" stop-color="#553824"/></linearGradient>'
                  '<linearGradient id="shadow" x2="0" y2="1"><stop stop-color="#3b2a1c" stop-opacity=".28"/>'
                  '<stop offset="1" stop-color="#3b2a1c" stop-opacity="0"/></linearGradient>'
                  '<linearGradient id="lie" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".12"/>'
                  '<stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".22"/></linearGradient>'
                  '<radialGradient id="lemon" cx=".38" cy=".35" r=".7"><stop stop-color="#f6e27a"/>'
                  '<stop offset=".7" stop-color="#e2be34"/><stop offset="1" stop-color="#c49a22"/></radialGradient>')
    base = 410
    # board
    d.add(f'<rect x="28" y="{base + 22}" width="1144" height="22" fill="url(#shadow)"/>')
    d.add(f'<rect x="28" y="{base}" width="1144" height="22" rx="2" fill="url(#wood)"/>')
    d.add(f'<path d="M28 {base + .8}H1172" stroke="#a37a57" stroke-width="1.6"/>')

    # lying stack + lemon
    y = base
    for i, (t, a, col) in enumerate(LYING_BOOKS):
        h, w = 34 - i * 2, 206 - i * 14
        x = 44 + i * 9
        y -= h
        d.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{col}"/>'
              f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="url(#lie)"/>'
              f'<path d="M{x + 16} {y + 3}V{y + h - 3}M{x + w - 16} {y + 3}V{y + h - 3}" stroke="{GOLD}" stroke-opacity=".8"/>')
        d.htext(f"{t}　{a}", x + w / 2, y + h / 2 + 6, 15, fill=PAPER, weight="Bold", anchor="middle", tracking=.08)
    lx, ly = 150, y - 22
    d.add(f'<ellipse cx="{lx + 4}" cy="{y - 1}" rx="30" ry="4" fill="#3b2a1c" opacity=".18"/>'
          f'<g transform="rotate(-14 {lx} {ly})"><ellipse cx="{lx}" cy="{ly}" rx="33" ry="22" fill="url(#lemon)"/>'
          f'<path d="M{lx - 33} {ly}l-6 -2 1 5z M{lx + 33} {ly}l6 -2 -1 5z" fill="#c9a12a"/>'
          f'<ellipse cx="{lx - 10}" cy="{ly - 9}" rx="10" ry="4" fill="#fff8d2" opacity=".55"/></g>')
    d.htext("檸檬をひとつ、置いてきた。", lx + 6, ly - 44, 13, fill=INK_SOFT, anchor="middle", tracking=.06)

    # standing books
    x = 300
    for t, a, col, tc, w, h in BOOKS:
        top = base - h
        d.add(f'<rect x="{x}" y="{top}" width="{w}" height="{h}" rx="2.5" fill="{col}"/>'
              f'<rect x="{x}" y="{top}" width="{w}" height="{h}" rx="2.5" fill="url(#spine)"/>')
        band = GOLD if tc == PAPER else "#7b6a52"
        d.add(f'<g fill="{band}" opacity=".85"><rect x="{x + 3}" y="{top + 14}" width="{w - 6}" height="2.4"/>'
              f'<rect x="{x + 3}" y="{top + 20}" width="{w - 6}" height=".9"/>'
              f'<rect x="{x + 3}" y="{top + h - 52}" width="{w - 6}" height=".9"/>'
              f'<rect x="{x + 3}" y="{top + h - 47}" width="{w - 6}" height="2.4"/></g>')
        afs = 12.5 if len(a) <= 4 else 11
        ah = d.vheight(a, afs)
        avail = h - 36 - 60 - ah - 16
        fs = min(25, w * 0.44, avail / (len(t) * 1.04))
        d.vtext(t, x + w / 2, top + 36, fs, fill=tc, weight="Bold", pitch=1.04)
        d.vtext(a, x + w / 2, top + h - 60 - ah, afs, fill=tc, opacity=.85)
        d.add(f'<circle cx="{x + w / 2}" cy="{top + h - 26}" r="5.5" fill="none" stroke="{band}" stroke-width="1.1"/>')
        x += w + 2

    # cat bookend (sitting, facing left)
    cx0, cy0 = x + 34, base
    cat = (f'<g transform="translate({cx0} {cy0})" fill="{INK}">'
           '<path d="M8 0C2-30 8-62 28-74c-8-6-12-16-10-26l-4-22 14 12c6-3 14-3 20 0l14-12-4 22c3 12-2 24-12 30'
           ' 22 12 30 40 26 70z"/>'
           '<path d="M70-4c22 2 34-6 30-22-2-9-12-12-18-6" fill="none" stroke="' + INK + '" stroke-width="8" stroke-linecap="round"/>'
           '<ellipse cx="22" cy="-104" rx="4.2" ry="2.4" fill="#d9b54a"/><ellipse cx="40" cy="-104" rx="4.2" ry="2.4" fill="#d9b54a"/>'
           '</g>')
    d.add(cat)
    d.vtext("名前はまだ無い", cx0 + 84, 168, 13, fill=INK_SOFT)
    save(d, "bookshelf.svg")


# ---------------------------------------------------------------- 四季の句
def haiku():
    d = Doc(1200, 560, "四季の句：" + "／".join(f"{s}「{a}{b}」{p}" for s, a, b, p, _ in HAIKU))
    paper(d)
    rng = random.Random(7)
    d.add('<path d="M140 64H1060" stroke="#6b4a32" stroke-width="5" stroke-linecap="round"/>'
          '<path d="M140 62H1060" stroke="#9b7656" stroke-width="1.2" stroke-linecap="round"/>'
          '<g fill="#6b4a32"><rect x="300" y="58" width="4" height="12" rx="1"/><rect x="610" y="58" width="4" height="12" rx="1"/>'
          '<rect x="900" y="58" width="4" height="12" rx="1"/></g>')
    w, h, ty = 132, 410, 108
    xs = [868, 648, 428, 208]  # 春 → 冬, right to left
    for (season, kami, shimo, poet, col), x in zip(HAIKU, xs):
        cx = x + w / 2
        d.add(f'<path d="M{cx} 66V{ty}" stroke="#8a7a66" stroke-width="1.2"/>'
              f'<circle cx="{cx}" cy="{ty - 6}" r="3" fill="none" stroke="#8a7a66"/>')
        d.add(f'<rect x="{x + 5}" y="{ty + 6}" width="{w}" height="{h}" rx="2" fill="#3b2a1c" opacity=".10"/>'
              f'<rect x="{x}" y="{ty}" width="{w}" height="{h}" rx="2" fill="{col}"/>')
        # gold cloud bands + flecks
        d.add(f'<path d="M{x} {ty}h{w}v26c-20 8-34-6-52 2s-34 10-50 2-20-4-30 0z" fill="{GOLD}" opacity=".32"/>'
              f'<path d="M{x} {ty + h}h{w}v-22c-24-6-40 8-60 0s-30-8-46 0-18 4-26 0z" fill="{GOLD}" opacity=".26"/>')
        fl = []
        for _ in range(26):
            fx = x + rng.uniform(4, w - 8)
            fy = ty + (rng.uniform(4, 70) if rng.random() < .6 else h - rng.uniform(6, 56))
            s = rng.uniform(1.2, 4.2)
            fl.append(f'<path d="M{fx:.1f} {fy:.1f}l{s:.1f} {-s / 2:.1f} {s / 2:.1f} {s:.1f}z"/>')
        d.add(f'<g fill="#c49b3c" opacity=".7">{"".join(fl)}</g>')
        d.add(f'<circle cx="{x + w - 22}" cy="{ty + 44}" r="14" fill="none" stroke="{SHU}" stroke-width="1.3"/>')
        d.vtext(season, x + w - 22, ty + 35.5, 17, fill=SHU, weight="Bold")
        d.vtext(kami, x + w * 0.64, ty + 78, 27, fill=INK)
        d.vtext(shimo, x + w * 0.34, ty + 132, 27, fill=INK)
        ph = d.vheight(poet, 14)
        d.vtext(poet, x + w * 0.66, ty + h - 66 - ph, 14, fill=INK_SOFT)
        seal(d, x + w * 0.66 - 8, ty + h - 58, 16, ["句"], rot=0)
    d.vtext("四季の句", 1126, 104, 30, fill=INK, weight="Bold")
    d.vtext("季節は十七音で足りる。", 1084, 112, 15, fill=INK_SOFT)
    d.vtext("短冊にしたためて、", 118, 120, 15, fill=INK_SOFT)
    d.vtext("風に揺らしておく。", 92, 150, 15, fill=INK_SOFT)
    save(d, "haiku.svg")


# ---------------------------------------------------------------- 奥付
def colophon():
    d = Doc(1200, 450, f"奥付：『{TITLE}』" + "、".join(f"{a} {b}" for a, b in COLOPHON_ROWS) + "。" + COLOPHON_NOTE)
    paper(d)
    bx0, bx1 = 330, 870
    d.add(f'<g stroke="{INK}"><path d="M{bx0} 66H{bx1}" stroke-width="1.6"/><path d="M{bx0} 71H{bx1}" stroke-width=".6"/>'
          f'<path d="M{bx0} 392H{bx1}" stroke-width=".6"/><path d="M{bx0} 397H{bx1}" stroke-width="1.6"/>'
          f'<path d="M{bx0 + 40} 168H{bx1 - 40}" stroke-opacity=".4"/></g>')
    d.htext(TITLE, 600, 124, 36, fill=INK, weight="Bold", anchor="middle", tracking=.12)
    d.htext("Tokyo no Kamisama", 600, 152, 13, fill=INK_SOFT, anchor="middle", tracking=.28)
    y = 208
    for label, value in COLOPHON_ROWS:
        d.htext(label, 488, y, 16, fill=INK_SOFT, anchor="end", tracking=.1)
        d.htext(value, 512, y, 16, fill=INK)
        y += 33
    d.htext(COLOPHON_NOTE, 600, 380, 12.5, fill=INK_SOFT, anchor="middle", tracking=.04)
    # 検印
    d.add(f'<rect x="150" y="178" width="96" height="96" fill="#fbf6ec" stroke="{INK}" stroke-opacity=".6"/>'
          f'<rect x="156" y="184" width="84" height="84" fill="none" stroke="{INK}" stroke-opacity=".25"/>')
    seal(d, 166, 194, 64, ["東京"], rot=5)
    d.htext("検　印", 198, 302, 13, fill=INK_SOFT, anchor="middle", tracking=.2)
    # imprint mark + price
    d.add(f'<circle cx="1000" cy="214" r="30" fill="none" stroke="{INK}" stroke-width="1.6"/>'
          f'<circle cx="1000" cy="214" r="24" fill="none" stroke="{INK}" stroke-opacity=".5" stroke-width=".7"/>'
          f'<mask id="cr"><rect x="960" y="170" width="80" height="80" fill="#fff"/><circle cx="1008" cy="208" r="13" fill="#000"/></mask>'
          f'<circle cx="1000" cy="214" r="15" fill="{SHU}" mask="url(#cr)"/>')
    d.htext(IMPRINT, 1000, 276, 16, fill=INK, weight="Bold", anchor="middle", tracking=.3)
    d.htext(PRICE, 1000, 306, 13, fill=INK_SOFT, anchor="middle", tracking=.1)
    save(d, "colophon.svg")


# ---------------------------------------------------------------- 区切り
def divider():
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="40" viewBox="0 0 1200 40" role="img" aria-label="区切り">'
           '<defs><linearGradient id="l" gradientUnits="userSpaceOnUse" x1="120" x2="1080"><stop stop-color="#a99a84" stop-opacity="0"/>'
           '<stop offset=".25" stop-color="#a99a84"/><stop offset=".75" stop-color="#a99a84"/><stop offset="1" stop-color="#a99a84" stop-opacity="0"/></linearGradient></defs>'
           '<path d="M120 20H572M628 20H1080" stroke="url(#l)"/>'
           f'<rect x="593" y="13" width="14" height="14" transform="rotate(45 600 20)" fill="none" stroke="{SHU}" stroke-width="1.4"/>'
           f'<rect x="597.5" y="17.5" width="5" height="5" transform="rotate(45 600 20)" fill="{SHU}"/>'
           '<circle cx="584" cy="20" r="1.6" fill="#a99a84"/><circle cx="616" cy="20" r="1.6" fill="#a99a84"/></svg>\n')
    with open(os.path.join(OUT, "divider.svg"), "w", encoding="utf-8") as fh:
        fh.write(svg)


if __name__ == "__main__":
    for fn in (cover, genko, bookshelf, haiku, colophon, divider):
        fn()
