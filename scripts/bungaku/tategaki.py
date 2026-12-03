"""縦書き組版エンジン — 文字を明朝体のアウトライン(SVG path)に変換する小さな道具。

GitHub の README に置いた SVG は、見る人のパソコンにあるフォントで描かれる。
日本語の明朝体が無い環境でも同じ見た目にするため、文字をすべて図形にしてしまう。

  - 縦書きは HarfBuzz の vert/vrt2 機能で「」、。ー などを縦用の字形に置き換える
  - 同じ字は <defs> に一度だけ置き、<use> で使い回す（ファイルを小さく保つ）
  - 半角英数字の連なりは縦書きの中で横倒し（90°回転）にする

フォント: Noto Serif CJK JP（SIL Open Font License）。
Debian/Ubuntu なら `apt-get install fonts-noto-cjk`、
別の場所にあるときは環境変数 BUNGAKU_FONT_DIR で .ttc のあるフォルダを指定する。
"""
from __future__ import annotations

import os
from html import escape

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

FONT_DIR = os.environ.get("BUNGAKU_FONT_DIR", "/usr/share/fonts/opentype/noto")
WEIGHTS = ("Light", "Regular", "Medium", "SemiBold", "Bold", "Black")


class Face:
    """One weight of Noto Serif CJK JP (index 0 of the collection)."""

    def __init__(self, weight: str = "Regular"):
        path = os.path.join(FONT_DIR, f"NotoSerifCJK-{weight}.ttc")
        self.key = weight[:2].lower()
        self.tt = TTFont(path, fontNumber=0, lazy=True)
        self.glyphset = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        blob = hb.Blob.from_file_path(path)
        self.hbface = hb.Face(blob, 0)
        self.hbfont = hb.Font(self.hbface)
        self.upem = self.hbface.upem

    def shape(self, text: str, vertical: bool):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        buf.language = "ja"
        if vertical:
            buf.direction = "ttb"
            feats = {"vert": True, "vrt2": True}
        else:
            buf.direction = "ltr"
            feats = {"kern": True, "palt": False}
        hb.shape(self.hbfont, buf, feats)
        return buf.glyph_infos, buf.glyph_positions

    def outline(self, gid: int) -> str:
        pen = SVGPathPen(self.glyphset, ntos=lambda v: str(round(v)))
        self.glyphset[self.order[gid]].draw(pen)
        return pen.getCommands()


_FACES: dict[str, Face] = {}


def face(weight: str = "Regular") -> Face:
    if weight not in _FACES:
        _FACES[weight] = Face(weight)
    return _FACES[weight]


