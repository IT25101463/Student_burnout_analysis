from pathlib import Path
import hashlib
import shutil

import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = Path(r"D:\SLIIT\Year 02\Semester 01\SE\Project\Lab submission 1\2026-Y2-S1-MTR-02.docx")
REFERENCE_SHA256 = "6F64FE2FC423B5EBF8AE9C05992D4722D14081FB789102153DBA3DC99861CFE1"
OUTPUT = ROOT / "report" / "Student_Burnout_Analysis_Thesis.docx"
QA = ROOT / "report" / "_thesis_qa"
LOGO = ROOT / "report" / "_stage10_template_qa" / "sliit_logo.png"
EDA = ROOT / "results" / "eda_visualizations"
MODEL_PLOTS = ROOT / "results" / "model_visualizations" / "group_comparison"
RESULTS = ROOT / "results" / "model_results"
DATA_DICT = ROOT / "results" / "outputs" / "data_dictionary.csv"

GROUP_ID = "2026-Y2-S1-MTR-02"
PROJECT_TITLE = "Student Burnout Analysis"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def set_run_font(run, size=None, bold=None, italic=None, color="000000"):
    run.font.name = "Times New Roman"
    rpr = run._element.get_or_add_rPr()
    for key in ("ascii", "hAnsi", "eastAsia", "cs"):
        rpr.rFonts.set(qn(f"w:{key}"), "Times New Roman")
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)


def set_picture_alt(run, description):
    doc_props = run._r.xpath(".//wp:docPr")
    if doc_props:
        doc_props[0].set("descr", description)
        doc_props[0].set("title", description)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=75, start=95, bottom=75, end=95):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color="D9D9D9", size="6"):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = borders.find(qn(f"w:{edge}"))
        if tag is None:
            tag = OxmlElement(f"w:{edge}")
            borders.append(tag)
        tag.set(qn("w:val"), "single")
        tag.set(qn("w:sz"), size)
        tag.set(qn("w:space"), "0")
        tag.set(qn("w:color"), color)


def add_page_border(section):
    sect_pr = section._sectPr
    old = sect_pr.find(qn("w:pgBorders"))
    if old is not None:
        sect_pr.remove(old)
    borders = OxmlElement("w:pgBorders")
    borders.set(qn("w:offsetFrom"), "page")
    for edge in ("top", "left", "bottom", "right"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), "8")
        node.set(qn("w:space"), "24")
        node.set(qn("w:color"), "000000")
        borders.append(node)
    sect_pr.append(borders)


def add_page_number(paragraph):
    run = paragraph.add_run()
    set_run_font(run, 10.5)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    value = OxmlElement("w:t")
    value.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, separate, value, end])


def clear_container(container):
    for p in container.paragraphs:
        for child in list(p._p):
            p._p.remove(child)
    for table in list(container.tables):
        container._element.remove(table._tbl)


def configure_section(section, header_text=None, start=None, number_format="decimal"):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.header_distance = Inches(0.5)
    section.footer_distance = Inches(0.5)
    add_page_border(section)
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    clear_container(section.header)
    clear_container(section.footer)

    if header_text:
        hp = section.header.paragraphs[0]
        hp.paragraph_format.tab_stops.add_tab_stop(Inches(6.25), WD_TAB_ALIGNMENT.RIGHT)
        left = hp.add_run(header_text)
        set_run_font(left, 10.2)
        hp.add_run("\t")
        right = hp.add_run(f"Group {GROUP_ID}")
        set_run_font(right, 10.2)

    if header_text is not None:
        fp = section.footer.paragraphs[0]
        fp.paragraph_format.tab_stops.add_tab_stop(Inches(3.12), WD_TAB_ALIGNMENT.CENTER)
        title = fp.add_run(PROJECT_TITLE)
        set_run_font(title, 10.2, italic=True)
        fp.add_run("\t")
        add_page_number(fp)

    pg_num = section._sectPr.find(qn("w:pgNumType"))
    if pg_num is None:
        pg_num = OxmlElement("w:pgNumType")
        section._sectPr.append(pg_num)
    pg_num.set(qn("w:fmt"), number_format)
    if start is None:
        pg_num.attrib.pop(qn("w:start"), None)
    else:
        pg_num.set(qn("w:start"), str(start))


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(6 if level > 1 else 3)
    p.paragraph_format.space_after = Pt(5 if level == 1 else 3)
    r = p.add_run(text)
    set_run_font(r, 16 if level == 1 else (13 if level == 2 else 11.5), bold=True)
    return p


def add_front_heading(doc, text):
    p = doc.add_paragraph(style="Title")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(16)
    r = p.add_run(text)
    set_run_font(r, 16, bold=True)
    return p


def add_body(doc, text, bold_lead=None, italic=False, keep=False):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.08
    p.paragraph_format.keep_together = keep
    if bold_lead and text.startswith(bold_lead):
        r1 = p.add_run(bold_lead)
        set_run_font(r1, 11.2, bold=True)
        r2 = p.add_run(text[len(bold_lead):])
        set_run_font(r2, 11.2, italic=italic)
    else:
        r = p.add_run(text)
        set_run_font(r, 11.2, italic=italic)
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.18)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.05
        r = p.add_run(f"- {item}")
        set_run_font(r, 11.0)


def add_numbered(doc, items):
    for i, item in enumerate(items, start=1):
        p = doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.32)
        p.paragraph_format.first_line_indent = Inches(-0.24)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(f"{i}. {item}")
        set_run_font(r, 11.0)


def add_chapter(doc, number, title, first=False):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(section, f"Chapter {number}  {title}", start=1 if first else None)
    add_heading(doc, f"Chapter {number}  {title}", 1)
    return section


def cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    if tr_pr.find(qn("w:cantSplit")) is None:
        tr_pr.append(OxmlElement("w:cantSplit"))


def add_caption(doc, text, before=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = before
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(3 if before else 6)
    r = p.add_run(text)
    set_run_font(r, 9.7, italic=True)
    return p


def add_table(doc, caption, headers, rows, widths, font_size=9.1):
    add_caption(doc, caption, before=True)
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    cant_split(table.rows[0])
    for j, header in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.width = Inches(widths[j])
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_shading(cell, "1F4E78")
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(str(header))
        set_run_font(r, font_size, bold=True, color="FFFFFF")
    for i, row in enumerate(rows):
        cells = table.add_row().cells
        cant_split(table.rows[-1])
        for j, value in enumerate(row):
            cell = cells[j]
            cell.width = Inches(widths[j])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            if i % 2 == 1:
                set_cell_shading(cell, "EAF2F8")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 or len(str(value)) > 18 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(str(value))
            set_run_font(r, font_size)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    return table


def add_figure(doc, path, width, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(path), width=Inches(width))
    set_picture_alt(run, caption)
    add_caption(doc, caption, before=False)


def add_toc_entry(doc, label, level=0):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3 * level)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.1), WD_TAB_ALIGNMENT.RIGHT)
    r1 = p.add_run(label)
    set_run_font(r1, 11.0, bold=(level == 0))
    r2 = p.add_run("\t")
    set_run_font(r2, 11.0)
    r3 = p.add_run("00")
    set_run_font(r3, 11.0)


if not REFERENCE.exists():
    raise FileNotFoundError(REFERENCE)
if sha256(REFERENCE) != REFERENCE_SHA256:
    raise RuntimeError("Reference template hash no longer matches the template contract")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
QA.mkdir(parents=True, exist_ok=True)
shutil.copy2(REFERENCE, OUTPUT)
doc = Document(OUTPUT)

# Replace the unrelated source body while retaining the template package and visual authority.
body = doc._body._element
sect_pr = body.sectPr
for child in list(body):
    if child is not sect_pr:
        body.remove(child)

for style in doc.styles:
    if hasattr(style, "font"):
        style.font.name = "Times New Roman"
        rpr = style._element.get_or_add_rPr()
        for key in ("ascii", "hAnsi", "eastAsia", "cs"):
            rpr.rFonts.set(qn(f"w:{key}"), "Times New Roman")
        style.font.color.rgb = RGBColor(0, 0, 0)

