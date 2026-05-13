from __future__ import annotations

from html import escape
from pathlib import Path

from markdown import markdown


class PDFExporter:
    def export(self, manuscript_path: Path, pdf_path: Path, html_path: Path, title: str) -> Path:
        markdown_text = manuscript_path.read_text(encoding="utf-8")
        body = markdown(markdown_text, extensions=["tables", "toc"])
        html = self._wrap_html(body, title)
        html_path.write_text(html, encoding="utf-8")
        try:
            from weasyprint import HTML

            HTML(string=html, base_url=str(manuscript_path.parent)).write_pdf(str(pdf_path))
        except Exception:
            self._export_reportlab(markdown_text, pdf_path, title)
        return pdf_path

    def _wrap_html(self, body: str, title: str) -> str:
        return f"""
        <html>
          <head>
            <meta charset=\"utf-8\" />
            <title>{escape(title)}</title>
            <style>
              @page {{ size: A4; margin: 1in; @bottom-center {{ content: counter(page); font-size: 10pt; }} }}
              body {{ font-family: Georgia, serif; line-height: 1.55; color: #222; }}
              h1, h2, h3 {{ page-break-after: avoid; }}
              h1 {{ text-align: center; margin-top: 3rem; }}
              h2 {{ margin-top: 2rem; }}
              p {{ margin: 0.6rem 0; text-align: justify; }}
            </style>
          </head>
          <body>{body}</body>
        </html>
        """

    def _export_reportlab(self, text: str, pdf_path: Path, title: str) -> None:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

        pdf_path.parent.mkdir(parents=True, exist_ok=True)
        doc = SimpleDocTemplate(str(pdf_path), pagesize=A4)
        styles = getSampleStyleSheet()
        story = [Paragraph(title, styles["Title"]), Spacer(1, 24)]
        for paragraph in text.split("\n\n"):
            story.append(Paragraph(paragraph.replace("\n", "<br/>"), styles["BodyText"]))
            story.append(Spacer(1, 12))
        doc.build(story)
