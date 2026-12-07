
from io import BytesIO
from pypdf import PdfReader
from pptx import Presentation
from docx import Document
from openpyxl import load_workbook



def read_pdf(file):

    pdf = PdfReader(BytesIO(file.getvalue()))

    text = f"\n[Document: {file.name}]\n"

    for page_number, page in enumerate(pdf.pages, start=1):

        page_text = page.extract_text() or ""

        text += (
            f"\n[Page {page_number}]\n"
            f"{page_text}\n"
        )

    return text




def read_ppt(file):

    presentation = Presentation(BytesIO(file.getvalue()))

    text = f"\n[Presentation: {file.name}]\n"

    for slide_number, slide in enumerate(
        presentation.slides, start=1
    ):

        slide_title = ""

        if slide.shapes.title:
            slide_title = slide.shapes.title.text.strip()

        text += f"\n[Slide {slide_number}]"

        if slide_title:
            text += f" [Title: {slide_title}]"

        text += "\n"

        for shape in slide.shapes:

            if hasattr(shape, "text") and shape.text.strip():

                # Avoid repeating the slide title
                if shape == slide.shapes.title:
                    continue

                text += shape.text + "\n"

    return text




def read_docx(file):

    document = Document(BytesIO(file.getvalue()))

    text = f"\n[Document: {file.name}]\n"

    for index, paragraph in enumerate(
        document.paragraphs, start=1
    ):

        if paragraph.text.strip():

            text += (
                f"\n[Paragraph {index}]\n"
                f"{paragraph.text}\n"
            )

    for table_number, table in enumerate(
        document.tables, start=1
    ):

        text += f"\n[Table {table_number}]\n"

        for row_number, row in enumerate(
            table.rows, start=1
        ):

            text += (
                f"[Row {row_number}] "
                + " | ".join(cell.text for cell in row.cells)
                + "\n"
            )

    return text



def read_txt(file):

    content = file.getvalue().decode(
        "utf-8",
        errors="replace"
    )

    text = f"\n[Document: {file.name}]\n"

    for line_number, line in enumerate(
        content.splitlines(), start=1
    ):

        text += f"[Line {line_number}] {line}\n"

    return text




def read_excel(file):

    workbook = load_workbook(
        BytesIO(file.getvalue()),
        read_only=True,
        data_only=True
    )

    text = f"\n[Workbook: {file.name}]\n"

    for sheet in workbook.worksheets:

        text += f"\n[Sheet: {sheet.title}]\n"

        for row_number, row in enumerate(
            sheet.iter_rows(values_only=True),
            start=1
        ):

            values = [
                str(value) if value is not None else ""
                for value in row
            ]

            if any(values):

                text += (
                    f"[Row {row_number}] "
                    + " | ".join(values)
                    + "\n"
                )

    workbook.close()

    return text



def extract_documents(files):

    supported_formats = {
        ".pdf": read_pdf,
        ".pptx": read_ppt,
        ".docx": read_docx,
        ".txt": read_txt,
        ".xlsx": read_excel
    }

    combined_text = ""
    errors = []

    for file in files:

        extension = "." + file.name.rsplit(".", 1)[-1].lower()

        reader = supported_formats.get(extension)

        if reader is None:
            errors.append(f"Unsupported file: {file.name}")
            continue

        try:

            file_text = reader(file)

            if not file_text.strip():
                errors.append(
                    f"No readable text found in: {file.name}"
                )
                continue

            combined_text += (
                f"\n\n===== DOCUMENT: {file.name} =====\n"
                f"{file_text}"
            )

        except Exception as error:

            errors.append(f"{file.name}: {error}")

    return combined_text, errors