for style_name, size, bold in [
    ("Normal", 11.2, False), ("Title", 16, True), ("Heading 1", 16, True),
    ("Heading 2", 13, True), ("Heading 3", 11.5, True),
]:
    if style_name in doc.styles:
        style = doc.styles[style_name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = bold
        style.font.color.rgb = RGBColor(0, 0, 0)

# Cover page.
cover = doc.sections[0]
configure_section(cover, header_text=None, start=None)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(4)
logo_run = p.add_run()
logo_run.add_picture(str(LOGO), width=Inches(1.08))
set_picture_alt(logo_run, "Sri Lanka Institute of Information Technology logo")

cover_lines = [
    ("Undergraduate Project Thesis", 14, False, False, 7, None),
    ("Student Burnout Analysis", 16, False, True, 5, "Title"),
    ("Machine Learning Classification and Regression with Realistic Input Precision", 13, False, False, 18, None),
    ("IT2011 Artificial Intelligence and Machine Learning", 16, True, False, 4, None),
    ("2026 Year 2 Semester 1", 15, True, False, 9, None),
    (f"Group ID {GROUP_ID}", 14, True, False, 12, None),
]
for text, size, bold, italic, after, style in cover_lines:
    p = doc.add_paragraph(style=style)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(after)
    r = p.add_run(text)
    set_run_font(r, size, bold=bold, italic=italic)

members = [
    ("IT25100604", "Dharshan S"),
    ("IT25100689", "Jeniviya G A"),
    ("IT25100885", "Rithika R K"),
    ("IT25101235", "Marickar A A A"),
    ("IT25101414", "Nivetha"),
    ("IT25101463", "Anfas"),
]
cover_table = doc.add_table(rows=1, cols=2)
cover_table.alignment = WD_TABLE_ALIGNMENT.CENTER
cover_table.autofit = False
set_table_borders(cover_table, color="000000", size="8")
cover_table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
for j, header in enumerate(("Student ID", "Student Name")):
    cell = cover_table.rows[0].cells[j]
    cell.width = Inches(2.8)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_cell_margins(cell, 50, 80, 50, 80)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(header)
    set_run_font(r, 11.3, bold=True)
for sid, name in members:
    cells = cover_table.add_row().cells
    for j, value in enumerate((sid, name)):
        cells[j].width = Inches(2.8)
        cells[j].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cells[j], 38, 70, 38, 70)
        p = cells[j].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(value)
        set_run_font(r, 10.9)

doc.add_paragraph().paragraph_format.space_after = Pt(5)
for text in (
    "Faculty of Computing",
    "BSc Honours in Information Technology",
    "Sri Lanka Institute of Information Technology",
    "02 October 2026",
):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(1)
    r = p.add_run(text)
    set_run_font(r, 12.2)

# Front matter uses lower Roman numbering.
front = doc.add_section(WD_SECTION.NEW_PAGE)
configure_section(front, "Front Matter", start=1, number_format="lowerRoman")
add_front_heading(doc, "Declaration")
add_body(doc, "We declare that this thesis is based on the Student Burnout Analysis project completed by Group 2026-Y2-S1-MTR-02 for IT2011 Artificial Intelligence and Machine Learning. The analysis, model implementation, interpretation, and final conclusions are the responsibility of the group members listed on the title page. Sources and software used in the work are acknowledged in the references and AI usage declaration.")
add_body(doc, "The dataset and assignment materials were supplied for academic study. This document does not claim clinical validation, does not present the models as diagnostic systems, and does not report a real institutional deployment. Each member reviewed the contribution assigned to them and remains responsible for being able to explain the corresponding data-processing and modelling decisions.")
add_table(doc, "Table D1  Group declaration record", ["Student ID", "Student Name", "Signature", "Date"], [(sid, name, "", "") for sid, name in members], [1.35, 2.15, 1.45, 1.25], 9.4)

doc.add_page_break()
add_front_heading(doc, "Acknowledgements")
add_body(doc, "The group acknowledges the Faculty of Computing at the Sri Lanka Institute of Information Technology for providing the module framework, assignment specification, dataset, evaluation guidance, and opportunity to study an applied machine learning problem. The staged submission design encouraged the group to treat data understanding, validation, and ethical interpretation as core parts of the project rather than focusing only on model scores.")
add_body(doc, "We also acknowledge the open-source communities behind Python, pandas, NumPy, Matplotlib, seaborn, scikit-learn, imbalanced-learn, XGBoost, and LightGBM. These tools supported the reproducible notebooks and saved results used in this thesis. Generative AI assistance was used for structured drafting, debugging, and consistency checks, and all outputs were reviewed against executed notebooks and project evidence.")

doc.add_page_break()
add_front_heading(doc, "Abstract")
add_body(doc, "Student burnout can reduce motivation, academic engagement, attendance, and well-being. This project tested two supervised learning tasks on 2,000 supplied records: regression of a continuous burnout score and classification into Low, Medium, or High risk. The study emphasised defensible evaluation because the categorical target was strongly imbalanced and realistic user inputs would not normally contain six-decimal precision.")
add_body(doc, "A reproducible workflow audited data quality, unusual observations, leakage, redundancy, encoding, scaling, input precision, and class balancing. Fifteen direct predictors were retained and one stratified 80:20 split was reused. Transformations and optional Synthetic Minority Over-sampling Technique processing were fitted inside five-fold cross-validation pipelines. Six classifiers and six regressors were compared under full-precision, realistic-to-realistic, and precision-mismatch conditions.")
add_body(doc, "Extra Trees was selected as the most defensible classifier. Under realistic inputs it achieved cross-validation macro F1 of 0.631 and test macro F1 of 0.623 with a training-validation gap of 0.107. It recalled three of the five High-risk test cases, but High-risk precision was only 0.25. Gradient Boosting was selected for regression, with realistic cross-validation root mean squared error of 0.915, test root mean squared error of 0.934, mean absolute error of 0.712, and R-squared of 0.667. The results demonstrate useful academic screening behaviour but do not establish clinical validity. The High-risk class contained only 19 genuine training records and five test records, so larger independent data and human oversight are essential before any practical use.")
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
r = p.add_run("Keywords: student burnout, machine learning, classification, regression, class imbalance, cross-validation, realistic input precision")
set_run_font(r, 11.0, italic=True)

doc.add_page_break()
add_front_heading(doc, "Table of Contents")
toc_entries = [
    ("Chapter 1  Introduction and Problem Statement", 0),
    ("Chapter 2  Literature Review", 0),
    ("Chapter 3  Dataset Description", 0),
    ("Chapter 4  Preprocessing and Exploratory Data Analysis", 0),
    ("Chapter 5  Model Design and Implementation", 0),
    ("Chapter 6  Evaluation and Comparison", 0),
    ("Chapter 7  Ethical Considerations Bias Mitigation and AI Transparency", 0),
    ("Chapter 8  Reflections Conclusions and Future Work", 0),
    ("Chapter 9  References", 0),
    ("Appendix A  Data Dictionary Summary", 0),
    ("Appendix B  Experiment and Reproducibility Record", 0),
    ("Appendix C  Complete Model Comparisons", 0),
]
for label, level in toc_entries:
    add_toc_entry(doc, label, level)

doc.add_page_break()
add_front_heading(doc, "List of Figures")
figures = [
    "Figure 3.1  Risk-level distribution in the assigned dataset",
    "Figure 3.2  Correlation structure used during leakage review",
    "Figure 4.1  Distribution and domain review for possible outliers",
    "Figure 4.2  Full-precision and realistic-input comparison",
    "Figure 4.3  Scaling effect on continuous predictors",
    "Figure 4.4  Class distribution before and after SMOTE demonstration",
    "Figure 4.5  Integrated leakage-safe preprocessing workflow",
    "Figure 6.1  Classification performance and overfitting comparison",
    "Figure 6.2  Regression performance and overfitting comparison",
]
for label in figures:
    add_toc_entry(doc, label, 0)

