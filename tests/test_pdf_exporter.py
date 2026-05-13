from pathlib import Path

from app.services.pdf_exporter import PDFExporter


def test_pdf_exporter_writes_html(tmp_path: Path) -> None:
    manuscript = tmp_path / "manuscript.md"
    manuscript.write_text("# Title\n\nBody text", encoding="utf-8")
    pdf_path = tmp_path / "book.pdf"
    html_path = tmp_path / "book.html"
    PDFExporter().export(manuscript, pdf_path, html_path, "Title")
    assert html_path.exists()
    assert pdf_path.exists()
