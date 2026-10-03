from pathlib import Path
import shutil

import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = Path(r"D:\SLIIT\Year 02\Semester 01\SE\Project\Lab submission 1\2026-Y2-S1-MTR-02.docx")
QA = ROOT / "report" / "_stage10_template_qa"
OUTPUT = ROOT / "report" / "2026-Y2-S1-MTR-02.docx"
LOGO = QA / "sliit_logo.png"
RESULTS = ROOT / "results" / "model_results"
EDA = ROOT / "results" / "eda_visualizations"
MODEL_PLOTS = ROOT / "results" / "model_visualizations" / "group_comparison"


def set_run_font(run, size=None, bold=None, italic=None, color="000000"):
    run.font.name = "Times New Roman"
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Times New Roman")
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=70, start=90, bottom=70, end=90):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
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


def remove_table_borders(table):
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
        tag.set(qn("w:val"), "nil")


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


def configure_section(section, header_text=None, restart_numbering=False):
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
        set_run_font(left, 10.5)
        hp.add_run("\t")
        right = hp.add_run("Group 2026-Y2-S1-MTR-02")
        set_run_font(right, 10.5)

        fp = section.footer.paragraphs[0]
        fp.paragraph_format.tab_stops.add_tab_stop(Inches(3.12), WD_TAB_ALIGNMENT.CENTER)
        title = fp.add_run("Student Burnout Analysis")
        set_run_font(title, 10.5, italic=True)
        fp.add_run("\t")
        add_page_number(fp)

    if restart_numbering:
        pg_num = section._sectPr.find(qn("w:pgNumType"))
        if pg_num is None:
            pg_num = OxmlElement("w:pgNumType")
            section._sectPr.append(pg_num)
        pg_num.set(qn("w:start"), "1")
    else:
        # add_section() copies the previous section properties. Remove an
        # inherited start value so numbering continues across report sections.
        pg_num = section._sectPr.find(qn("w:pgNumType"))
        if pg_num is not None:
            section._sectPr.remove(pg_num)


def add_body_paragraph(doc, text, bold_lead=None, italic=False, keep=False):
    p = doc.add_paragraph()
    p.style = doc.styles["Normal"]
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
        p = doc.add_paragraph()
        p.style = doc.styles["Normal"]
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.15)
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.line_spacing = 1.05
        r = p.add_run(f"•  {item}")
        set_run_font(r, 10.9)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(4 if level == 1 else 6)
    p.paragraph_format.space_after = Pt(5 if level == 1 else 3)
    r = p.add_run(text)
    set_run_font(r, 16 if level == 1 else 13, bold=True)
    return p


def add_section(doc, title, first=False):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(section, title, restart_numbering=first)
    add_heading(doc, title, 1)
    return section


def add_table(doc, headers, rows, widths, font_size=9.2, header_fill="1F4E78"):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for j, header in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.width = Inches(widths[j])
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_shading(cell, header_fill)
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(str(header))
        set_run_font(r, font_size, bold=True, color="FFFFFF")
    for i, row in enumerate(rows):
        cells = table.add_row().cells
        for j, value in enumerate(row):
            cell = cells[j]
            cell.width = Inches(widths[j])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            if i % 2 == 1:
                set_cell_shading(cell, "EAF2F8")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(str(value))
            set_run_font(r, font_size)
    after = doc.add_paragraph()
    after.paragraph_format.space_after = Pt(1)
    return table


def add_figure(doc, path, width, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Inches(width))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(5)
    r = c.add_run(caption)
    set_run_font(r, 9.5, italic=True)


# Start from a working copy of the reference, then replace the unrelated content.
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(REFERENCE, OUTPUT)
doc = Document(OUTPUT)
body = doc._body._element
sect_pr = body.sectPr
for child in list(body):
    if child is not sect_pr:
        body.remove(child)

