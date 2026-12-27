# app.py
# Main file. Run it with:  streamlit run app.py
# It connects all the other files:
#   config.py            - settings and API key
#   design.py            - design and layout
#   input_module.py      - reads files and checks inputs
#   processing_module.py - talks to the AI
#   output_module.py     - makes the PDFs

import streamlit as st
import config
import design
import input_module
import processing_module
import output_module

st.set_page_config(page_title="Syllabus2Exam", page_icon="🎓", layout="wide")
design.apply_design()
design.show_hero()
design.show_how_it_works()

# ---------- Sidebar ----------
st.sidebar.header("⚙️ Settings")

api_key = config.get_api_key()
if api_key == "":
    # No key was found, so the user can type one (the letters are hidden)
    st.sidebar.warning("No API key found.")
    api_key = st.sidebar.text_input("Gemini API key", type="password").strip()
else:
    st.sidebar.success("🔒 API key loaded (kept on the server)")

st.sidebar.subheader("Paper details")
university = st.sidebar.text_input("University", value=config.UNIVERSITY)
department = st.sidebar.text_input("Department", value=config.DEPARTMENT)
course = st.sidebar.text_input("Course title", value="Programming Fundamentals (Python)")
time_allowed = st.sidebar.text_input("Time allowed", value="1 Hour")

# ---------- Step 1: notes ----------
design.step_title(1, "Add your lecture material")
left, right = st.columns(2)

upload_types = []
for extension in input_module.SUPPORTED_EXTENSIONS:
    upload_types.append(extension[1:])      # removes the dot, ".pdf" becomes "pdf"

uploaded_files = left.file_uploader(
    "Upload slides or notes", type=upload_types, accept_multiple_files=True)
pasted_text = right.text_area("...or paste your notes here", height=150)

# ---------- Step 2: difficulty and formats ----------
design.step_title(2, "Choose difficulty and question types")
col_a, col_b = st.columns(2)
difficulty = col_a.selectbox("Difficulty", config.DIFFICULTY_LIST, index=1)
chosen_formats = col_b.multiselect(
    "Question types (choose 1, 2 or all 3)", list(config.FORMAT_ORDER), default=["MCQs"])

# ---------- Step 3: number of questions and marks ----------
design.step_title(3, "Set the number of questions and marks")

# Dictionary: format name -> (number of questions, marks per question)
plan = {}

if len(chosen_formats) == 0:
    st.warning("⚠️ Please select at least one question type.")

# Show the input boxes only for the selected formats
for format_name in config.FORMAT_ORDER:
    if format_name in chosen_formats:
        info = config.FORMAT_INFO[format_name]
        col1, col2, col3 = st.columns([2, 2, 2])
        col1.markdown("**" + format_name + "**")
        count = int(col2.number_input("Questions - " + format_name, min_value=1, max_value=50,
                                      value=info["count"], key="count_" + format_name))
        marks = int(col3.number_input("Marks each - " + format_name, min_value=1, max_value=50,
                                      value=info["marks"], key="marks_" + format_name))
        plan[format_name] = (count, marks)

total_sections, total_questions, total_marks = processing_module.calculate_totals(plan)
design.show_totals(total_sections, total_questions, total_marks)
st.write("")

# ---------- Generate button ----------
if st.button("✨ Generate exam paper", type="primary", use_container_width=True):
    notes, files_used, warnings = input_module.extract_text_from_files(
        uploaded_files, pasted_text, config.MAX_CHARS)

    for message in warnings:
        st.info(message)

    is_valid, error_message = input_module.validate_inputs(
        chosen_formats, plan, api_key, notes)

    if not is_valid:
        st.error(error_message)
    else:
        status = st.empty()
        status.info("⏳ Writing your questions... this can take up to 40 seconds.")
        exam, ai_error = processing_module.generate_exam_paper(
            api_key, notes, difficulty, plan, course)
        status.empty()

        if exam is None:
            st.error(ai_error)
        else:
            meta = {
                "university": university,
                "department": department,
                "course": course,
                "time_allowed": time_allowed,
                "total_marks": str(total_marks),
            }
            # Save everything so it stays on the screen after a download click
            st.session_state["result"] = {
                "exam": exam,
                "plan": plan,
                "files": files_used,
                "paper_pdf": output_module.create_exam_pdf(exam, plan, meta, False),
                "key_pdf": output_module.create_exam_pdf(exam, plan, meta, True),
            }

# ---------- Results ----------
if "result" in st.session_state:
    result = st.session_state["result"]
    design.step_title(4, "Download your exam")
    st.success("✅ Your exam is ready! Made from: " + ", ".join(result["files"]))

    box1, box2 = st.columns(2)
    box1.download_button("⬇️ Question Paper (PDF)", result["paper_pdf"],
                         file_name="Question_Paper.pdf", mime="application/pdf",
                         use_container_width=True)
    box2.download_button("⬇️ Answer Key (PDF)", result["key_pdf"],
                         file_name="Answer_Key.pdf", mime="application/pdf",
                         use_container_width=True)

    tab1, tab2 = st.tabs(["📝 Question Paper Preview", "🔑 Answer Key Preview"])
    design.show_preview(tab1, result["exam"], result["plan"], False)
    design.show_preview(tab2, result["exam"], result["plan"], True)

design.show_footer()