doc.add_page_break()
add_front_heading(doc, "List of Tables")
tables = [
    "Table 1.1  Research questions and evaluation evidence",
    "Table 2.1  Algorithms and their role in the project",
    "Table 3.1  Dataset profile",
    "Table 3.2  Predictor groups and examples",
    "Table 4.1  Preprocessing decisions",
    "Table 4.2  Realistic precision rules",
    "Table 5.1  Model ownership and parameter focus",
    "Table 5.2  Experiment conditions",
    "Table 5.3  Evaluation metrics",
    "Table 6.1  Classification comparison",
    "Table 6.2  Regression comparison",
    "Table 7.1  Ethical risks and safeguards",
    "Table 7.2  AI tool usage declaration",
    "Table 8.1  Member contributions",
]
for label in tables:
    add_toc_entry(doc, label, 0)

doc.add_page_break()
add_front_heading(doc, "Abbreviations")
abbr_rows = [
    ("AI", "Artificial Intelligence"), ("CV", "Cross-validation"),
    ("EDA", "Exploratory Data Analysis"), ("F1", "Harmonic mean of precision and recall"),
    ("GBR", "Gradient Boosting Regressor"), ("KNN", "K-nearest neighbours"),
    ("MAE", "Mean Absolute Error"), ("ML", "Machine Learning"),
    ("RMSE", "Root Mean Squared Error"), ("R-squared", "Coefficient of determination"),
    ("SMOTE", "Synthetic Minority Over-sampling Technique"), ("SVM", "Support Vector Machine"),
    ("SVR", "Support Vector Regression"),
]
add_table(doc, "Table F1  Abbreviations used in the thesis", ["Abbreviation", "Meaning"], abbr_rows, [1.6, 4.6], 9.6)

# Chapter 1.
add_chapter(doc, 1, "Introduction and Problem Statement", first=True)
add_heading(doc, "1.1 Background", 2)
add_body(doc, "Burnout describes a state of sustained exhaustion and reduced effectiveness associated with prolonged demands. In educational settings, students may experience heavy assessment loads, time pressure, financial stress, reduced sleep, social difficulties, and emotional strain at the same time. These factors can affect engagement and academic progress, but they are not interchangeable with a clinical diagnosis. A computational model can identify patterns in an assigned dataset, yet it cannot independently determine why an individual student is struggling or what support is appropriate.")
add_body(doc, "Machine learning offers a structured way to study relationships among academic, behavioural, and self-reported indicators. Regression can estimate a continuous outcome, while classification can summarise observations into risk categories. The value of such models depends on the quality of the data, the separation between predictors and targets, the validation design, and the way uncertainty is communicated. These requirements are especially important when the smallest class represents students who may need the most careful support.")
add_heading(doc, "1.2 Problem statement", 2)
add_body(doc, "The project addressed two connected problems. First, it estimated burnout_score as a continuous variable. Second, it predicted risk_level as Low, Medium, or High. The categorical label was derived from the continuous score, so the two targets could not be used to predict one another. The main technical challenge was to compare several algorithms without target leakage, validation contamination, or misleading reliance on accuracy. The main practical challenge was to test whether models remained useful when predictor values were entered at realistic precision rather than the artificial six-decimal precision present in the file.")
add_body(doc, "A further challenge was severe class imbalance. Only 24 of 2,000 records were labelled High risk. The shared split placed 19 of those records in training and five in testing. This meant that one test prediction changed High-risk recall by 0.20. Any apparently strong minority-class result therefore required explicit qualification.")
add_heading(doc, "1.3 Aim", 2)
add_body(doc, "The aim was to design and evaluate a reproducible machine learning workflow that predicts student burnout score and risk level from direct student indicators while controlling leakage, overfitting, class imbalance, and unrealistic input precision.")
add_heading(doc, "1.4 Objectives", 2)
add_numbered(doc, [
    "Audit the supplied dataset for missing values, duplicates, invalid ranges, rare observations, and derived variables.",
    "Select direct predictors for classification and regression while excluding target proxies and duplicated concepts.",
    "Build one shared preprocessing pipeline with fold-safe encoding, scaling, and optional SMOTE.",
    "Compare six classification and six regression algorithms using identical data splits and five-fold cross-validation.",
    "Measure generalisation through final-test metrics and explicit training-validation gaps.",
    "Evaluate full-precision, realistic-to-realistic, and precision-mismatch conditions.",
    "Select models from combined evidence and document ethical limits, AI assistance, and future requirements.",
])
add_heading(doc, "1.5 Research questions", 2)
rq_rows = [
    ("RQ1", "Which classifier provides the most defensible macro-level and High-risk screening performance?", "CV macro F1, test macro F1, balanced accuracy, per-class recall, training-CV gap"),
    ("RQ2", "Which regressor best balances prediction error, explained variance, and generalisation?", "CV and test RMSE, MAE, R-squared, training-CV RMSE gap"),
    ("RQ3", "How does realistic input precision affect performance?", "Full/full, realistic/realistic, and full/realistic results on identical rows"),
    ("RQ4", "What limits the reliability and ethical use of the models?", "Class counts, error consequences, dataset provenance, subgroup and deployment requirements"),
]
add_table(doc, "Table 1.1  Research questions and evaluation evidence", ["ID", "Research question", "Evidence"], rq_rows, [0.65, 3.05, 2.5], 8.9)
add_heading(doc, "1.6 Scope and contributions", 2)
add_body(doc, "The study covered the supplied 2,000-row dataset, the documented preprocessing decisions, twelve member-owned models, a single group comparison, and a thesis based on executed outputs. It did not collect new participants, diagnose burnout, deploy a live application, or evaluate interventions. The main contributions were a leakage-safe shared pipeline, an explicit realistic-input experiment, an overfitting comparison across algorithms, and a cautious model-selection argument that did not depend on the highest isolated test score.")
add_heading(doc, "1.7 Thesis organisation", 2)
add_body(doc, "Chapter 2 reviews the conceptual and machine learning foundations. Chapter 3 describes the dataset and targets. Chapter 4 explains preprocessing and exploratory analysis. Chapter 5 presents model design and implementation. Chapter 6 reports the comparative results and answers the research questions. Chapter 7 addresses ethics, bias, privacy, and AI transparency. Chapter 8 concludes the study and proposes future work. Chapter 9 lists the references, followed by appendices containing data, experiment, and model records.")