# Apply one consistent Times New Roman style system, including inherited styles
# that are retained in the template package but not used in the visible report.
for style in doc.styles:
    if not hasattr(style, "font"):
        continue
    style.font.name = "Times New Roman"
    style._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Times New Roman")
    style._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Times New Roman")
    style._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Times New Roman")
    style._element.get_or_add_rPr().rFonts.set(qn("w:cs"), "Times New Roman")

for style_name, size, bold in [
    ("Normal", 11.2, False), ("Title", 18, True), ("Heading 1", 16, True),
    ("Heading 2", 13, True), ("Heading 3", 11.5, True),
    ("List Bullet", 10.9, False), ("List Number", 10.9, False),
]:
    if style_name in doc.styles:
        style = doc.styles[style_name]
        style.font.name = "Times New Roman"
        style._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Times New Roman")
        style._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Times New Roman")
        style.font.size = Pt(size)
        style.font.bold = bold
        style.font.color.rgb = RGBColor(0, 0, 0)

# Cover page.
cover = doc.sections[0]
configure_section(cover)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(4)
p.add_run().add_picture(str(LOGO), width=Inches(1.08))

for text, size, bold, italic, after in [
    ("Final Group Report for", 14, False, False, 8),
    ("Student Burnout Analysis", 16, False, True, 20),
    ("IT2011 Artificial Intelligence and Machine Learning", 16, True, False, 4),
    ("2026 Year 2 Semester 1", 15, True, False, 10),
    ("Group Assignment Final Report", 16, True, False, 5),
    ("Group ID 2026-Y2-S1-MTR-02", 14, True, False, 14),
]:
    p = doc.add_paragraph()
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
for j, header in enumerate(("Student ID", "Student Name")):
    cell = cover_table.rows[0].cells[j]
    cell.width = Inches(2.8)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_cell_margins(cell, 55, 80, 55, 80)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(header)
    set_run_font(r, 11.5, bold=True)
for sid, name in members:
    cells = cover_table.add_row().cells
    for j, value in enumerate((sid, name)):
        cells[j].width = Inches(2.8)
        cells[j].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cells[j], 42, 70, 42, 70)
        p = cells[j].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(value)
        set_run_font(r, 11.2)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(10)
for text in [
    "Faculty of Computing",
    "BSc Honours in Information Technology",
    "Sri Lanka Institute of Information Technology",
    "02 October 2026",
]:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(1)
    r = p.add_run(text)
    set_run_font(r, 12.5)

# 1. Introduction and Problem Statement.
add_section(doc, "1 Introduction and Problem Statement", first=True)
add_body_paragraph(doc, "Student burnout can affect learning, attendance, motivation, and general well-being. The project addresses an educational analytics problem: estimating a continuous burnout score and screening students into Low, Medium, or High risk groups from routinely collected academic, behavioural, and self-reported indicators. The models are intended as transparent academic demonstrations, not clinical diagnostic tools.")
add_body_paragraph(doc, "The assigned dataset supports two supervised learning tasks. Regression predicts burnout_score as a continuous value. Classification predicts risk_level, which is derived from burnout_score and therefore provides a simpler screening label. The two targets were kept strictly separate: burnout_score was excluded from classification predictors, and risk_level was excluded from regression predictors. This prevents direct target leakage.")
add_body_paragraph(doc, "The main practical question was not only which model scored highest, but whether performance remained defensible when users entered realistic rounded values rather than six-decimal measurements. The project therefore compared full-precision training and testing, realistic-to-realistic deployment, and full-to-realistic input mismatch using the same row split.")
add_body_paragraph(doc, "Final decision. Extra Trees was selected for classification because it combined near-best realistic cross-validation macro F1, the strongest realistic test macro F1, and a relatively small training-validation gap. Gradient Boosting was selected for regression because its realistic CV RMSE was effectively tied with the best result, its realistic test RMSE was lowest, and its overfitting gap was small.", bold_lead="Final decision.")
add_heading(doc, "1.1 Project objectives", 2)
add_bullets(doc, [
    "Build a reproducible preprocessing workflow that retains valid observations and prevents leakage.",
    "Compare six classification and six regression algorithms using five-fold cross-validation.",
    "Explain overfitting and weak minority-class performance instead of hiding them.",
    "Evaluate realistic user-input precision and recommend a practical deployment condition.",
    "Document ethical limitations, AI-assisted work, group ownership, and lessons learned.",
])

