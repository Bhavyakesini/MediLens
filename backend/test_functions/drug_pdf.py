import fitz  # PyMuPDF
import re

def extract_drugs_from_pdf(pdf_path):
    drug_data = {}

    drug_pattern = re.compile(
        r"(?i)\b([A-Z][a-z]+(?:\s[A-Z][a-z]+)?)\b[:\-]?\s*([\d.]+)\s*(ng/mL|ug/mL|mg/mL|pg/mL)"
    )

    with fitz.open(pdf_path) as doc:
        for page in doc:
            text = page.get_text()
            matches = drug_pattern.findall(text)
            for match in matches:
                drug_name = match[0].strip()
                level_value = float(match[1])
                unit = match[2]

                if unit == "ng/mL":
                    level_mg = level_value / 1_000_000
                elif unit == "ug/mL":
                    level_mg = level_value / 1000
                elif unit == "mg/mL":
                    level_mg = level_value
                elif unit == "pg/mL":
                    level_mg = level_value / 1_000_000_000
                else:
                    continue

                drug_data[drug_name] = level_mg

    return drug_data
