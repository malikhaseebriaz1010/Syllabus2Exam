# output_module.py
# Makes the Question Paper PDF and the Answer Key PDF.

from fpdf import FPDF
import config

# Dictionary: special characters (keys) are replaced by simple ones (values)
# because the basic PDF font cannot print them
CHAR_FIXES = {
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u2022": "-", "\u2026": "...",
    "\u00d7": "x", "\u2264": "<=", "\u2265": ">=", "\u2192": "->",
    "\u00a0": " ", "\t": "    ",
}


def clean_text(text):
    text = str(text)
    for bad in CHAR_FIXES:
        text = text.replace(bad, CHAR_FIXES[bad])
    return text.encode("latin-1", "replace").decode("latin-1")


def add_header(pdf, meta, is_answer_key):
    pdf.set_text_color(20, 30, 70)
    pdf.set_font("Helvetica", "B", 17)
    pdf.cell(0, 9, clean_text(meta["university"]), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 6, clean_text(meta["department"]), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, clean_text(meta["course"]), align="C", new_x="LMARGIN", new_y="NEXT")

    # Only the answer key has this red line
    if is_answer_key:
        pdf.set_text_color(160, 30, 30)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 7, "ANSWER KEY - TEACHER COPY (CONFIDENTIAL)", align="C",
                 new_x="LMARGIN", new_y="NEXT")

    pdf.set_text_color(0, 0, 0)
    pdf.ln(1)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(3)

    half = (pdf.w - pdf.l_margin - pdf.r_margin) / 2
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.cell(half, 7, "Time Allowed: " + clean_text(meta["time_allowed"]))
    pdf.cell(half, 7, "Total Marks: " + str(meta["total_marks"]), align="R",
             new_x="LMARGIN", new_y="NEXT")

    # Student name and roll number are only on the question paper
    if not is_answer_key:
        pdf.cell(half, 8, "Student Name: ______________________")
        pdf.cell(half, 8, "Roll No: ________________", align="R", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
        pdf.set_font("Helvetica", "I", 9.5)
        pdf.multi_cell(0, 5, "Instructions: Attempt all questions. Write clearly.",
                       new_x="LMARGIN", new_y="NEXT")

    pdf.line(pdf.l_margin, pdf.get_y() + 1, pdf.w - pdf.r_margin, pdf.get_y() + 1)
    pdf.ln(5)


def add_mcq(pdf, item, number, marks, is_answer_key):
    pdf.set_font("Helvetica", "B", 10.5)
    line = "Q" + str(number) + ". " + item["question"] + "  [" + str(marks) + "]"
    pdf.multi_cell(0, 5.5, clean_text(line), new_x="LMARGIN", new_y="NEXT")

    letters = ["A", "B", "C", "D"]
    pdf.set_font("Helvetica", "", 10.5)
    for i in range(4):
        pdf.set_x(pdf.l_margin + 8)
        option_line = "(" + letters[i] + ") " + item["options"][i]
        pdf.multi_cell(0, 5.5, clean_text(option_line), new_x="LMARGIN", new_y="NEXT")

    # The teacher copy also shows the correct answer
    if is_answer_key:
        pdf.set_text_color(0, 110, 50)
        pdf.set_font("Helvetica", "B", 10)
        pdf.multi_cell(0, 5.5, "Correct answer: " + item["answer"], new_x="LMARGIN", new_y="NEXT")
        if item["explanation"] != "":
            pdf.set_font("Helvetica", "I", 9.5)
            pdf.multi_cell(0, 5, clean_text("Why: " + item["explanation"]),
                           new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)


def add_written_question(pdf, item, number, marks, format_key, is_answer_key):
    pdf.set_font("Helvetica", "B", 10.5)
    line = "Q" + str(number) + ". " + item["question"] + "  [" + str(marks) + "]"
    pdf.multi_cell(0, 5.5, clean_text(line), new_x="LMARGIN", new_y="NEXT")

    if is_answer_key:
        pdf.set_text_color(0, 110, 50)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 5.5, "Model answer:", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5, clean_text(item["answer"]), new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)
    else:
        # Empty lines for the student to write on
        if format_key == "short":
            lines = 3
        else:
            lines = 8
        pdf.set_draw_color(170, 170, 170)
        for i in range(lines):
            pdf.ln(6.5)
            pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
        pdf.set_draw_color(0, 0, 0)


def add_page_numbers(pdf):
    total_pages = pdf.page
    pdf.set_auto_page_break(False)
    for page_number in range(1, total_pages + 1):
        pdf.page = page_number
        pdf.set_y(-14)
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(110, 110, 110)
        pdf.cell(0, 8, "Page " + str(page_number) + " of " + str(total_pages), align="C")


def create_exam_pdf(exam, plan, meta, is_answer_key):
    # is_answer_key False = student paper, True = teacher answer key
    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(18, 15, 18)
    pdf.add_page()
    add_header(pdf, meta, is_answer_key)

    number = 1
    section_letters = ["A", "B", "C"]
    section_index = 0

    for format_name in config.FORMAT_ORDER:
        if format_name not in plan:
            continue

        marks = int(plan[format_name][1])
        format_key = config.FORMAT_INFO[format_name]["key"]
        questions = exam[format_key]
        if len(questions) == 0:
            continue

        heading = "Section " + section_letters[section_index] + ": "
        heading = heading + config.FORMAT_INFO[format_name]["title"]
        heading = heading + "  (" + str(len(questions)) + " x " + str(marks)
        heading = heading + " = " + str(len(questions) * marks) + " marks)"
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(20, 30, 70)
        pdf.multi_cell(0, 7, clean_text(heading), new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)
        pdf.ln(1)
        section_index = section_index + 1

        for item in questions:
            if format_key == "mcq":
                add_mcq(pdf, item, number, marks, is_answer_key)
            else:
                add_written_question(pdf, item, number, marks, format_key, is_answer_key)
            pdf.ln(4)
            number = number + 1
        pdf.ln(2)

    add_page_numbers(pdf)
    # bytes() changes the PDF into bytes so Streamlit can download it
    return bytes(pdf.output())