# 2. Dataset Description.
add_section(doc, "2 Dataset Description")
add_body_paragraph(doc, "The module coordinators supplied student_burnout_sample_2000.csv as the assigned dataset. It contains 2,000 observations and 23 variables in comma-separated format. The variables cover demographics, academic workload, academic performance, emotional indicators, sleep and activity, social and financial conditions, digital behaviour, a continuous burnout score, and a categorical risk label.")
dataset_rows = [
    ("Observations", "2,000", "One row per student record"),
    ("Raw variables", "23", "Numeric, ordinal and nominal fields"),
    ("Regression target", "burnout_score", "Continuous; observed range 0.000 to 8.784"),
    ("Classification target", "risk_level", "Low, Medium or High; derived from burnout_score"),
    ("Missing values", "0", "No imputation required"),
    ("Duplicate rows", "0", "No duplicate removal required"),
    ("Selected predictors", "15", "Same direct predictors used for both tasks"),
]
add_table(doc, ["Property", "Value", "Interpretation"], dataset_rows, [1.6, 1.55, 3.05], 9.4)
add_heading(doc, "2.1 Target characteristics", 2)
add_body_paragraph(doc, "The continuous burnout score had a mean of 1.778. The categorical target was strongly imbalanced: 1,529 Low-risk records (76.45%), 447 Medium-risk records (22.35%), and only 24 High-risk records (1.20%). Stratification preserved 19 High-risk cases in training and five in testing. Consequently, one High-risk test case changes recall by 0.20, so class-specific claims must remain cautious.")
add_figure(doc, EDA / "stage1_target_distribution.png", 4.6, "Figure 1  Risk-level distribution in the assigned dataset")
add_heading(doc, "2.2 Suitability and limitations", 2)
add_body_paragraph(doc, "The dataset is suitable for teaching end-to-end supervised learning because it contains labelled outcomes, mixed feature types, interpretable predictors, enough rows for repeated validation, and clear class imbalance that requires careful evaluation. Its limitations are equally important: the High-risk class is extremely small, several fields appear constructed or derived, and no evidence establishes clinical validity or representativeness beyond the assigned sample.")

