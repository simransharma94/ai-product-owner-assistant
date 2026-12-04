import io
import re
import markdown
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import RGBColor, Pt
from xhtml2pdf import pisa

NAVY = "1F2D4D"
LINE = "C9D1E0"


# ---------- header / metadata ----------
def build_meta(state: dict) -> dict:
    name = state.get("product_name") or "Product"
    ptype = state.get("product_type") or ""
    return {
        "title": f"{name} — {ptype}" if ptype else name,
        "version": state.get("version") or "1.0 (Draft)",
        "author": state.get("author") or "Not given",
        "platform": state.get("platform") or "To be defined",
        "product": name,
    }


def header_md(meta: dict) -> str:
    return (
        f"**PRODUCT REQUIREMENTS DOCUMENT**\n\n# {meta['title']}\n\n"
        f"**Version:** {meta['version']} &nbsp;|&nbsp; **Author:** {meta['author']} "
        f"&nbsp;|&nbsp; **Platform:** {meta['platform']} &nbsp;|&nbsp; **Product:** {meta['product']}\n\n---\n"
    )


# ---------- stories as a table ----------
def format_stories(text: str) -> str:
    out = []
    for line in text.splitlines():
        s = line.strip()
        if re.match(r"\W*US\d+\s*[–-]", s):
            out.append(f"\n#### {s.lstrip('#* ').strip()}\n")
        elif s.startswith("Epic:"):
            out.append(f"**Epic:** {s[5:].strip()}\n")
        elif s.startswith("User story:"):
            out.append(f"**User story:** {s[11:].strip()}\n")
        elif s.startswith("Traces to:"):
            out.append(f"**Traces to:** {s[10:].strip()}\n")
        elif s.lower().startswith("acceptance criteria"):
            out.append("**Acceptance criteria:**\n")
        elif s.startswith("- "):
            out.append(s)
        elif s:
            out.append(s)
    return "\n".join(out)

    def c(x):
        return x.replace("|", "/").replace("\n", " ")

    rows = ["| ID | Title and Epic | User Story | Acceptance Criteria |", "|---|---|---|---|"]
    for st in stories:
        title = f"**{c(st['title'])}**<br>Epic: {c(st['epic'])}<br>Traces to: {c(st['trace'])}"
        ac = "<br>".join(f"{i}. {c(a)}" for i, a in enumerate(st["ac"], 1)) or "To be defined"
        rows.append(f"| {st['id']} | {title} | {c(st['story'])} | {ac} |")
    return "\n".join(rows)


# ---------- Word ----------
def _shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def _add_runs(paragraph, text, color=None):
    text = re.sub(r"<br\s*/?>", "\n", text).replace("&nbsp;", " ")
    for part in re.split(r"(\*\*[^*]+\*\*)", text):
        bold = part.startswith("**") and part.endswith("**") and len(part) > 4
        run = paragraph.add_run(part[2:-2] if bold else part)
        run.bold = bold or None
        if color:
            run.font.color.rgb = RGBColor.from_string(color)


