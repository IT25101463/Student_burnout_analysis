from pathlib import Path
import pdfplumber

sources = {
    "assignment_specification": Path(r"D:\SLIIT\Year 02\Semester 01\AIML\Project\Group Assignment Specification.pdf"),
    "final_documentation": Path(r"D:\SLIIT\Year 02\Semester 01\AIML\Project\Final Evaluation - Documentation.pdf"),
    "final_implementation": Path(r"D:\SLIIT\Year 02\Semester 01\AIML\Project\Final Evaluation - Implementation.pdf"),
    "progress_review": Path(r"D:\SLIIT\Year 02\Semester 01\AIML\Project\Progress Review I - Data Preprocessing and EDA.pdf"),
    "proposal_presentation": Path(r"D:\SLIIT\Year 02\Semester 01\AIML\Project\Proposal Presentation.pdf"),
}
out = Path(r"New_Work\report\_stage10_template_qa")
out.mkdir(parents=True, exist_ok=True)
for name, path in sources.items():
    with pdfplumber.open(path) as pdf:
        pages = []
        for index, page in enumerate(pdf.pages, start=1):
            pages.append(f"\n===== PAGE {index} =====\n{page.extract_text(layout=True) or ''}")
    target = out / f"{name}.txt"
    target.write_text("\n".join(pages), encoding="utf-8")
    print(name, len(pages), target.stat().st_size)