# 3. Preprocessing & EDA.
add_section(doc, "3 Preprocessing & EDA")
add_body_paragraph(doc, "The six member contributions were integrated into one leakage-safe pipeline. All 2,000 rows were retained because missing-value checks, duplicate checks, valid-domain checks, histograms, boxplots, and IQR review found no observation that could be justified as an error. IQR flags were treated as rare but plausible survey responses rather than automatically deleted outliers.")
decision_rows = [
    ("Data cleaning", "Validated types, ranges, missingness and duplicates", "No rows removed"),
    ("Outlier review", "IQR flags plus domain checks", "Valid extremes retained"),
    ("Feature selection", "Removed targets, proxies and repeated concepts", "15 direct predictors"),
    ("Encoding", "One-hot encoding for nominal categories", "Fitted inside each CV fold"),
    ("Realistic precision", "0.5 hour, whole-score and 0.1 performance steps", "Targets unchanged"),
    ("Scaling", "Standardization for distance and margin models", "Fitted inside each CV fold"),
    ("Class balancing", "No-SMOTE versus SMOTE comparison", "SMOTE applied inside training folds only"),
]
add_table(doc, ["Stage", "Method", "Decision"], decision_rows, [1.35, 2.95, 1.9], 8.9)
add_heading(doc, "3.1 Feature selection and leakage control", 2)
add_body_paragraph(doc, "The selected predictors were age, gender, academic_year, study_hours_per_day, exam_pressure, academic_performance, stress_level, anxiety_score, depression_score, sleep_hours, physical_activity, social_support, screen_time, financial_stress, and family_expectation. mental_health_index, dropout_risk, grouped fields, and internet_usage were excluded because they repeated concepts, acted as constructed proxies, or added avoidable correlation. risk_level was confirmed to be exactly derived from burnout_score, so neither target was allowed to predict the other.")
add_heading(doc, "3.2 Realistic input precision", 2)
add_body_paragraph(doc, "Users are unlikely to enter values such as sleep hours or stress ratings with six decimal places. Study, sleep, physical-activity and screen-time values were rounded to the nearest 0.5 hour; survey ratings were rounded to whole scores; academic performance used 0.1 precision. Age, gender and academic year already matched realistic entry formats. The targets were never rounded because they are outputs, not user-entered predictors.")
add_figure(doc, EDA / "stage7_integrated_pipeline.png", 6.0, "Figure 2  Integrated preprocessing workflow")
add_heading(doc, "3.3 Shared split and validation", 2)
add_body_paragraph(doc, "A single stratified 80:20 split with random_state 42 produced 1,600 training rows and 400 final-test rows. Every model used the same row identifiers under all precision conditions. Encoding, scaling and optional SMOTE were placed inside the pipeline passed to five-fold cross-validation, ensuring each validation fold remained unseen by preprocessing.")

# 4. Model Design and Implementation.
add_section(doc, "4 Model Design and Implementation")
add_body_paragraph(doc, "Each member implemented one classifier and one regressor selected from the original group plan. The models deliberately used small, understandable parameter grids rather than advanced automated optimization. Four configurations per algorithm were compared using GridSearchCV. Classifiers additionally compared no balancing with fold-safe SMOTE.")
class_design = [
    ("IT25100604", "XGBoost", "Depth, trees, learning rate and sampling"),
    ("IT25100689", "KNN", "Neighbour count, weighting and distance"),
    ("IT25100885", "LightGBM", "Leaves, depth, trees and learning rate"),
    ("IT25101235", "Random Forest", "Depth, trees, features and leaf size"),
    ("IT25101414", "SVM", "Kernel, C and gamma"),
    ("IT25101463", "Extra Trees", "Depth, trees, features and leaf size"),
]
reg_design = [
    ("IT25100604", "Random Forest", "Depth, trees, features and leaf size"),
    ("IT25100689", "SVR", "Kernel, C, gamma and epsilon"),
    ("IT25100885", "Extra Trees", "Depth, trees, features and leaf size"),
    ("IT25101235", "Gradient Boosting", "Learning rate and number of trees"),
    ("IT25101414", "XGBoost", "Depth, trees and learning rate"),
    ("IT25101463", "LightGBM", "Leaves, depth, trees and learning rate"),
]
add_heading(doc, "4.1 Classification models", 2)
add_table(doc, ["Member", "Classifier", "Main parameters compared"], class_design, [1.35, 1.55, 3.3], 9.1)
add_heading(doc, "4.2 Regression models", 2)
add_table(doc, ["Member", "Regressor", "Main parameters compared"], reg_design, [1.35, 1.55, 3.3], 9.1)
add_heading(doc, "4.3 Training and model-selection procedure", 2)
add_bullets(doc, [
    "Classification selection metric: mean five-fold CV macro F1, supported by accuracy, balanced accuracy, macro recall, weighted F1 and per-class reports.",
    "Regression selection metric: mean five-fold CV RMSE, supported by MAE and R-squared.",
    "Configuration selection used only the 1,600 training rows. The 400-row test set was evaluated after selection.",
    "The realistic-to-realistic condition was the deployment candidate; full-to-full was a reference and full-to-realistic tested input mismatch.",
    "Training and validation scores were saved together so the overfitting gap remained visible.",
])
add_heading(doc, "4.4 Selected configurations", 2)
add_body_paragraph(doc, "The recommended realistic-input Extra Trees classifier used 150 trees, maximum depth 5, square-root feature sampling, minimum leaf size 2, and SMOTE inside each CV training fold. The recommended Gradient Boosting regressor used 140 estimators and a learning rate of 0.07. These settings are modest enough to explain and less likely to memorize the training data than unrestricted alternatives.")
# 5. Evaluation and Comparison.
add_section(doc, "5 Evaluation and Comparison")
add_body_paragraph(doc, "Dummy baselines established the minimum useful performance. The majority-class classifier achieved realistic test accuracy 0.765 but macro F1 only 0.289, demonstrating why accuracy alone was unsuitable. The mean-prediction regressor produced test RMSE 1.619 and R-squared approximately 0.000. Every trained model improved substantially on its corresponding baseline.")