# Chapter 2.
add_chapter(doc, 2, "Literature Review")
add_heading(doc, "2.1 Burnout in educational contexts", 2)
add_body(doc, "Early burnout research described exhaustion, depersonalisation or cynicism, and reduced personal accomplishment as related dimensions rather than a single simple symptom (Maslach and Jackson, 1981). Later work adapted the concept to students, where exhaustion can arise from study demands, cynicism can appear as distancing from learning, and reduced efficacy can affect confidence and persistence (Schaufeli et al., 2002). The School Burnout Inventory similarly emphasised exhaustion, cynicism, and inadequacy in an educational context (Salmela-Aro et al., 2009). These instruments show why model outputs should not be treated as diagnoses unless the target was constructed from a validated assessment and tested in an appropriate population.")
add_body(doc, "The assigned dataset combines academic, emotional, lifestyle, social, and financial indicators. These categories are plausible correlates of student difficulty, but the file alone does not establish causal relationships. For example, reduced sleep may accompany high stress, yet a predictive association does not prove that changing sleep alone will change the outcome. This thesis therefore uses the language of prediction and screening rather than causation.")
add_heading(doc, "2.2 Supervised prediction of burnout", 2)
add_body(doc, "A continuous score can preserve more variation than a categorical label and supports regression metrics that describe average error. A risk category is easier to communicate but loses information at class boundaries. In this project the classification target was derived from the regression target, so the tasks provide two views of the same labelled outcome. Keeping them separate prevents leakage and allows the group to compare whether a coarse screening label or a continuous estimate is more stable.")
add_heading(doc, "2.3 Algorithms considered", 2)
algo_rows = [
    ("Random Forest", "Classifier and regressor", "Bagged trees reduce variance and capture nonlinear interactions", "Can still overfit with deep trees and small leaves"),
    ("Extra Trees", "Classifier and regressor", "Additional randomisation can reduce variance and train efficiently", "Minority behaviour may remain unstable with very few cases"),
    ("Gradient Boosting", "Regressor", "Sequential shallow trees model residual structure", "Needs controlled depth and learning rate"),
    ("XGBoost", "Classifier and regressor", "Regularised boosting with sampling and efficient optimisation", "Flexible search can overfit small data"),
    ("LightGBM", "Classifier and regressor", "Efficient boosting with leaf-wise growth", "Leaf-wise growth requires constraints on small datasets"),
    ("SVM and SVR", "Classifier and regressor", "Margin-based nonlinear modelling after scaling", "Sensitive to C, gamma, scaling, and overlap"),
    ("KNN", "Classifier", "Simple local similarity model", "Small neighbour counts can memorise the training set"),
]
add_table(doc, "Table 2.1  Algorithms and their role in the project", ["Algorithm", "Task", "Strength", "Main risk"], algo_rows, [1.25, 1.2, 2.15, 1.6], 8.1)
add_body(doc, "Random Forest uses bootstrap aggregation and random feature subsets to combine diverse trees (Breiman, 2001). Extra Trees increases randomisation when choosing splits (Geurts, Ernst, and Wehenkel, 2006). Gradient Boosting fits successive learners to correct earlier residuals (Friedman, 2001). XGBoost and LightGBM provide efficient regularised boosting implementations (Chen and Guestrin, 2016; Ke et al., 2017). SVM and SVR use margin-based objectives and kernels, while KNN predicts from nearby training examples. The selected set therefore spans bagging, randomised trees, boosting, margin methods, and instance-based learning.")
add_heading(doc, "2.4 Class imbalance and metric selection", 2)
add_body(doc, "Accuracy can be high when a model predicts the majority class well and ignores the rare class. Macro F1 gives each class equal weight, balanced accuracy averages recall across classes, and per-class precision and recall reveal whether the High-risk group is found at the cost of many false alarms. Precision-recall analysis is often more informative than receiver-operating-characteristic summaries under strong imbalance (Saito and Rehmsmeier, 2015). The project therefore used macro F1 for classifier selection and retained the full class report.")
add_body(doc, "SMOTE creates synthetic minority examples between existing minority neighbours (Chawla et al., 2002). It can help a learner see a more balanced training distribution, but it does not add genuinely new cases. Applying SMOTE before cross-validation can contaminate validation folds with synthetic points related to training observations. The project avoided this by placing SMOTE inside the pipeline fitted separately within each training fold.")
add_heading(doc, "2.5 Validation leakage and overfitting", 2)
add_body(doc, "Preprocessing can leak information when an encoder, scaler, feature selector, or sampler is fitted before validation. The validation fold then influences the representation used for training. Model selection can also become optimistic when the final test set is repeatedly inspected. The project addressed these risks by using one untouched final test set, fitting transformations inside five-fold cross-validation, selecting parameters from cross-validation only, and evaluating the chosen configuration once on the final test rows.")
add_body(doc, "Overfitting was evaluated through the difference between training and cross-validation performance. A high training score is not evidence of usefulness when validation performance is much lower. This comparison was central to the final decision because several flexible models produced apparently impressive training results on only 1,600 training observations.")
add_heading(doc, "2.6 Research gap addressed by the project", 2)
add_body(doc, "Many classroom comparisons stop after reporting the best score. This project added two practical controls. First, it compared performance under predictor precision that resembles user entry. Second, it retained negative evidence, including large training-validation gaps and weak High-risk precision. The resulting recommendation favoured stable and explainable configurations over the highest single number.")

# Chapter 3.
add_chapter(doc, 3, "Dataset Description")
add_heading(doc, "3.1 Dataset source and structure", 2)
add_body(doc, "The module coordinators supplied student_burnout_sample_2000.csv for the group assignment. The file contains 2,000 observations and 23 variables. No external rows were added. The variables cover demographics, academic conditions, emotional indicators, sleep and activity, social and financial factors, digital behaviour, the continuous burnout score, and the categorical risk label.")
dataset_rows = [
    ("Observations", "2,000", "One row per supplied student record"),
    ("Raw variables", "23", "Numeric, ordinal, nominal, and derived fields"),
    ("Regression target", "burnout_score", "Continuous; observed range 0.000 to 8.784"),
    ("Classification target", "risk_level", "Low, Medium, or High; derived from burnout_score"),
    ("Missing values", "0", "No imputation required"),
    ("Duplicate rows", "0", "No duplicate removal required"),
    ("Selected direct predictors", "15", "Used for both tasks after leakage review"),
]
add_table(doc, "Table 3.1  Dataset profile", ["Property", "Value", "Interpretation"], dataset_rows, [1.65, 1.45, 3.1], 9.2)
add_heading(doc, "3.2 Predictor groups", 2)
predictor_groups = [
    ("Demographic", "age, gender, academic_year", "Basic context; not sufficient for inference on its own"),
    ("Academic", "study_hours_per_day, exam_pressure, academic_performance", "Workload, pressure, and performance"),
    ("Emotional", "stress_level, anxiety_score, depression_score", "Sensitive self-reported indicators"),
    ("Lifestyle", "sleep_hours, physical_activity, screen_time", "Daily behaviour and routine"),
    ("Social and financial", "social_support, financial_stress, family_expectation", "Support and external pressure"),
]
add_table(doc, "Table 3.2  Predictor groups and examples", ["Group", "Selected variables", "Interpretive role"], predictor_groups, [1.35, 2.8, 2.05], 8.8)
add_heading(doc, "3.3 Target distribution", 2)
add_body(doc, "The continuous burnout score had a mean of 1.778. The risk label was highly imbalanced: 1,529 Low-risk observations represented 76.45%, 447 Medium-risk observations represented 22.35%, and only 24 High-risk observations represented 1.20%. Stratification retained the rare class in both partitions, producing 19 High-risk training cases and five High-risk test cases.")
add_figure(doc, EDA / "stage1_target_distribution.png", 4.8, "Figure 3.1  Risk-level distribution in the assigned dataset")
add_heading(doc, "3.4 Derived variables and leakage risk", 2)
add_body(doc, "risk_level was confirmed to be exactly derived from burnout_score. Including burnout_score in classification would allow the model to reproduce the label rule rather than learn from student indicators. Similarly, including risk_level in regression would expose a discretised form of the regression target. Both directions were prohibited. mental_health_index, dropout_risk, grouped fields, and repeated concepts were also excluded because they acted as constructed proxies or added avoidable duplication.")
add_figure(doc, EDA / "stage3_feature_correlation_heatmap.png", 6.0, "Figure 3.2  Correlation structure used during leakage review")
add_heading(doc, "3.5 Suitability and limitations", 2)
add_body(doc, "The dataset is suitable for demonstrating end-to-end supervised learning because it contains labelled outcomes, mixed feature types, interpretable predictors, enough rows for repeated validation, and a clear imbalance problem. Its limitations are substantial. The provenance does not establish that the sample represents a defined student population, the High-risk class is extremely small, several fields appear constructed, and the target is not documented as a validated clinical instrument. The thesis therefore interprets results within the supplied dataset only.")

