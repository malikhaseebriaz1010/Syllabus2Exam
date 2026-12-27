# design.py
# ALL the design and layout of the website is in this file:
# colors, fonts, banner, cards, steps and the preview.
# The other files do not contain any design code.

import streamlit as st
import config

# CSS = the style rules (colors, fonts, spacing) of the web page
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Poppins', sans-serif; }

/* hide the default Streamlit menu and footer */
#MainMenu, footer { visibility: hidden; }

/* top banner */
.hero {
    background: linear-gradient(135deg, #14214d 0%, #26408b 60%, #3a5bc0 100%);
    padding: 2rem 2.2rem;
    border-radius: 18px;
    margin-bottom: 1.2rem;
    border-bottom: 5px solid #d4a72c;
    box-shadow: 0 8px 24px rgba(20, 33, 77, 0.25);
}
.hero h1 { color: white; margin: 0; font-size: 2.3rem; }
.hero p { color: #dfe6ff; margin: 0.4rem 0 0.8rem 0; font-size: 1.05rem; }
.chip {
    display: inline-block;
    background: rgba(255, 255, 255, 0.15);
    color: white;
    padding: 0.25rem 0.8rem;
    border-radius: 20px;
    font-size: 0.8rem;
    margin-right: 0.4rem;
}

/* "how it works" cards */
.how-card {
    background: white;
    border: 1px solid #d5dcf0;
    border-radius: 14px;
    padding: 1rem;
    text-align: center;
    box-shadow: 0 2px 8px rgba(20, 33, 77, 0.08);
    transition: transform 0.2s;
}
.how-card:hover { transform: translateY(-4px); }
.how-card .icon { font-size: 1.8rem; }
.how-card .title { font-weight: 600; color: #14214d; }
.how-card .text { font-size: 0.85rem; color: #5a6585; }

/* step titles: a gold circle with a number */
.step-title {
    display: flex;
    align-items: center;
    margin: 1.8rem 0 0.8rem 0;
    font-size: 1.3rem;
    font-weight: 600;
    color: #14214d;
}
.step-number {
    background: #d4a72c;
    color: white;
    width: 2.1rem;
    height: 2.1rem;
    border-radius: 50%;
    text-align: center;
    line-height: 2.1rem;
    margin-right: 0.7rem;
    font-size: 1rem;
}

/* total cards */
.stat-card {
    background: #f4f6fc;
    border: 1px solid #d5dcf0;
    border-left: 6px solid #d4a72c;
    border-radius: 12px;
    padding: 0.9rem;
    text-align: center;
}
.stat-card .num { font-size: 2rem; font-weight: 700; color: #14214d; }
.stat-card .label { font-size: 0.75rem; color: #5a6585; text-transform: uppercase; letter-spacing: 0.06em; }

/* buttons */
button[kind="primary"], button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #14214d, #26408b);
    color: white;
    border: none;
    border-radius: 12px;
    font-weight: 600;
    padding: 0.7rem;
}
button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(135deg, #26408b, #3a5bc0);
    color: white;
}
.stDownloadButton button { border-radius: 12px; border: 2px solid #26408b; font-weight: 600; }

/* upload box and sidebar */
[data-testid="stFileUploaderDropzone"] { border: 2px dashed #26408b; border-radius: 14px; background: #f4f6fc; }
[data-testid="stSidebar"] { background: #f4f6fc; border-right: 3px solid #d4a72c; }

.footer { text-align: center; color: #8a93ad; font-size: 0.8rem; margin-top: 3rem; }
</style>
"""


def apply_design():
    st.markdown(CSS, unsafe_allow_html=True)


def show_hero():
    html = '<div class="hero">'
    html = html + "<h1>🎓 Syllabus2Exam</h1>"
    html = html + "<p>Turn your lecture slides into a ready-to-print exam in seconds.</p>"
    html = html + '<span class="chip">📄 PDF, PPTX, TXT, MD</span>'
    html = html + '<span class="chip">🤖 AI powered</span>'
    html = html + '<span class="chip">🔑 Answer key included</span>'
    html = html + "</div>"
    st.markdown(html, unsafe_allow_html=True)


def show_how_it_works():
    # Three small cards that explain the app
    icons = ["📤", "⚙️", "📥"]
    titles = ["Upload", "Choose", "Download"]
    texts = [
        "Add your slides or notes",
        "Pick difficulty, formats and marks",
        "Get the paper and the answer key",
    ]
    columns = st.columns(3)
    for i in range(3):
        html = '<div class="how-card">'
        html = html + '<div class="icon">' + icons[i] + "</div>"
        html = html + '<div class="title">' + titles[i] + "</div>"
        html = html + '<div class="text">' + texts[i] + "</div></div>"
        columns[i].markdown(html, unsafe_allow_html=True)


def step_title(number, text):
    html = '<div class="step-title"><div class="step-number">' + str(number) + "</div>"
    html = html + text + "</div>"
    st.markdown(html, unsafe_allow_html=True)


def stat_card(number, label):
    html = '<div class="stat-card"><div class="num">' + str(number) + "</div>"
    html = html + '<div class="label">' + label + "</div></div>"
    return html


def show_totals(sections, questions, marks):
    col1, col2, col3 = st.columns(3)
    col1.markdown(stat_card(sections, "Total sections"), unsafe_allow_html=True)
    col2.markdown(stat_card(questions, "Total questions"), unsafe_allow_html=True)
    col3.markdown(stat_card(marks, "Total marks"), unsafe_allow_html=True)


def show_preview(box, exam, plan, show_answers):
    # box = the tab where the preview is drawn
    number = 1
    letters = ["A", "B", "C", "D"]

    for format_name in config.FORMAT_ORDER:
        if format_name not in plan:
            continue
        key = config.FORMAT_INFO[format_name]["key"]
        box.markdown("#### " + config.FORMAT_INFO[format_name]["title"])

        for item in exam[key]:
            box.markdown("**Q" + str(number) + ".** " + item["question"])
            if key == "mcq":
                options_text = ""
                for i in range(4):
                    options_text = options_text + "&nbsp;&nbsp;&nbsp;(" + letters[i] + ") " + item["options"][i] + "  \n"
                box.markdown(options_text)
            if show_answers:
                box.success("Answer: " + item["answer"])
                if key == "mcq" and item["explanation"] != "":
                    box.caption(item["explanation"])
            number = number + 1


def show_footer():
    html = '<div class="footer">Syllabus2Exam · Programming Fundamentals Project · '
    html = html + config.UNIVERSITY + "</div>"
    st.markdown(html, unsafe_allow_html=True)