cdf = pd.read_csv(RESULTS / "stage9_classification_group_comparison.csv")
crows = []
for _, row in cdf.iterrows():
    crows.append((row["model"], f"{row['cv_macro_f1_realistic']:.3f}", f"{row['test_macro_f1_realistic']:.3f}", f"{row['train_cv_gap_realistic']:.3f}", f"{row['high_recall_realistic']:.2f}"))
crows.append(("Dummy majority", "0.289", "0.289", "0.000", "0.00"))
add_heading(doc, "5.1 Classification comparison", 2)
add_table(doc, ["Model", "CV macro F1", "Test macro F1", "Train-CV gap", "High recall"], crows, [1.55, 1.2, 1.25, 1.15, 1.05], 8.6)
add_figure(doc, MODEL_PLOTS / "stage9_classification_comparison.png", 6.05, "Figure 3  Classification performance and overfitting under realistic inputs")
add_body_paragraph(doc, "Extra Trees was recommended. Its realistic CV macro F1 of 0.631 was only 0.004 below XGBoost, while its realistic test macro F1 was the highest at 0.623 and its training-CV gap was smaller at 0.107. It recalled three of five High-risk cases, giving High-risk recall 0.60, but precision was only 0.25. This is useful evidence of screening behaviour, not a reliable population estimate.")

rdf = pd.read_csv(RESULTS / "stage9_regression_group_comparison.csv")
rrows = []
for _, row in rdf.iterrows():
    rrows.append((row["model"], f"{row['cv_rmse_realistic']:.3f}", f"{row['test_rmse_realistic']:.3f}", f"{row['rmse_gap_realistic']:.3f}", f"{row['test_r2_realistic']:.3f}"))
rrows.append(("Dummy mean", "1.654", "1.619", "0.000", "-0.000"))
add_heading(doc, "5.2 Regression comparison", 2)
add_table(doc, ["Model", "CV RMSE", "Test RMSE", "RMSE gap", "Test R2"], rrows, [1.65, 1.15, 1.15, 1.15, 1.1], 8.8)
add_figure(doc, MODEL_PLOTS / "stage9_regression_comparison.png", 6.05, "Figure 4  Regression performance and overfitting under realistic inputs")
add_body_paragraph(doc, "Gradient Boosting was recommended. Its realistic CV RMSE of 0.915 was only 0.001 higher than XGBoost, which is not a meaningful practical difference in this experiment. Gradient Boosting achieved the lowest realistic test RMSE, 0.934, test MAE 0.715, R-squared 0.667, and a relatively small RMSE gap of 0.085. It therefore offered a stronger balance of accuracy, stability and explainability.")
add_heading(doc, "5.3 Overfitting diagnosis and controls", 2)
add_body_paragraph(doc, "Overfitting was diagnosed from the difference between training and validation-fold performance. The strongest classification warning was realistic KNN: training macro F1 reached 1.000 while CV macro F1 was 0.574, a gap of 0.426. LightGBM and SVM also showed sizeable gaps. Random Forest regression had the largest realistic RMSE gap at 0.370. The causes were limited training data, only 19 genuine High-risk training cases, model flexibility, and repeated values after rounding.")
add_body_paragraph(doc, "Simple controls included limited tree depth, minimum leaf sizes, larger KNN neighbourhoods, moderate SVM settings, shallow boosting, small search grids, an untouched final test set, and fold-safe scaling and SMOTE. SMOTE reduced imbalance within folds but did not create new real-world High-risk information.")
add_heading(doc, "5.4 Effect of realistic rounding", 2)
add_body_paragraph(doc, "Rounding slightly reduced most regression results, while classification changes varied by model. This does not make realistic inputs invalid. The intended real-world workflow is to train and test using the same user-facing precision. A full-precision model tested only on full-precision values proves performance under an unrealistic input assumption; the preserved mismatch experiment showed whether that assumption created fragility.")

