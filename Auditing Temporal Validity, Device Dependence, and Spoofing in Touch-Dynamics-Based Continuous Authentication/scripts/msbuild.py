#!/usr/bin/env python3
"""
Document-assembly engine for the revised COSE-D-26-05892 manuscript.

Provides the Elsevier-style page set-up and the helpers the content script
uses: headings, body text, figures with captions, tables rendered directly
from the result CSVs, and a pseudocode block for Algorithm 1.

Nothing here contains results; every number reaches the page from a CSV in
results/tables, so the document cannot drift from the executed code.
"""
from pathlib import Path
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = RGBColor(0x1F, 0x38, 0x64)
INK = RGBColor(0x11, 0x11, 0x11)
MUTED = RGBColor(0x55, 0x55, 0x55)
RED = RGBColor(0xA8, 0x32, 0x32)

SERIF = "Times New Roman"
SANS = "Calibri"
MONO = "Consolas"

PAGE_W_CM = 21.0
MARGIN_CM = 2.2
TEXT_W_CM = PAGE_W_CM - 2 * MARGIN_CM      # 16.6 cm of live text width


class Manuscript:
    def __init__(self, tables_dir):
        self.tab = Path(tables_dir)
        self.doc = Document()
        self._page_setup()
        self._base_styles()
        self.fig_n = 0
        self.tab_n = 0
        self.alg_n = 0
        self.fig_ids = {}
        self.tab_ids = {}

    # ── set-up ───────────────────────────────────────────────────────
    def _page_setup(self):
        s = self.doc.sections[0]
        s.page_width = Cm(PAGE_W_CM)
        s.page_height = Cm(29.7)
        for side in ("left_margin", "right_margin"):
            setattr(s, side, Cm(MARGIN_CM))
        s.top_margin = Cm(2.0)
        s.bottom_margin = Cm(2.0)

    def _base_styles(self):
        st = self.doc.styles["Normal"]
        st.font.name = SERIF
        st.font.size = Pt(10.5)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), SERIF)
        pf = st.paragraph_format
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        pf.line_spacing = 1.15

    # ── low-level ────────────────────────────────────────────────────
    def _p(self, text="", size=10.5, bold=False, italic=False, align=None,
           color=INK, space_before=0, space_after=5, font=SERIF,
           line_spacing=1.15, indent=None):
        p = self.doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(space_before)
        pf.space_after = Pt(space_after)
        pf.line_spacing = line_spacing
        if indent is not None:
            pf.left_indent = Cm(indent)
        if align is not None:
            p.alignment = align
        if text:
            r = p.add_run(text)
            r.font.name = font
            r.font.size = Pt(size)
            r.bold = bold
            r.italic = italic
            r.font.color.rgb = color
        return p

    def rich(self, parts, size=10.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
             space_after=6, space_before=0, indent=None, font=SERIF):
        """parts: list of (text, style) where style is '', 'b', 'i', 'bi'."""
        p = self.doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(space_before)
        pf.space_after = Pt(space_after)
        pf.line_spacing = 1.15
        if indent is not None:
            pf.left_indent = Cm(indent)
        p.alignment = align
        for text, style in parts:
            r = p.add_run(text)
            r.font.name = font
            r.font.size = Pt(size)
            r.bold = "b" in style
            r.italic = "i" in style
            r.font.color.rgb = RED if "r" in style else INK
        return p

    # ── structure ────────────────────────────────────────────────────
    def title(self, text):
        self._p(text, size=16, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                color=NAVY, space_after=10, line_spacing=1.08)

    def authors(self, line, affils, corresponding):
        self._p(line, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=6)
        for a in affils:
            self._p(a, size=9, italic=True, color=MUTED, space_after=1)
        self._p(corresponding, size=9, space_before=4, space_after=10)

    def h1(self, text):
        self._p(text, size=13, bold=True, color=NAVY,
                space_before=16, space_after=6)

    def h2(self, text):
        self._p(text, size=11.5, bold=True, color=NAVY,
                space_before=11, space_after=4)

    def h3(self, text):
        self._p(text, size=10.5, bold=True, italic=True, color=NAVY,
                space_before=8, space_after=3)

    def para(self, text, **kw):
        return self._p(text, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                       space_after=6, **kw)

    def bullets(self, items, size=10.5):
        for it in items:
            p = self.doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.left_indent = Cm(0.8)
            p.paragraph_format.line_spacing = 1.12
            if isinstance(it, str):
                it = [(it, "")]
            for text, style in it:
                r = p.add_run(text)
                r.font.name = SERIF
                r.font.size = Pt(size)
                r.bold = "b" in style
                r.italic = "i" in style

    def numbered(self, items, size=10.5):
        for it in items:
            p = self.doc.add_paragraph(style="List Number")
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.left_indent = Cm(0.8)
            p.paragraph_format.line_spacing = 1.12
            if isinstance(it, str):
                it = [(it, "")]
            for text, style in it:
                r = p.add_run(text)
                r.font.name = SERIF
                r.font.size = Pt(size)
                r.bold = "b" in style
                r.italic = "i" in style

    def pagebreak(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ── figures ──────────────────────────────────────────────────────
    def figure(self, path, caption, key=None, width_cm=TEXT_W_CM, lead=None):
        if lead:
            # The in-text citation. Every float in this document is referred to
            # from running text before it appears; "{ref}" is substituted with
            # the number the float will carry.
            self.para(lead.format(ref=f"Fig. {self.fig_n + 1}"))
        self.fig_n += 1
        if key:
            self.fig_ids[key] = self.fig_n
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        p.add_run().add_picture(str(path), width=Cm(width_cm))
        c = self.doc.add_paragraph()
        c.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        c.paragraph_format.space_after = Pt(10)
        c.paragraph_format.line_spacing = 1.08
        r = c.add_run(f"Fig. {self.fig_n}. ")
        r.bold = True; r.font.size = Pt(9); r.font.name = SERIF
        r2 = c.add_run(caption)
        r2.font.size = Pt(9); r2.font.name = SERIF
        return self.fig_n

    def fref(self, key):
        return f"Fig. {self.fig_ids[key]}"

    def tref(self, key):
        return f"Table {self.tab_ids[key]}"

    # ── tables ───────────────────────────────────────────────────────
    def table(self, rows, caption, key=None, header=True, widths=None,
              size=8.4, note=None, align_right=None, lead=None):
        """rows: list of lists of strings. widths: list of cm."""
        if lead:
            self.para(lead.format(ref=f"Table {self.tab_n + 1}"))
        self.tab_n += 1
        if key:
            self.tab_ids[key] = self.tab_n
        c = self.doc.add_paragraph()
        c.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        c.paragraph_format.space_before = Pt(10)
        c.paragraph_format.space_after = Pt(3)
        c.paragraph_format.line_spacing = 1.08
        r = c.add_run(f"Table {self.tab_n}. ")
        r.bold = True; r.font.size = Pt(9); r.font.name = SERIF
        r2 = c.add_run(caption)
        r2.font.size = Pt(9); r2.font.name = SERIF

        ncol = len(rows[0])
        t = self.doc.add_table(rows=0, cols=ncol)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        if widths is None:
            widths = [TEXT_W_CM / ncol] * ncol
        scale = TEXT_W_CM / sum(widths)
        widths = [w * scale for w in widths]
        align_right = align_right or set()

        for i, row in enumerate(rows):
            cells = t.add_row().cells
            for j, val in enumerate(row):
                cells[j].width = Cm(widths[j])
                par = cells[j].paragraphs[0]
                par.paragraph_format.space_before = Pt(1.6)
                par.paragraph_format.space_after = Pt(1.6)
                par.paragraph_format.line_spacing = 1.0
                if j in align_right and i > 0:
                    par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                txt = str(val)
                # **...** marks emphasis anywhere inside a cell, not only
                # around the whole of it.
                segments = txt.split("**")
                for k, seg in enumerate(segments):
                    if not seg:
                        continue
                    run = par.add_run(seg)
                    run.font.size = Pt(size)
                    run.font.name = SERIF
                    run.bold = (k % 2 == 1) or (header and i == 0)
                    run.font.color.rgb = NAVY if (header and i == 0) else INK
        self._fixed_layout(t, widths)
        if header:
            self._repeat_header(t)
        self._table_borders(t, header)
        # Word honours the cell widths only when every row repeats them.
        for row in t.rows:
            for j, cell in enumerate(row.cells):
                if j < len(widths):
                    cell.width = Cm(widths[j])
        if note:
            n = self.doc.add_paragraph()
            n.paragraph_format.space_before = Pt(2)
            n.paragraph_format.space_after = Pt(10)
            n.paragraph_format.line_spacing = 1.05
            rn = n.add_run(note)
            rn.font.size = Pt(8); rn.font.name = SERIF; rn.italic = True
            rn.font.color.rgb = MUTED
        else:
            self.doc.add_paragraph().paragraph_format.space_after = Pt(6)
        return self.tab_n

    def _fixed_layout(self, t, widths):
        """Without an explicit fixed layout and a tblGrid, Word and LibreOffice
        re-flow the columns and the per-cell widths are ignored."""
        tblPr = t._tbl.tblPr
        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        tblPr.append(layout)
        w = OxmlElement("w:tblW")
        w.set(qn("w:w"), str(int(sum(widths) * 567)))
        w.set(qn("w:type"), "dxa")
        tblPr.append(w)
        grid = t._tbl.find(qn("w:tblGrid"))
        if grid is not None:
            t._tbl.remove(grid)
        grid = OxmlElement("w:tblGrid")
        for cw in widths:
            gc = OxmlElement("w:gridCol")
            gc.set(qn("w:w"), str(int(cw * 567)))
            grid.append(gc)
        tblPr.addnext(grid)

    def _repeat_header(self, t):
        """Repeat the header row when a table breaks across pages."""
        tr = t.rows[0]._tr
        trPr = tr.get_or_add_trPr()
        el = OxmlElement("w:tblHeader")
        el.set(qn("w:val"), "true")
        trPr.append(el)

    def _table_borders(self, t, header):
        """Booktabs-style rules: top, below header, bottom."""
        tbl = t._tbl
        for i, row in enumerate(t.rows):
            last = (i == len(t.rows) - 1)
            for cell in row.cells:
                tcPr = cell._tc.get_or_add_tcPr()
                borders = OxmlElement("w:tcBorders")
                for edge in ("top", "bottom"):
                    show = ((edge == "top" and i == 0) or
                            (edge == "bottom" and header and i == 0) or
                            (edge == "bottom" and last))
                    el = OxmlElement(f"w:{edge}")
                    el.set(qn("w:val"), "single" if show else "nil")
                    el.set(qn("w:sz"), "10" if (i == 0 or last) else "4")
                    el.set(qn("w:color"), "1F3864" if show else "FFFFFF")
                    borders.append(el)
                for edge in ("left", "right"):
                    el = OxmlElement(f"w:{edge}")
                    el.set(qn("w:val"), "nil")
                    borders.append(el)
                tcPr.append(borders)

    def csv_table(self, csv, caption, cols, headers, key=None, fmt=None,
                  query=None, widths=None, size=8.4, note=None,
                  align_right=None, maxrows=None, sort=None, rename=None,
                  lead=None):
        """Render a results CSV directly, so the page cannot drift from the run."""
        d = pd.read_csv(self.tab / csv)
        if query:
            d = d.query(query)
        if sort:
            d = d.sort_values(sort)
        if maxrows:
            d = d.head(maxrows)
        fmt = fmt or {}
        rename = rename or {}
        rows = [headers]
        for _, r in d.iterrows():
            out = []
            for c in cols:
                v = r[c] if c in r else ""
                if c in fmt:
                    try:
                        v = fmt[c](v, r)
                    except Exception:
                        v = "" if pd.isna(v) else str(v)
                elif isinstance(v, float):
                    v = "" if pd.isna(v) else f"{v:.2f}"
                v = rename.get(str(v), v)
                out.append("" if (isinstance(v, float) and pd.isna(v)) else str(v))
            rows.append(out)
        return self.table(rows, caption, key=key, widths=widths, size=size,
                          note=note, align_right=align_right, lead=lead)

    # ── algorithm ────────────────────────────────────────────────────
    def algorithm(self, title, lines, note=None):
        self.alg_n += 1
        c = self.doc.add_paragraph()
        c.paragraph_format.space_before = Pt(10)
        c.paragraph_format.space_after = Pt(3)
        r = c.add_run(f"Algorithm {self.alg_n}. ")
        r.bold = True; r.font.size = Pt(9.5); r.font.name = SERIF
        r2 = c.add_run(title)
        r2.font.size = Pt(9.5); r2.font.name = SERIF
        t = self.doc.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = t.rows[0].cells[0]
        cell.width = Cm(TEXT_W_CM)
        cell.paragraphs[0]._p.getparent().remove(cell.paragraphs[0]._p)
        for depth, text, style in lines:
            p = cell.add_paragraph()
            p.paragraph_format.space_before = Pt(0.6)
            p.paragraph_format.space_after = Pt(0.6)
            p.paragraph_format.line_spacing = 1.02
            p.paragraph_format.left_indent = Cm(0.35 + 0.42 * depth)
            run = p.add_run(text)
            run.font.name = MONO
            run.font.size = Pt(8.2)
            run.bold = "b" in style
            run.italic = "i" in style
            run.font.color.rgb = MUTED if "c" in style else INK
        self._algo_box(t)
        if note:
            n = self.doc.add_paragraph()
            n.paragraph_format.space_before = Pt(2)
            n.paragraph_format.space_after = Pt(10)
            rn = n.add_run(note)
            rn.font.size = Pt(8); rn.font.name = SERIF; rn.italic = True
            rn.font.color.rgb = MUTED
        return self.alg_n

    def _algo_box(self, t):
        cell = t.rows[0].cells[0]
        tcPr = cell._tc.get_or_add_tcPr()
        borders = OxmlElement("w:tcBorders")
        for edge in ("top", "bottom"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "10")
            el.set(qn("w:color"), "1F3864")
            borders.append(el)
        for edge in ("left", "right"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "nil")
            borders.append(el)
        tcPr.append(borders)

    def save(self, path):
        self.doc.save(str(path))
        return path
