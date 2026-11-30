import io
import re
import markdown
from docx import Document
from xhtml2pdf import pisa


def _add_runs(paragraph, text):
    for part in re.split(r"(\*\*[^*]+\*\*)", text):
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            paragraph.add_run(part[2:-2]).bold = True
        else:
            paragraph.add_run(part)


def md_to_docx(md: str) -> bytes:
    doc = Document()
    lines = md.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()

        # Tables
        if line.strip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            if rows:
                ncols = max(len(r) for r in rows)
                table = doc.add_table(rows=len(rows), cols=ncols)
                table.style = "Table Grid"
                for r, row in enumerate(rows):
                    for c, text in enumerate(row):
                        _add_runs(table.cell(r, c).paragraphs[0], text)
                        if r == 0:
                            for run in table.cell(r, c).paragraphs[0].runs:
                                run.bold = True
            continue

        m = re.match(r"(#{1,6})\s+(.*)", line)
        if m:
            doc.add_heading(m.group(2).replace("**", ""), level=min(len(m.group(1)), 4))
        elif re.match(r"\s*[-*•]\s+", line):
            p = doc.add_paragraph(style="List Bullet")
            _add_runs(p, re.sub(r"^\s*[-*•]\s+", "", line))
        elif line.strip():
            _add_runs(doc.add_paragraph(), line.strip())
        i += 1

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def md_to_pdf(md: str) -> bytes:
    md = re.sub(r"([^\n])\n(\s*[-*] )", r"\1\n\n\2", md)  # blank line before lists
    body = markdown.markdown(md, extensions=["tables"])
    html = f"""<html><head><style>
    body {{ font-family: Helvetica; font-size: 10pt; }}
    h1 {{ font-size: 18pt; }} h2 {{ font-size: 14pt; }} h3 {{ font-size: 12pt; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ border: 1px solid #888; padding: 4px; font-size: 9pt; }}
    th {{ background-color: #eeeeee; }}
    </style></head><body>{body}</body></html>"""
    buf = io.BytesIO()
    pisa.CreatePDF(html, dest=buf)
    return buf.getvalue()