# 6. Ethics.
add_section(doc, "6 Ethical Considerations and Bias Mitigation")
add_body_paragraph(doc, "Burnout information is sensitive. Predictions could influence how students are viewed or supported, and errors have different consequences. A false Low prediction may delay support, while a false High prediction may create anxiety, stigma, or unnecessary intervention. The model must therefore support voluntary screening and human review rather than automated academic or disciplinary decisions.")
ethics_rows = [
    ("Minority representation", "Only 24 High-risk records", "Collect more genuine cases; report uncertainty"),
    ("False reassurance", "High-risk student predicted Low or Medium", "Human review and clear non-diagnostic wording"),
    ("False alarm", "Low-risk student predicted High", "Use as invitation to support, not punishment"),
    ("Privacy", "Mental-health and behavioural attributes", "Consent, restricted access and minimal retention"),
    ("Bias", "Unknown subgroup representativeness", "Audit performance by gender and academic year"),
    ("Misuse", "Score used for ranking or exclusion", "Prohibit high-stakes automated decisions"),
]
add_table(doc, ["Issue", "Project risk", "Mitigation"], ethics_rows, [1.35, 2.3, 2.55], 8.8)
add_body_paragraph(doc, "SMOTE does not solve representation bias because it interpolates existing minority examples. Before any deployment, the institution would need a larger independent sample, consent and privacy review, subgroup evaluation, probability calibration where appropriate, monitoring for data drift, and a clear appeal or correction process. The system should also display limitations and routes to professional or university support.")

# 7. AI Tool Usage.
add_section(doc, "7 AI Tool Usage Declaration and Transparency")
add_body_paragraph(doc, "The group used generative AI assistance transparently. AI output was treated as a draft or review aid, not as evidence. Group members retained responsibility for all code, decisions, interpretations and written claims.")
ai_rows = [
    ("OpenAI Codex", "Extensive", "Notebook rebuilding, debugging, validation checks, explanation drafting, report structure and editing", "Executed every notebook; inspected metrics, plots and files; retained simple methods; reviewed decisions against assignment documents"),
]
add_table(doc, ["Tool", "Extent", "Supported work", "Verification and ownership"], ai_rows, [1.1, 0.9, 2.05, 2.25], 8.6)
add_body_paragraph(doc, "The group rejected or corrected outputs that conflicted with the data or course level. Examples include preventing SMOTE before cross-validation, avoiding target leakage, keeping the final test set out of model selection, preserving failed and overfitting results, and selecting stable models rather than simply reporting the highest isolated score.")