# Chapter 4.
add_chapter(doc, 4, "Preprocessing and Exploratory Data Analysis")
add_heading(doc, "4.1 Research workflow", 2)
add_body(doc, "The six preprocessing contributions were rebuilt as a supervised sequence: data audit, outlier review, feature selection, encoding and precision, shared splitting and scaling, class balancing, and integrated validation. Each stage produced saved outputs and decision logs before the next stage began. This order prevented later model results from determining earlier data decisions.")
decision_rows = [
    ("Data audit", "Types, ranges, missingness, duplicates", "No rows removed or imputed"),
    ("Outlier review", "IQR flags, histograms, boxplots, domain checks", "Plausible extremes retained"),
    ("Feature selection", "Targets, proxies, duplicates, correlation", "15 direct predictors"),
    ("Encoding", "One-hot encoding for nominal variables", "Fitted inside each CV fold"),
    ("Realistic precision", "Variable-specific rounding", "Predictors only; targets unchanged"),
    ("Scaling", "Standardisation where required", "Fitted inside each CV fold"),
    ("Balancing", "No-SMOTE versus SMOTE", "Training folds only"),
]
add_table(doc, "Table 4.1  Preprocessing decisions", ["Stage", "Evidence or method", "Final decision"], decision_rows, [1.25, 3.0, 1.95], 8.7)
add_heading(doc, "4.2 Data quality audit", 2)
add_body(doc, "The audit verified column names, data types, unique values, missingness, duplicate rows, and valid-domain constraints. No missing values or exact duplicate rows were found. All values were retained because none could be justified as a data-entry error from the supplied evidence. This avoided unnecessary imputation and preserved the original 2,000 observations.")
add_heading(doc, "4.3 Outlier analysis", 2)
add_body(doc, "Interquartile-range rules flagged some observations in survey and behavioural variables. A statistical flag was not treated as proof of invalidity. Boxplots and histograms were compared with the documented scales, and unusual values were retained when they remained possible within the variable domain. Removing rare High-risk-related patterns solely because they were unusual could have further weakened the already small minority class.")
add_figure(doc, EDA / "stage2_outlier_boxplots.png", 6.05, "Figure 4.1  Distribution and domain review for possible outliers")
add_heading(doc, "4.4 Feature selection", 2)
add_body(doc, "Feature selection was conservative. The purpose was to remove leakage and repeated constructed information, not to search repeatedly for a subset that maximised test performance. Fifteen direct predictors were retained for both tasks. Using the same direct set improved comparability while the two targets remained strictly excluded from one another.")
add_heading(doc, "4.5 Encoding and realistic precision", 2)
precision_rows = [
    ("age and academic_year", "Whole number", "Already discrete"),
    ("study, sleep, activity, screen hours", "Nearest 0.5 hour", "Matches plausible self-entry"),
    ("0-10 ratings", "Whole number", "Matches integer slider or survey response"),
    ("academic_performance", "Nearest 0.1", "Preserves useful performance detail"),
    ("gender and one-hot indicators", "No numeric rounding", "Categorical representation"),
    ("burnout_score and risk_level", "No rounding", "Targets are outputs, not user-entered predictors"),
]
add_table(doc, "Table 4.2  Realistic precision rules", ["Variable type", "Resolution", "Reason"], precision_rows, [2.2, 1.35, 2.65], 8.8)
add_body(doc, "Nominal variables were one-hot encoded. The encoder was fitted within the model pipeline to prevent validation categories from influencing training. Realistic rounding was applied consistently to training, validation, test, and future-input representations. It was fixed before final test comparison and never applied to the target variables.")
add_figure(doc, EDA / "stage4_precision_comparison.png", 6.0, "Figure 4.2  Full-precision and realistic-input comparison")
add_heading(doc, "4.6 Shared split and scaling", 2)
add_body(doc, "A single stratified 80:20 split with random_state 42 produced 1,600 training observations and 400 final-test observations. The same row identifiers were reused for every model and every precision condition. Standardisation was included for KNN, SVM, and SVR and was fitted within each cross-validation training fold. Tree-based models did not require scaling for their split logic, but shared metadata preserved consistent feature order.")
add_figure(doc, EDA / "stage5_scaling_before_after.png", 6.0, "Figure 4.3  Scaling effect on continuous predictors")
add_heading(doc, "4.7 Class balancing", 2)
add_body(doc, "The training partition contained only 19 genuine High-risk examples. A demonstration of full SMOTE showed how interpolation could balance class counts, but full precomputed balancing was not passed into cross-validation. Instead, each classifier compared no balancing with SMOTE placed inside the pipeline. This meant synthetic examples were created from the training portion of each fold only.")
add_figure(doc, EDA / "stage6_smote_class_distribution.png", 5.4, "Figure 4.4  Class distribution before and after SMOTE demonstration")
add_heading(doc, "4.8 Integrated pipeline", 2)
add_body(doc, "The final pipeline loaded the approved feature list, applied the chosen precision representation, created the shared split, encoded categories, scaled features where required, optionally balanced classification training folds, and supplied transformed data to the estimator. Assertions checked row counts, target exclusion, feature order, and alignment across precision conditions.")
add_figure(doc, EDA / "stage7_integrated_pipeline.png", 6.0, "Figure 4.5  Integrated leakage-safe preprocessing workflow")

# Chapter 5.
add_chapter(doc, 5, "Model Design and Implementation")
add_heading(doc, "5.1 Experimental design", 2)
add_body(doc, "Each member implemented one classifier and one regressor from the agreed model set. A simple baseline or default configuration was compared with a small number of understandable variants. GridSearchCV used five folds on the training partition, and model selection used the predefined primary metric. The final test set was evaluated only after the configuration was selected.")
model_rows = [
    ("IT25100604", "XGBoost classifier", "Random Forest regressor", "Depth, trees, learning rate, sampling, and leaf controls"),
    ("IT25100689", "KNN classifier", "SVR regressor", "Neighbours, weighting, distance, C, gamma, and epsilon"),
    ("IT25100885", "LightGBM classifier", "Extra Trees regressor", "Leaves, depth, trees, learning rate, and feature sampling"),
    ("IT25101235", "Random Forest classifier", "Gradient Boosting regressor", "Depth, leaf size, features, estimators, and learning rate"),
    ("IT25101414", "SVM classifier", "XGBoost regressor", "Kernel, C, gamma, depth, trees, and learning rate"),
    ("IT25101463", "Extra Trees classifier", "LightGBM regressor", "Depth, leaf size, features, leaves, trees, and learning rate"),
]
add_table(doc, "Table 5.1  Model ownership and parameter focus", ["Member", "Classifier", "Regressor", "Parameter focus"], model_rows, [1.15, 1.4, 1.55, 2.1], 8.1)
add_heading(doc, "5.2 Precision experiments", 2)
experiment_rows = [
    ("A Full to full", "Full precision", "Full precision", "Academic reference under file precision"),
    ("B Realistic to realistic", "Realistically rounded", "Realistically rounded", "Primary deployment candidate"),
    ("C Full to realistic", "Full precision", "Realistically rounded", "Robustness to input mismatch"),
]
add_table(doc, "Table 5.2  Experiment conditions", ["Condition", "Training predictors", "Test predictors", "Purpose"], experiment_rows, [1.45, 1.65, 1.65, 1.45], 8.6)
add_body(doc, "The full-precision reference showed what the algorithms could achieve when train and test values followed the exact numeric representation in the file. The realistic-to-realistic condition represented the intended input workflow. The mismatch condition tested whether a full-precision model remained stable when future users supplied rounded values. The reverse mismatch was not treated as a main condition because it did not represent the intended use case.")
add_heading(doc, "5.3 Evaluation metrics", 2)
metric_rows = [
    ("Classification", "Macro F1", "Equal average of class F1 scores", "Primary selection metric under imbalance"),
    ("Classification", "Balanced accuracy", "Mean recall across classes", "Shows minority sensitivity"),
    ("Classification", "Per-class precision and recall", "False-alarm and missed-case behaviour", "Essential for High-risk interpretation"),
    ("Regression", "RMSE", "Square-root of mean squared error", "Primary; penalises larger errors"),
    ("Regression", "MAE", "Mean absolute prediction error", "Interpretable average magnitude"),
    ("Regression", "R-squared", "Variance explained relative to mean baseline", "Complementary fit measure"),
    ("Both", "Training-CV gap", "Difference between training and validation", "Operational overfitting indicator"),
]
add_table(doc, "Table 5.3  Evaluation metrics", ["Task", "Metric", "Meaning", "Role"], metric_rows, [1.0, 1.45, 2.25, 1.5], 8.3)
add_heading(doc, "5.4 Baselines", 2)
add_body(doc, "A majority-class DummyClassifier and mean-prediction DummyRegressor established minimum reference performance. The classifier baseline could achieve high accuracy by predicting Low for nearly every record, so its macro F1 exposed its weakness. The regression baseline tested whether the learned models improved meaningfully on simply predicting the training mean.")
add_heading(doc, "5.5 Selected configurations", 2)
add_body(doc, "The recommended realistic-input Extra Trees classifier used 150 trees, maximum depth 5, square-root feature sampling, minimum leaf size 2, and SMOTE inside each cross-validation training fold. The recommended Gradient Boosting regressor used 140 estimators and a learning rate of 0.07. These settings were selected from small predefined searches and were easier to justify than unrestricted deep ensembles.")
add_heading(doc, "5.6 Reproducibility", 2)
add_body(doc, "Every preprocessing and model notebook was restarted and executed from top to bottom. Outputs included tuning summaries, cross-validation results, final predictions, class reports, feature importance where applicable, and group comparison files. Random states, row identifiers, input schemas, and precision conditions were recorded. The final comparison read saved results instead of rerunning or retuning models against the test set.")

