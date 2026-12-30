"""DOCX to PDF without Microsoft Word. Uses LibreOffice if installed, else plain Python."""
import html
import os
import shutil
import subprocess
import tempfile

import pymupdf
from docx import Document
from docx.table import Table


def with_libreoffice(source, target):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return False
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", folder, source],
                       check=True, capture_output=True, timeout=120)
        made = os.path.join(folder, os.path.splitext(os.path.basename(source))[0] + ".pdf")
        shutil.move(made, target)
    return True


def with_python(source, target):
    """Keeps paragraphs, headings and tables. Layout and automatic numbering are lost."""
    parts = []
    for block in Document(source).iter_inner_content():
        if isinstance(block, Table):
            for row in block.rows:
                cells = []
                for cell in row.cells:
                    if cell.text not in cells:   # merged cells repeat
                        cells.append(cell.text)
                parts.append(f"<p>{html.escape(' | '.join(cells))}</p>")
        elif block.text.strip():
            tag = "h3" if block.style.name.startswith("Heading") else "p"
            parts.append(f"<{tag}>{html.escape(block.text)}</{tag}>")

    story = pymupdf.Story(html="".join(parts) or "<p></p>")
    writer = pymupdf.DocumentWriter(target)
    paper = pymupdf.paper_rect("a4")
    more = True
    while more:
        device = writer.begin_page(paper)
        more, _ = story.place(paper + (50, 50, -50, -50))
        story.draw(device)
        writer.end_page()
    writer.close()


def docx_to_pdf(source, target):
    if not with_libreoffice(source, target):
        with_python(source, target)
