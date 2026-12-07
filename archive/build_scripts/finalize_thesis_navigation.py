from pathlib import Path
import re

from docx import Document
from pypdf import PdfReader


WORK = Path(__file__).resolve().parents[1]
DOCX = WORK / "report" / "Student_Burnout_Analysis_Thesis.docx"
PDF = WORK / "report" / "_thesis_qa" / "Student_Burnout_Analysis_Thesis_pass1.pdf"


def norm(text):
    return re.sub(r"\s+", " ", text or "").strip()


pages = [norm(page.extract_text()) for page in PdfReader(PDF).pages]
chapter_one = "Chapter 1 Introduction and Problem Statement"
# The first occurrences are in the table of contents. The front matter occupies
# eight physical pages, so search only after it for the actual Chapter 1 page.
body_index = next(i for i, text in enumerate(pages) if i >= 8 and chapter_one in text)

entries = [
    ("Chapter 1  Introduction and Problem Statement", "Chapter 1 Introduction and Problem Statement"),
    ("Chapter 2  Literature Review", "Chapter 2 Literature Review"),
    ("Chapter 3  Dataset Description", "Chapter 3 Dataset Description"),
    ("Chapter 4  Preprocessing and Exploratory Data Analysis", "Chapter 4 Preprocessing and Exploratory Data Analysis"),
    ("Chapter 5  Model Design and Implementation", "Chapter 5 Model Design and Implementation"),
    ("Chapter 6  Evaluation and Comparison", "Chapter 6 Evaluation and Comparison"),
    ("Chapter 7  Ethical Considerations Bias Mitigation and AI Transparency", "Chapter 7 Ethical Considerations Bias Mitigation and AI Transparency"),
    ("Chapter 8  Reflections Conclusions and Future Work", "Chapter 8 Reflections Conclusions and Future Work"),
    ("Chapter 9  References", "Chapter 9 References"),
    ("Appendix A  Data Dictionary Summary", "Appendix A Data Dictionary Summary"),
    ("Appendix B  Experiment and Reproducibility Record", "Appendix B Experiment and Reproducibility Record"),
    ("Appendix C  Complete Model Comparisons", "Appendix C Complete Model Comparisons"),
]

figures = [
    "Figure 3.1", "Figure 3.2", "Figure 4.1", "Figure 4.2", "Figure 4.3",
    "Figure 4.4", "Figure 4.5", "Figure 6.1", "Figure 6.2",
]

tables = [
    "Table 1.1", "Table 2.1", "Table 3.1", "Table 3.2", "Table 4.1",
    "Table 4.2", "Table 5.1", "Table 5.2", "Table 5.3", "Table 6.1",
    "Table 6.2", "Table 7.1", "Table 7.2", "Table 8.1",
]


def printed_page(search):
    for i in range(body_index, len(pages)):
        if search in pages[i]:
            return str(i - body_index + 1)
    raise RuntimeError(f"Could not locate {search!r} in rendered PDF")


page_map = {label: printed_page(search) for label, search in entries}
page_map.update({label: printed_page(label) for label in figures})
page_map.update({label: printed_page(label) for label in tables})

doc = Document(DOCX)
replaced = set()
for paragraph in doc.paragraphs:
    text = paragraph.text.strip()
    for label, page in page_map.items():
        if text.startswith(label) and text.endswith("00"):
            for run in reversed(paragraph.runs):
                if "00" in run.text:
                    run.text = run.text.replace("00", page)
                    replaced.add(label)
                    break

missing = set(page_map) - replaced
if missing:
    raise RuntimeError(f"Navigation entries were not updated: {sorted(missing)}")

doc.save(DOCX)
for label in sorted(page_map):
    print(f"{label}: {page_map[label]}")
