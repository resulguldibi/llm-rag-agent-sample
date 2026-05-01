#!/usr/bin/env python3
"""Generate sample DOCX and PDF documents for ingestion testing.

Creates `data/docs/sample_policy.docx` (always) and `data/docs/sample_policy.pdf`
if `reportlab` is installed. If not installed, prints instructions to install it.
"""
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parents[1] / "data" / "docs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

DOCX_PATH = OUT_DIR / "sample_policy.docx"
PDF_PATH = OUT_DIR / "sample_policy.pdf"

POLICY_TEXT = (
    "Return & Refund Policy\n\n"
    "Last updated: 2026-05-01\n\n"
    "Thank you for shopping with Acme Inc. If you are not entirely satisfied with your\n"
    "purchase, we're here to help.\n\n"
    "Returns\n"
    "You have 30 calendar days to return an item from the date you received it. To be\n"
    "eligible for a return, your item must be unused and in the same condition that you\n"
    "received it. Your item must be in the original packaging.\n\n"
    "Refunds\n"
    "Once we receive your item, we will inspect it and notify you that we have received\n"
    "your returned item. We will immediately notify you on the status of your refund after\n"
    "inspecting the item. If your return is approved, we will initiate a refund to your\n"
    "credit card (or original method of payment). You will receive the credit within a\n"
    "certain amount of days, depending on your card issuer's policies.\n\n"
    "Exchanges\n"
    "If you need to exchange an item for the same item, send us an email at support@acme.example\n"
    "with your order number and details.\n\n"
    "Contact Us\n"
    "If you have any questions on how to return your item to us, contact us at\n"
    "support@acme.example."
)

def make_docx(path: Path, text: str) -> None:
    try:
        from docx import Document
    except Exception as exc:
        print("python-docx not available:", exc)
        return

    doc = Document()
    for para in text.split('\n\n'):
        doc.add_paragraph(para)
    doc.save(path)
    print(f"Wrote DOCX: {path}")


def make_pdf(path: Path, text: str) -> None:
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
    except Exception:
        print("reportlab not installed; skipping PDF generation.")
        print("To install: pip install reportlab")
        return

    c = canvas.Canvas(str(path), pagesize=letter)
    width, height = letter
    y = height - 72
    max_width = width - 72
    for para in text.split('\n\n'):
        lines = []
        words = para.split()
        line = ""
        for w in words:
            if c.stringWidth(line + " " + w, "Helvetica", 10) < max_width:
                line = (line + " " + w).strip()
            else:
                lines.append(line)
                line = w
        if line:
            lines.append(line)

        for ln in lines:
            c.setFont("Helvetica", 10)
            c.drawString(36, y, ln)
            y -= 14
            if y < 72:
                c.showPage()
                y = height - 72

        y -= 10

    c.save()
    print(f"Wrote PDF: {path}")


def main() -> None:
    make_docx(DOCX_PATH, POLICY_TEXT)
    make_pdf(PDF_PATH, POLICY_TEXT)


if __name__ == "__main__":
    main()
