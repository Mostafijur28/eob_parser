# from pathlib import Path
# from docling.document_converter import DocumentConverter
#
#
# class PDFReader:
#
#     @staticmethod
#     def read(pdf_path):
#
#         converter = DocumentConverter()
#
#         result = converter.convert(
#             str(pdf_path)
#         )
#
#         document = result.document
#
#         markdown = document.export_to_markdown()
#
#         return markdown
#
#     @staticmethod
#     def read_pages(pdf_path):
#
#         converter = DocumentConverter()
#
#         result = converter.convert(
#             str(pdf_path)
#         )
#
#         document = result.document
#
#         markdown = document.export_to_markdown()
#
#         pages = markdown.split("\f")
#
#         return pages

import pdfplumber
import fitz  # PyMuPDF


class PDFReader:

    @staticmethod
    def read(pdf_path):
        """
        Extract entire PDF text.

        First tries pdfplumber.
        Falls back to PyMuPDF if needed.
        """

        text = PDFReader._read_pdfplumber(pdf_path)

        if text.strip():
            return text

        return PDFReader._read_pymupdf(pdf_path)

    @staticmethod
    def read_pages(pdf_path):
        """
        Returns list of page texts.
        Useful for multi-page claim handling.
        """

        pages = []

        with pdfplumber.open(pdf_path) as pdf:

            for page in pdf.pages:

                page_text = page.extract_text()

                if page_text:
                    pages.append(page_text)
                else:
                    pages.append("")

        return pages

    @staticmethod
    def _read_pdfplumber(pdf_path):

        pages = []

        try:

            with pdfplumber.open(pdf_path) as pdf:

                for page in pdf.pages:

                    page_text = page.extract_text()

                    if page_text:
                        pages.append(page_text)

        except Exception as e:

            print(
                f"pdfplumber failed: {pdf_path}"
            )
            print(e)

        return "\n".join(pages)

    @staticmethod
    def _read_pymupdf(pdf_path):

        pages = []

        try:

            doc = fitz.open(pdf_path)

            for page in doc:

                pages.append(
                    page.get_text()
                )

            doc.close()

        except Exception as e:

            print(
                f"PyMuPDF failed: {pdf_path}"
            )
            print(e)

        return "\n".join(pages)