# Chapter 6.
add_chapter(doc, 6, "Evaluation and Comparison")
add_heading(doc, "6.1 Baseline results", 2)
add_body(doc, "The majority-class baseline achieved realistic test accuracy of 0.765 but macro F1 of only 0.289. This confirmed that accuracy could conceal complete failure on Medium and High risk. The mean-prediction regression baseline produced test RMSE of 1.619 and R-squared approximately 0.000. All trained regressors improved substantially on this baseline.")

cdf = pd.read_csv(RESULTS / "stage9_classification_group_comparison.csv")
crows = []
for _, row in cdf.iterrows():
    crows.append((row["model"], f"{row['cv_macro_f1_realistic']:.3f}", f"{row['test_macro_f1_realistic']:.3f}", f"{row['train_cv_gap_realistic']:.3f}", f"{row['high_precision_realistic']:.2f}", f"{row['high_recall_realistic']:.2f}"))
crows.append(("Dummy majority", "0.289", "0.289", "0.000", "0.00", "0.00"))
add_heading(doc, "6.2 Classification results", 2)
add_table(doc, "Table 6.1  Classification comparison under realistic inputs", ["Model", "CV macro F1", "Test macro F1", "Train-CV gap", "High precision", "High recall"], crows, [1.3, 1.05, 1.05, 1.0, 0.9, 0.9], 7.9)
add_figure(doc, MODEL_PLOTS / "stage9_classification_comparison.png", 6.05, "Figure 6.1  Classification performance and overfitting comparison")
add_body(doc, "Extra Trees provided the most defensible overall classification result. Its realistic CV macro F1 of 0.631 was only about 0.004 below XGBoost, while its realistic test macro F1 of 0.623 was the highest and its training-CV gap of 0.107 was comparatively small. It identified three of the five High-risk test cases, giving recall 0.60, but only one quarter of its High-risk predictions were correct. This trade-off may be acceptable for a low-stakes invitation to human review, but not for automated labelling.")
add_body(doc, "XGBoost ranked first by realistic CV macro F1 at 0.635 but its realistic test macro F1 was 0.549 and its gap was 0.176. SVM achieved test macro F1 of 0.603 but High-risk recall of 0.20. Random Forest missed all five High-risk test observations. KNN showed the clearest overfitting warning: training macro F1 of 1.000 and CV macro F1 of 0.574, a gap of 0.426.")

rdf = pd.read_csv(RESULTS / "stage9_regression_group_comparison.csv")
rrows = []
for _, row in rdf.iterrows():
    rrows.append((row["model"], f"{row['cv_rmse_realistic']:.3f}", f"{row['test_rmse_realistic']:.3f}", f"{row['test_mae_realistic']:.3f}", f"{row['test_r2_realistic']:.3f}", f"{row['rmse_gap_realistic']:.3f}"))
rrows.append(("Dummy mean", "1.654", "1.619", "1.267", "0.000", "0.000"))
doc.add_page_break()
add_heading(doc, "6.3 Regression results", 2)
add_table(doc, "Table 6.2  Regression comparison under realistic inputs", ["Model", "CV RMSE", "Test RMSE", "Test MAE", "Test R2", "RMSE gap"], rrows, [1.4, 0.95, 0.95, 0.9, 0.9, 0.9], 8.1)
add_figure(doc, MODEL_PLOTS / "stage9_regression_comparison.png", 6.05, "Figure 6.2  Regression performance and overfitting comparison")
add_body(doc, "Gradient Boosting was selected for regression. Its realistic CV RMSE of 0.915 was only 0.001 higher than XGBoost, an immaterial difference at the reported precision. Gradient Boosting achieved the lowest realistic test RMSE at 0.934, test MAE of 0.712, R-squared of 0.667, and a small training-CV RMSE gap of 0.085. These results gave it a stronger balance of accuracy, stability, and explanation.")
add_body(doc, "LightGBM and XGBoost produced very similar test errors, confirming that several boosting approaches captured comparable structure. Random Forest showed the largest regression gap at 0.370, while Extra Trees also showed a sizeable gap. SVR had a moderate gap but higher realistic test RMSE than the selected boosting models.")
add_heading(doc, "6.4 Effect of realistic input precision", 2)
add_body(doc, "Realistic rounding produced small regression losses and mixed classification changes. For Gradient Boosting, test RMSE increased from 0.919 under full precision to 0.934 under realistic precision. The change of approximately 0.016 was accepted because the realistic condition matched the proposed user-input process. For Extra Trees classification, realistic test macro F1 was higher than its full-precision result, although this difference should not be treated as a general advantage from rounding.")
add_body(doc, "The mismatch condition provided a robustness check. A model trained only on full precision did not always preserve performance when tested on rounded values. This supported the decision to align model training with the input resolution expected at use time rather than relying on a precision level users cannot reproduce.")
add_heading(doc, "6.5 Answers to the research questions", 2)
add_body(doc, "RQ1. Extra Trees was the preferred classifier because it combined near-best cross-validation macro F1, the strongest realistic test macro F1, the best High-risk recall among the leading models, and a smaller overfitting gap than XGBoost. The five-case High-risk test sample prevents a reliable deployment claim.", bold_lead="RQ1.")
add_body(doc, "RQ2. Gradient Boosting was the preferred regressor because its validation error was effectively tied with the best result, its realistic test RMSE was lowest, and its training-validation gap was small.", bold_lead="RQ2.")
add_body(doc, "RQ3. Realistic input precision caused a modest cost for regression and model-dependent changes for classification. The realistic-to-realistic condition remained preferable because it represented the intended data-entry process and avoided an unsupported precision assumption.", bold_lead="RQ3.")
add_body(doc, "RQ4. The strongest limits were rare High-risk data, uncertain dataset provenance, derived targets, possible subgroup imbalance, and the different consequences of false reassurance and false alarms. The models are suitable for academic demonstration only.", bold_lead="RQ4.")
add_heading(doc, "6.6 Discussion of overfitting controls", 2)
add_body(doc, "The final evidence supports simple controls rather than unlimited tuning. Depth limits, minimum leaf sizes, moderate SVM parameters, larger neighbour counts, shallow boosting, fold-safe transformations, and small search spaces reduced the chance of memorisation. Reporting the training-CV gap made remaining overfitting visible. The project did not use the final test set to choose among parameter combinations.")

