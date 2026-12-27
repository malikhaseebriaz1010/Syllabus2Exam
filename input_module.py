# input_module.py
# Reads the uploaded files and checks the user's inputs.

import io
from pptx import Presentation
from pypdf import PdfReader

# Tuple: file types we accept
SUPPORTED_EXTENSIONS = (".pdf", ".pptx", ".txt", ".md")


def read_pdf_file(raw_bytes):
    reader = PdfReader(io.BytesIO(raw_bytes))
    if reader.is_encrypted:
        return ""

    text = ""
    # Loop through every page of the PDF
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text = text + page_text + "\n"
    return text


def read_pptx_file(raw_bytes):
    presentation = Presentation(io.BytesIO(raw_bytes))
    text = ""
    slide_number = 1

    # Loop through every slide and every shape on the slide
    for slide in presentation.slides:
        text = text + "--- Slide " + str(slide_number) + " ---\n"
        for shape in slide.shapes:
            if shape.has_text_frame:
                text = text + shape.text_frame.text + "\n"
        slide_number = slide_number + 1
    return text


def read_text_file(raw_bytes):
    return raw_bytes.decode("utf-8", errors="ignore")


def extract_text_from_files(uploaded_files, pasted_text, max_chars):
    # Set: keeps only unique names, so the same file is not read twice
    seen_names = set()

    files_used = []     # list of files we read
    warnings = []       # list of messages for the user
    chunks = []         # list of texts

    for uploaded in uploaded_files:
        name = uploaded.name

        # Skip the file if its name is already in the set
        if name in seen_names:
            warnings.append("Duplicate file skipped: " + name)
            continue
        seen_names.add(name)

        lower_name = name.lower()
        raw_bytes = uploaded.getvalue()
        text = ""

        if lower_name.endswith(".pdf"):
            # A real PDF always starts with %PDF (slicing the first 4 bytes)
            if raw_bytes[:4] != b"%PDF":
                warnings.append("Not a valid PDF, skipped: " + name)
                continue
            text = read_pdf_file(raw_bytes)
        elif lower_name.endswith(".pptx"):
            # A real pptx file starts with PK
            if raw_bytes[:2] != b"PK":
                warnings.append("Not a valid PowerPoint, skipped: " + name)
                continue
            text = read_pptx_file(raw_bytes)
        elif lower_name.endswith(".txt") or lower_name.endswith(".md"):
            text = read_text_file(raw_bytes)
        else:
            warnings.append("Unsupported file type, skipped: " + name)
            continue

        if text.strip() == "":
            warnings.append("No readable text found in: " + name)
        else:
            chunks.append("### " + name + "\n" + text.strip())
            files_used.append(name)

    # Add the notes typed in the text box
    if pasted_text.strip() != "":
        chunks.append("### Pasted notes\n" + pasted_text.strip())
        files_used.append("Pasted notes")

    all_text = "\n\n".join(chunks)

    # Cut the text if it is too long
    limit = int(max_chars)
    if len(all_text) > limit:
        all_text = all_text[:limit]
        warnings.append("Notes were too long and were cut to " + str(limit) + " characters.")

    return all_text, files_used, warnings


def validate_inputs(chosen_formats, plan, api_key, notes_text):
    # Returns (True, "") if everything is fine, otherwise (False, message)
    if len(chosen_formats) == 0:
        return False, "Please select at least one question format."
    elif api_key == "":
        return False, "API key not found. Add it to the .env file (see README)."
    elif notes_text.strip() == "":
        return False, "No readable text found. Upload a file with text or paste some notes."

    for format_name in plan:
        count = plan[format_name][0]
        marks = plan[format_name][1]
        if count < 1 or marks < 1:
            return False, "Questions and marks must be at least 1 for " + format_name

    return True, ""