class Doc:
    """Collects glyph outlines used by one SVG document."""

    def __init__(self, width: int, height: int, label: str):
        self.w, self.h, self.label = width, height, label
        self.glyphs: dict[str, str] = {}
        self.defs: list[str] = []
        self.body: list[str] = []

    # -- glyph bookkeeping -------------------------------------------------
    def _ref(self, f: Face, gid: int) -> str | None:
        gid_key = f"{f.key}{gid}"
        if gid_key not in self.glyphs:
            d = f.outline(gid)
            self.glyphs[gid_key] = d
        return gid_key if self.glyphs[gid_key] else None

    def _use(self, ref: str, x: float, y: float, s: float, rot: float = 0) -> str:
        t = f"translate({x:.1f} {y:.1f})"
        if rot:
            t += f" rotate({rot:g})"
        t += f" scale({s:.5f} {-s:.5f})"
        return f'<use href="#{ref}" transform="{t}"/>'

    def add(self, svg: str):
        self.body.append(svg)

    # -- horizontal ---------------------------------------------------------
    def htext(self, text, x, y, size, fill="#000", weight="Regular", anchor="start",
              tracking=0.0, opacity=None, extra=""):
        """Horizontal line; (x, y) is the baseline. tracking in em."""
        f = face(weight)
        s = size / f.upem
        infos, poss = f.shape(text, vertical=False)
        uses, pen = [], 0.0
        for info, pos in zip(infos, poss):
            ref = self._ref(f, info.codepoint)
            if ref:
                uses.append((ref, pen + pos.x_offset * s, -pos.y_offset * s))
            pen += pos.x_advance * s + tracking * size
        width = pen - tracking * size if infos else 0
        dx = {"start": 0, "middle": -width / 2, "end": -width}[anchor]
        out = "".join(self._use(r, x + dx + ux, y + uy, s) for r, ux, uy in uses)
        op = f' opacity="{opacity}"' if opacity is not None else ""
        self.add(f'<g fill="{fill}"{op}{extra}>{out}</g>')
        return width

    def hwidth(self, text, size, weight="Regular", tracking=0.0):
        f = face(weight)
        _, poss = f.shape(text, vertical=False)
        return sum(p.x_advance for p in poss) * size / f.upem + tracking * size * max(len(poss) - 1, 0)

    # -- vertical -----------------------------------------------------------
    @staticmethod
    def _runs(text):
        """Split into upright runs and sideways (ASCII) runs."""
        runs, cur, side = [], "", None
        for ch in text:
            is_side = ch.isascii() and ch not in " "
            if side is None or is_side == side or (ch == " " and side):
                cur += ch
                side = is_side if side is None else side
            else:
                runs.append((cur, side))
                cur, side = ch, is_side
        if cur:
            runs.append((cur, side))
        return runs

    def vtext(self, text, cx, top, size, fill="#000", weight="Regular", pitch=1.0,
              opacity=None, extra="", dry=False):
        """Vertical line centred on x=cx, starting at y=top. pitch = advance in em.
        Returns the height used."""
        f = face(weight)
        s = size / f.upem
        y = top
        parts = []
        for run, sideways in self._runs(text):
            if sideways:
                infos, poss = f.shape(run, vertical=False)
                pen = 0.0
                for info, pos in zip(infos, poss):
                    ref = self._ref(f, info.codepoint) if not dry else None
                    if ref:
                        # rotate 90° clockwise: baseline runs downward, centred on cx
                        bx = cx - (size * 0.33)  # baseline offset so glyphs sit centred
                        parts.append(self._use(ref, bx, y + pen, s, rot=90))
                    pen += pos.x_advance * s
                y += pen + size * 0.08
            else:
                infos, _ = f.shape(run, vertical=True)
                for info in infos:
                    ref = self._ref(f, info.codepoint) if not dry else None
                    if ref:
                        parts.append(self._use(ref, cx - size / 2, y + size * 0.88, s))
                    y += size * pitch
        if not dry:
            op = f' opacity="{opacity}"' if opacity is not None else ""
            self.add(f'<g fill="{fill}"{op}{extra}>{"".join(parts)}</g>')
        return y - top

    def vheight(self, text, size, pitch=1.0):
        return self.vtext(text, 0, 0, size, pitch=pitch, dry=True)

    def vglyph_cell(self, ch, cx, cell_top, cell, size, fill="#000", weight="Regular"):
        """Place one character centred in a square manuscript cell."""
        f = face(weight)
        s = size / f.upem
        infos, _ = f.shape(ch, vertical=True)
        pad = (cell - size) / 2
        out = []
        for info in infos:
            ref = self._ref(f, info.codepoint)
            if ref:
                out.append(self._use(ref, cx - size / 2, cell_top + pad + size * 0.88, s))
        return "".join(out)

    # -- output -------------------------------------------------------------
    def render(self, defs_extra: str = "") -> str:
        paths = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.glyphs.items() if d)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(self.label)}">'
            f"<title>{escape(self.label)}</title>"
            f"<defs>{paths}{defs_extra}{''.join(self.defs)}</defs>"
            + "\n".join(self.body)
            + "</svg>\n"
        )