def md_to_docx(md: str, meta: dict | None = None) -> bytes:
    doc = Document()
    doc.styles["Normal"].font.name = "Arial"
    doc.styles["Normal"].font.size = Pt(10)
    if meta:
        p = doc.add_paragraph()
        r = p.add_run("PRODUCT REQUIREMENTS DOCUMENT")
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor.from_string(NAVY)
        t = doc.add_paragraph()
        r = t.add_run(meta["title"])
        r.bold = True
        r.font.size = Pt(22)
        r.font.color.rgb = RGBColor.from_string("111827")
        for k in ("version", "author", "platform", "product"):
            mp = doc.add_paragraph()
            mp.paragraph_format.space_after = Pt(0)
            mp.add_run(f"{k.capitalize()}: ").bold = True
            mp.add_run(meta[k])
        doc.add_paragraph("_" * 90)

    lines = md.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if line.strip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [x.strip() for x in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", x) for x in cells):
                    rows.append(cells)
                i += 1
            if rows:
                ncols = max(len(r) for r in rows)
                table = doc.add_table(rows=len(rows), cols=ncols)
                table.style = "Table Grid"
                for r, row in enumerate(rows):
                    for ci in range(ncols):
                        cell = table.cell(r, ci)
                        text = row[ci] if ci < len(row) else ""
                        if r == 0:
                            _shade(cell, NAVY)
                            _add_runs(cell.paragraphs[0], text, color="FFFFFF")
                            for run in cell.paragraphs[0].runs:
                                run.bold = True
                        else:
                            _add_runs(cell.paragraphs[0], text)
                        for run in cell.paragraphs[0].runs:
                            run.font.size = Pt(8.5)
                doc.add_paragraph()
            continue
        m = re.match(r"(#{1,6})\s+(.*)", line)
        if m:
            h = doc.add_heading(m.group(2).replace("**", ""), level=min(len(m.group(1)), 3))
            for run in h.runs:
                run.font.color.rgb = RGBColor.from_string(NAVY)
        elif re.match(r"\s*[-*•]\s+", line):
            _add_runs(doc.add_paragraph(style="List Bullet"), re.sub(r"^\s*[-*•]\s+", "", line))
        elif line.strip() and line.strip() != "---":
            _add_runs(doc.add_paragraph(), line.strip())
        i += 1
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


# ---------- PDF ----------
_REPL = {"→": "->", "➔": "->", "➜": "->", "▶": ">", "►": ">", "▼": "v", "■": "-", "█": "-",
         "─": "-", "━": "-", "│": "|", "✓": "[x]", "✔": "[x]"}


def _clean(text: str) -> str:
    for k, v in _REPL.items():
        text = text.replace(k, v)
    text = re.sub(r"```[a-zA-Z]*\n?", "", text)
    return text.encode("cp1252", "ignore").decode("cp1252")


def md_to_pdf(md: str, meta: dict | None = None) -> bytes:
    md = _clean(md)
    md = re.sub(r"([^\n])\n(\s*[-*] )", r"\1\n\n\2", md)
    body = markdown.markdown(md, extensions=["tables"])
    head = ""
    if meta:
        m = {k: _clean(v) for k, v in meta.items()}
        head = f"""
        <div class="label">PRODUCT REQUIREMENTS DOCUMENT</div>
        <div class="title">{m['title']}</div>
        <table class="meta"><tr>
          <td><b>Version:</b> {m['version']}</td><td align="right"><b>Author:</b> {m['author']}</td></tr>
          <tr><td><b>Platform:</b> {m['platform']}</td><td align="right"><b>Product:</b> {m['product']}</td></tr></table>
        <div class="rule"></div>"""
    html = f"""<html><head><style>
    @page {{ size: A4; margin: 1.8cm;
        @frame footer {{ -pdf-frame-content: footer; bottom: 0.6cm; margin-left: 1.8cm; margin-right: 1.8cm; height: 1cm; }} }}
    body {{ font-family: Helvetica; font-size: 10pt; color: #2b3445; line-height: 1.4; }}
    .label {{ color: #{NAVY}; font-size: 9pt; font-weight: bold; letter-spacing: 2px; }}
    .title {{ color: #111827; font-size: 22pt; font-weight: bold; padding-top: 4px; padding-bottom: 6px; }}
    table.meta {{ width: 100%; border: 0; }}
    table.meta td {{ border: 0; padding: 2px 0; font-size: 9.5pt; color: #4b5563; }}
    .rule {{ border-top: 3px solid #{NAVY}; margin-top: 6px; margin-bottom: 8px; }}
    h2 {{ color: #{NAVY}; font-size: 14pt; border-bottom: 1px solid #{LINE}; padding-top: 12px; padding-bottom: 3px; }}
    h3 {{ color: #{NAVY}; font-size: 11pt; }}
    h4 {{ color: #{NAVY}; font-size: 10.5pt; padding-top: 8px; }}
    table {{ width: 100%; border: 1px solid #{LINE}; margin-top: 4px; margin-bottom: 8px; }}
    th {{ background-color: #{NAVY}; color: #ffffff; border: 1px solid #{NAVY}; padding: 4px; font-size: 8.5pt; text-align: left; }}
    td {{ border: 1px solid #{LINE}; padding: 4px; font-size: 8.5pt; vertical-align: top; }}
    </style></head><body>{head}{body}
    <div id="footer" style="text-align:center; color:#888888; font-size:8pt;">Page <pdf:pagenumber></div>
    </body></html>"""
    buf = io.BytesIO()
    pisa.CreatePDF(html, dest=buf)
    return buf.getvalue()