# 8. Reflections.
add_section(doc, "8 Reflections and Lessons Learned")
add_body_paragraph(doc, "The main lesson was that trustworthy evaluation depends more on process than on obtaining a very high score. The original overfitting problem became understandable once training and validation results were placed together. Leakage-safe pipelines reduced overly optimistic validation, while the five-case High-risk test set showed why a visually impressive recall value can still be uncertain.")
contrib_rows = [
    ("IT25100604", "Data cleaning", "XGBoost classifier; Random Forest regressor"),
    ("IT25100689", "Class balancing", "KNN classifier; SVR regressor"),
    ("IT25100885", "Outlier analysis", "LightGBM classifier; Extra Trees regressor"),
    ("IT25101235", "Feature selection", "Random Forest classifier; Gradient Boosting regressor"),
    ("IT25101414", "Scaling", "SVM classifier; XGBoost regressor"),
    ("IT25101463", "Encoding and precision", "Extra Trees classifier; LightGBM regressor"),
]
add_heading(doc, "8.1 Member contributions", 2)
add_table(doc, ["Member", "Preprocessing contribution", "Model contribution"], contrib_rows, [1.3, 2.1, 2.8], 8.8)
add_heading(doc, "8.2 Lessons for future work", 2)
add_bullets(doc, [
    "Rare classes require more real observations; synthetic balancing cannot replace data collection.",
    "A single test score is insufficient. Cross-validation, per-class metrics and training-validation gaps must be interpreted together.",
    "Realistic input precision should be designed before testing and applied consistently to training, validation and future inputs.",
    "Simple parameter constraints can improve generalization and are easier to defend during a viva.",
    "The final model should be selected from combined evidence, not from the highest test result alone.",
])
add_heading(doc, "8.3 Viva readiness", 2)
add_body_paragraph(doc, "Each member should be able to explain their preprocessing decision, model suitability, parameter variants, selected metric, five-fold validation, observed overfitting, realistic rounding experiment, and one limitation. The group conclusion is that Extra Trees is the preferred classifier and Gradient Boosting the preferred regressor, but neither is suitable for clinical or high-stakes use without substantially more independent data.")

# 9. References.
add_section(doc, "9 References")
refs = [
    "Breiman, L. (2001). Random Forests. Machine Learning, 45, 5-32. https://doi.org/10.1023/A:1010933404324",
    "Chen, T., and Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 785-794. https://doi.org/10.1145/2939672.2939785",
    "Chawla, N. V., Bowyer, K. W., Hall, L. O., and Kegelmeyer, W. P. (2002). SMOTE: Synthetic Minority Over-sampling Technique. Journal of Artificial Intelligence Research, 16, 321-357. https://doi.org/10.1613/jair.953",
    "Ke, G. et al. (2017). LightGBM: A Highly Efficient Gradient Boosting Decision Tree. Advances in Neural Information Processing Systems, 30.",
    "Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825-2830.",
    "Sri Lanka Institute of Information Technology. (2026). IT2011 Artificial Intelligence and Machine Learning Group Assignment Specification.",
    "Sri Lanka Institute of Information Technology. (2026). IT2011 Final Evaluation Documentation and Implementation Guidelines.",
    "The scikit-learn developers. (2026). Cross-validation and model evaluation user guide. https://scikit-learn.org/stable/modules/cross_validation.html",
    "The imbalanced-learn developers. (2026). SMOTE documentation. https://imbalanced-learn.org/stable/references/generated/imblearn.over_sampling.SMOTE.html",
]
for i, ref in enumerate(refs, start=1):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.28)
    p.paragraph_format.first_line_indent = Inches(-0.28)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(f"{i}. {ref}")
    set_run_font(r, 10.5)

# Ensure Word refreshes page fields when opened.
settings = doc.settings._element
update = settings.find(qn("w:updateFields"))
if update is None:
    update = OxmlElement("w:updateFields")
    settings.append(update)
update.set(qn("w:val"), "true")

doc.core_properties.title = "Student Burnout Analysis Final Group Report"
doc.core_properties.subject = "IT2011 Artificial Intelligence and Machine Learning"
doc.core_properties.author = "Group 2026-Y2-S1-MTR-02"
doc.core_properties.keywords = "student burnout, classification, regression, cross-validation"
doc.save(OUTPUT)
print(OUTPUT)