# Chapter 7.
add_chapter(doc, 7, "Ethical Considerations Bias Mitigation and AI Transparency")
add_heading(doc, "7.1 Sensitive context and intended use", 2)
add_body(doc, "Burnout-related information is sensitive because it combines academic, behavioural, emotional, social, and financial attributes. Predictions could affect how students are perceived and may cause harm if treated as facts. The intended use is a low-stakes academic demonstration of screening logic. A real system would need to support voluntary help-seeking and professional review, not ranking, discipline, exclusion, or automatic intervention.")
ethics_rows = [
    ("Minority representation", "Only 24 High-risk records", "Collect more genuine cases and report uncertainty"),
    ("False reassurance", "High-risk student predicted Low or Medium", "Human review and direct support routes"),
    ("False alarm", "Low-risk student predicted High", "Use as invitation to support, never punishment"),
    ("Privacy", "Sensitive mental-health and behaviour fields", "Consent, access controls, minimisation, retention limits"),
    ("Subgroup bias", "Unknown representation across groups", "Audit errors by gender, academic year, and relevant groups"),
    ("Model drift", "Student conditions and survey behaviour change", "Monitor inputs, calibration, and outcomes"),
    ("Misuse", "Prediction used for ranking or exclusion", "Policy prohibition and human appeal process"),
]
add_table(doc, "Table 7.1  Ethical risks and safeguards", ["Issue", "Project risk", "Required safeguard"], ethics_rows, [1.35, 2.25, 2.6], 8.5)
add_heading(doc, "7.2 Bias and class imbalance", 2)
add_body(doc, "SMOTE does not remove representation bias. It interpolates the 19 genuine High-risk training cases and therefore reflects their limited diversity. High-risk precision of 0.25 means that most Extra Trees High-risk predictions were false alarms in the final test set. Conversely, recall of 0.60 means two of five High-risk cases were missed. A responsible design must show both consequences and avoid presenting one metric as a complete measure of safety.")
add_heading(doc, "7.3 Privacy and governance", 2)
add_body(doc, "Any practical deployment would require a lawful purpose, informed communication, minimal data collection, role-based access, encryption, limited retention, and a clear process for correction or deletion. Students should understand what is collected, how predictions are generated, who can see them, and how to challenge an error. Raw emotional and financial indicators should not be reused for unrelated academic decisions.")
add_heading(doc, "7.4 Human oversight", 2)
add_body(doc, "A prediction should initiate a careful conversation, not a verdict. Human reviewers need guidance on uncertainty, class imbalance, and the absence of clinical validation. Support pathways should remain available regardless of model output, since a false Low or Medium prediction must not block a student from asking for help.")
add_heading(doc, "7.5 AI tool usage declaration", 2)
ai_rows = [
    ("OpenAI Codex", "Extensive", "Notebook rebuilding, debugging, validation checks, result consistency, thesis drafting and formatting", "All notebooks executed; saved metrics and figures checked; simple methods retained; claims reviewed against project evidence"),
]
add_table(doc, "Table 7.2  AI tool usage declaration", ["Tool", "Extent", "Supported work", "Verification and ownership"], ai_rows, [1.05, 0.8, 2.15, 2.2], 8.4)
add_body(doc, "AI output was treated as assistance rather than evidence. The group rejected or corrected suggestions that could cause leakage, pre-validation SMOTE, rounded targets, hidden failures, or unsupported deployment claims. Members retain responsibility for explaining their code, parameters, evaluation results, and written conclusions.")

# Chapter 8.
add_chapter(doc, 8, "Reflections Conclusions and Future Work")
add_heading(doc, "8.1 Key lessons", 2)
add_body(doc, "The strongest lesson was that trustworthy evaluation depends on process. A nearly perfect training result was often evidence of memorisation rather than success. Placing preprocessing and SMOTE inside cross-validation reduced optimistic estimates, while comparing training and validation performance showed which algorithms remained unstable.")
add_body(doc, "The realistic-input experiment also changed how performance was interpreted. A model evaluated only with six-decimal values might be internally consistent but poorly aligned with a real form or survey. The modest regression cost from rounding was accepted because consistency with the expected input process was more defensible than an artificial numerical advantage.")
add_heading(doc, "8.2 Member contributions", 2)
contrib_rows = [
    ("IT25100604", "Data cleaning", "XGBoost classifier and Random Forest regressor"),
    ("IT25100689", "Class balancing", "KNN classifier and SVR regressor"),
    ("IT25100885", "Outlier analysis", "LightGBM classifier and Extra Trees regressor"),
    ("IT25101235", "Feature selection", "Random Forest classifier and Gradient Boosting regressor"),
    ("IT25101414", "Scaling", "SVM classifier and XGBoost regressor"),
    ("IT25101463", "Encoding and precision", "Extra Trees classifier and LightGBM regressor"),
]
add_table(doc, "Table 8.1  Member contributions", ["Member", "Preprocessing contribution", "Model contribution"], contrib_rows, [1.3, 2.15, 2.75], 8.8)
add_heading(doc, "8.3 Conclusions", 2)
add_body(doc, "The project achieved its academic aim by producing a reproducible dual-task workflow and comparing twelve models on common evidence. Extra Trees was selected for classification, with realistic CV macro F1 of 0.631 and test macro F1 of 0.623. Gradient Boosting was selected for regression, with realistic CV RMSE of 0.915 and test RMSE of 0.934. Both recommendations were based on validation, test confirmation, overfitting gaps, and interpretability rather than on one isolated score.")
add_body(doc, "The realistic-to-realistic condition is the recommended input setup. It better represents how students would enter hours, ratings, and performance values. The models should not be used as diagnostic or high-stakes systems. The High-risk evidence is too limited, and the dataset does not establish external or clinical validity.")
add_heading(doc, "8.4 Limitations", 2)
add_bullets(doc, [
    "Only 24 High-risk records were available, with 19 in training and five in testing.",
    "The dataset appears educational or constructed and has no demonstrated external population validity.",
    "The categorical target is derived from the continuous score and is not an independent clinical label.",
    "The study used one final split; five-fold validation reduced but did not eliminate sampling uncertainty.",
    "Subgroup fairness, calibration, temporal drift, and intervention outcomes were not evaluated.",
    "The project compared a focused set of classical algorithms and small parameter grids rather than exhaustive optimisation.",
])
add_heading(doc, "8.5 Recommendations for future work", 2)
add_numbered(doc, [
    "Collect a larger, independently sampled dataset with substantially more genuine High-risk observations.",
    "Document the target instrument, label thresholds, population, consent process, and data provenance.",
    "Evaluate subgroup error rates and uncertainty across gender, academic year, and other justified groups.",
    "Add probability calibration and decision-threshold analysis based on the real cost of false reassurance and false alarms.",
    "Use nested cross-validation or a separate validation cohort when the dataset becomes large enough.",
    "Test the pipeline prospectively and monitor drift before considering any institutional use.",
    "Co-design the interface and support pathway with students, counsellors, educators, and privacy specialists.",
])
add_heading(doc, "8.6 Final statement", 2)
add_body(doc, "The project demonstrates that careful preprocessing, fold-safe validation, explicit overfitting analysis, and realistic input design can produce a more trustworthy academic result than selecting the highest score. Its most important conclusion is not that burnout can be diagnosed from a small table, but that predictive evidence must be interpreted with limits, human context, and responsibility.")

