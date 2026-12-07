from __future__ import annotations

import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET


W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def main() -> int:
    path = Path(sys.argv[1]).resolve()
    required = [
        "1 Introduction and Problem Statement",
        "2 Dataset Description",
        "3 Preprocessing & EDA",
        "4 Model Design and Implementation",
        "5 Evaluation and Comparison",
        "6 Ethical Considerations and Bias Mitigation",
        "7 AI Tool Usage Declaration and Transparency",
        "8 Reflections and Lessons Learned",
        "9 References",
    ]

    with zipfile.ZipFile(path) as package:
        names = package.namelist()
        document_root = ET.fromstring(package.read("word/document.xml"))
        text = " ".join(t.text or "" for t in document_root.iter(W + "t"))
        missing = [heading for heading in required if heading not in text]
        placeholders = re.findall(
            r"\b(?:TODO|TBD|PLACEHOLDER|INSERT\s+HERE|ADD\s+NAME)\b",
            text,
            flags=re.IGNORECASE,
        )

        font_counts: Counter[str] = Counter()
        non_tnr: Counter[str] = Counter()
        xml_parts = [
            name
            for name in names
            if name.startswith("word/")
            and name.endswith(".xml")
            and (
                name == "word/document.xml"
                or name == "word/styles.xml"
                or "/header" in name
                or "/footer" in name
            )
        ]
        for name in xml_parts:
            root = ET.fromstring(package.read(name))
            for fonts in root.iter(W + "rFonts"):
                for key in ("ascii", "hAnsi", "eastAsia", "cs"):
                    value = fonts.get(W + key)
                    if value:
                        font_counts[value] += 1
                        if value.casefold() != "times new roman":
                            non_tnr[value] += 1

        sections = list(document_root.iter(W + "sectPr"))
        page_number_restarts = sum(
            1 for section in sections if section.find(W + "pgNumType") is not None
        )
        tables = len(list(document_root.iter(W + "tbl")))
        drawings = len(list(document_root.iter(W + "drawing")))

    print(f"file={path}")
    print(f"size_bytes={path.stat().st_size}")
    print(f"required_headings_missing={missing}")
    print(f"placeholder_tokens={placeholders}")
    print(f"section_properties={len(sections)}")
    print(f"page_number_restarts={page_number_restarts}")
    print(f"tables={tables}")
    print(f"drawings={drawings}")
    print(f"explicit_fonts={dict(font_counts)}")
    print(f"non_times_new_roman_fonts={dict(non_tnr)}")
    ok = not missing and not placeholders and not non_tnr and page_number_restarts <= 1
    print(f"audit={'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
