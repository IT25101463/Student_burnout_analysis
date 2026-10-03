from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from zipfile import ZipFile

ref = Path(r"D:\SLIIT\Year 02\Semester 01\SE\Project\Lab submission 1\2026-Y2-S1-MTR-02.docx")
doc = Document(ref)
print("PARAGRAPHS", len(doc.paragraphs), "TABLES", len(doc.tables), "SECTIONS", len(doc.sections))
for i, p in enumerate(doc.paragraphs[:80]):
    text = p.text.replace("\n", " ")[:160]
    if not text and not p.runs:
        continue
    fmt = p.paragraph_format
    runs=[]
    for r in p.runs[:4]:
        runs.append({
            "t": r.text[:40], "font": r.font.name, "size": r.font.size.pt if r.font.size else None,
            "b": r.bold, "i": r.italic, "u": r.underline,
        })
    print("P", i, "style=", p.style.name, "align=", p.alignment,
          "before=", fmt.space_before.pt if fmt.space_before else None,
          "after=", fmt.space_after.pt if fmt.space_after else None,
          "line=", fmt.line_spacing, "text=", repr(text), "runs=", runs)
for ti, table in enumerate(doc.tables):
    print("TABLE", ti, "rows", len(table.rows), "cols", len(table.columns), "style", table.style.name if table.style else None)
    for row in table.rows[:8]:
        print("  ", [cell.text[:80] for cell in row.cells])
for si, sec in enumerate(doc.sections):
    print("SECTION", si+1, "page", sec.page_width.inches, sec.page_height.inches,
          "margins", sec.left_margin.inches, sec.right_margin.inches, sec.top_margin.inches, sec.bottom_margin.inches,
          "header", sec.header_distance.inches, "footer", sec.footer_distance.inches)
    print(" HEADER", [p.text for p in sec.header.paragraphs], "tables", len(sec.header.tables))
    print(" FOOTER", [p.text for p in sec.footer.paragraphs], "tables", len(sec.footer.tables))
print("STYLES")
for name in ["Normal", "Title", "Heading 1", "Heading 2", "Heading 3", "Body", "Other_Heading"]:
    if name not in doc.styles:
        continue
    s=doc.styles[name]
    print(name, "font", s.font.name, "size", s.font.size.pt if s.font.size else None,
          "bold", s.font.bold, "italic", s.font.italic,
          "before", s.paragraph_format.space_before.pt if s.paragraph_format.space_before else None,
          "after", s.paragraph_format.space_after.pt if s.paragraph_format.space_after else None,
          "line", s.paragraph_format.line_spacing)
with ZipFile(ref) as zf:
    for name in ["word/document.xml", "word/styles.xml", "word/settings.xml"]:
        data=zf.read(name)
        print("PART", name, len(data))
    media=[n for n in zf.namelist() if n.startswith("word/media/")]
    print("MEDIA", media)