# Chapter 9.
add_chapter(doc, 9, "References")
references = [
    "Breiman, L. (2001). Random Forests. Machine Learning, 45, 5-32. https://doi.org/10.1023/A:1010933404324",
    "Chen, T., and Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 785-794. https://doi.org/10.1145/2939672.2939785",
    "Chawla, N. V., Bowyer, K. W., Hall, L. O., and Kegelmeyer, W. P. (2002). SMOTE: Synthetic Minority Over-sampling Technique. Journal of Artificial Intelligence Research, 16, 321-357. https://doi.org/10.1613/jair.953",
    "Cortes, C., and Vapnik, V. (1995). Support-vector networks. Machine Learning, 20, 273-297. https://doi.org/10.1007/BF00994018",
    "Cover, T. M., and Hart, P. E. (1967). Nearest neighbor pattern classification. IEEE Transactions on Information Theory, 13(1), 21-27. https://doi.org/10.1109/TIT.1967.1053964",
    "Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. The Annals of Statistics, 29(5), 1189-1232. https://doi.org/10.1214/aos/1013203451",
    "Geurts, P., Ernst, D., and Wehenkel, L. (2006). Extremely randomized trees. Machine Learning, 63, 3-42. https://doi.org/10.1007/s10994-006-6226-1",
    "Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., and Liu, T. Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. Advances in Neural Information Processing Systems, 30.",
    "Maslach, C., and Jackson, S. E. (1981). The measurement of experienced burnout. Journal of Organizational Behavior, 2(2), 99-113. https://doi.org/10.1002/job.4030020205",
    "Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825-2830.",
    "Saito, T., and Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. PLOS ONE, 10(3), e0118432. https://doi.org/10.1371/journal.pone.0118432",
    "Salmela-Aro, K., Kiuru, N., Leskinen, E., and Nurmi, J. E. (2009). School Burnout Inventory: Reliability and validity. European Journal of Psychological Assessment, 25(1), 48-57. https://doi.org/10.1027/1015-5759.25.1.48",
    "Schaufeli, W. B., Martinez, I. M., Pinto, A. M., Salanova, M., and Bakker, A. B. (2002). Burnout and engagement in university students: A cross-national study. Journal of Cross-Cultural Psychology, 33(5), 464-481. https://doi.org/10.1177/0022022102033005003",
    "Sri Lanka Institute of Information Technology. (2026). IT2011 Artificial Intelligence and Machine Learning Group Assignment Specification.",
    "Sri Lanka Institute of Information Technology. (2026). IT2011 Final Evaluation Documentation and Implementation Guidelines.",
    "The imbalanced-learn developers. (2026). SMOTE documentation. https://imbalanced-learn.org/stable/references/generated/imblearn.over_sampling.SMOTE.html",
    "The scikit-learn developers. (2026). Cross-validation and model evaluation user guide. https://scikit-learn.org/stable/modules/cross_validation.html",
    "Varma, S., and Simon, R. (2006). Bias in error estimation when using cross-validation for model selection. BMC Bioinformatics, 7, 91. https://doi.org/10.1186/1471-2105-7-91",
]
for i, ref in enumerate(references, start=1):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.first_line_indent = Inches(-0.3)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(f"{i}. {ref}")
    set_run_font(r, 10.5)

# Appendices.
appendix = doc.add_section(WD_SECTION.NEW_PAGE)
configure_section(appendix, "Appendix A  Data Dictionary Summary", start=None)
add_heading(doc, "Appendix A  Data Dictionary Summary", 1)
if DATA_DICT.exists():
    ddf = pd.read_csv(DATA_DICT)
    selected_cols = ["column", "description", "role", "proposed_real_world_precision"]
    if all(c in ddf.columns for c in selected_cols):
        rows = [tuple(str(row[c]) for c in selected_cols) for _, row in ddf.iterrows()]
        data_table = add_table(
            doc,
            "Table A1  Project data dictionary",
            ["Variable", "Description", "Role", "Input precision"],
            rows,
            [1.45, 2.8, 1.15, 0.8],
            7.6,
        )
        for row in data_table.rows[1:]:
            row.cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
    else:
        add_body(doc, "The machine-readable data dictionary is stored in New_Work/results/outputs/data_dictionary.csv and accompanies the preprocessing outputs.")
else:
    add_body(doc, "The machine-readable data dictionary accompanies the preprocessing outputs in the project workspace.")

appendix_b = doc.add_section(WD_SECTION.NEW_PAGE)
configure_section(appendix_b, "Appendix B  Experiment and Reproducibility Record", start=None)
add_heading(doc, "Appendix B  Experiment and Reproducibility Record", 1)
add_heading(doc, "B.1 Shared controls", 2)
add_bullets(doc, [
    "Raw source file preserved separately from processed outputs.",
    "One shared 80:20 split with random_state 42 and classification stratification.",
    "Identical row identifiers reused across models and precision conditions.",
    "Encoding, scaling, and SMOTE fitted inside cross-validation pipelines.",
    "Five-fold cross-validation performed on training rows only.",
    "Primary metrics fixed before final-test evaluation.",
    "Final test set evaluated after model and parameter selection.",
    "Training and validation metrics saved together to expose overfitting.",
    "Full/full, realistic/realistic, and full/realistic conditions retained.",
])
add_heading(doc, "B.2 Notebook sequence", 2)
notebook_rows = [
    ("1", "IT25100604_Data_Cleaning.ipynb", "Data audit and dictionary"),
    ("2", "IT25100885_Outlier_Removal.ipynb", "Outlier and domain review"),
    ("3", "IT25101235_Feature_Engineering.ipynb", "Leakage review and feature selection"),
    ("4", "IT25101463_Encoding.ipynb", "Encoding and realistic precision"),
    ("5", "IT25101414_Scaling.ipynb", "Shared split and scaling"),
    ("6", "IT25100689_Class_Balancing.ipynb", "SMOTE demonstration and policy"),
    ("7", "group_pipeline.ipynb", "Integrated preprocessing"),
    ("8", "Twelve member model notebooks", "Classification and regression experiments"),
    ("9", "Stage9_Group_Model_Comparison.ipynb", "Locked group comparison"),
]
add_table(doc, "Table B1  Reproducible notebook sequence", ["Stage", "Notebook", "Purpose"], notebook_rows, [0.7, 3.1, 2.4], 8.8)

appendix_c = doc.add_section(WD_SECTION.NEW_PAGE)
configure_section(appendix_c, "Appendix C  Complete Model Comparisons", start=None)
add_heading(doc, "Appendix C  Complete Model Comparisons", 1)
add_heading(doc, "C.1 Classification", 2)
c_full = []
for _, row in cdf.iterrows():
    c_full.append((row["member"], row["model"], f"{row['cv_macro_f1_full']:.3f}", f"{row['cv_macro_f1_realistic']:.3f}", f"{row['test_macro_f1_full']:.3f}", f"{row['test_macro_f1_realistic']:.3f}", f"{row['test_macro_f1_mismatch']:.3f}"))
add_table(doc, "Table C1  Classification results across precision conditions", ["Member", "Model", "CV full", "CV realistic", "Test full", "Test realistic", "Test mismatch"], c_full, [1.05, 1.15, 0.8, 0.9, 0.8, 0.9, 0.9], 7.7)
add_heading(doc, "C.2 Regression", 2)
r_full = []
for _, row in rdf.iterrows():
    r_full.append((row["member"], row["model"], f"{row['cv_rmse_full']:.3f}", f"{row['cv_rmse_realistic']:.3f}", f"{row['test_rmse_full']:.3f}", f"{row['test_rmse_realistic']:.3f}", f"{row['test_rmse_mismatch']:.3f}"))
add_table(doc, "Table C2  Regression RMSE across precision conditions", ["Member", "Model", "CV full", "CV realistic", "Test full", "Test realistic", "Test mismatch"], r_full, [1.05, 1.15, 0.8, 0.9, 0.8, 0.9, 0.9], 7.7)

# Ask Word to refresh field displays on open.
settings = doc.settings._element
update = settings.find(qn("w:updateFields"))
if update is None:
    update = OxmlElement("w:updateFields")
    settings.append(update)
update.set(qn("w:val"), "true")

doc.core_properties.title = "Student Burnout Analysis Thesis"
doc.core_properties.subject = "Machine learning classification and regression with realistic input precision"
doc.core_properties.author = f"Group {GROUP_ID}"
doc.core_properties.keywords = "student burnout, classification, regression, cross-validation, class imbalance, realistic input precision"
doc.core_properties.comments = "Created from the supplied SLIIT document format and verified project results."
doc.save(OUTPUT)

if sha256(REFERENCE) != REFERENCE_SHA256:
    raise RuntimeError("Reference template changed during authoring")

print(OUTPUT)
