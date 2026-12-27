# processing_module.py
# Calculates totals, makes the prompt and asks Gemini for the questions and answers.

import json
from google import genai
from google.genai import types
import config


def calculate_totals(plan):
    # plan looks like {"MCQs": (10, 1), "Long Questions": (3, 5)}
    # each value is a tuple: (number of questions, marks per question)
    total_sections = 0
    total_questions = 0
    total_marks = 0

    for format_name in plan:
        count = int(plan[format_name][0])
        marks = int(plan[format_name][1])
        total_sections = total_sections + 1
        total_questions = total_questions + count
        total_marks = total_marks + count * marks

    return total_sections, total_questions, total_marks


def get_difficulty_text(difficulty):
    if difficulty == "Easy (Beginner)":
        return "Easy: simple recall of definitions and basic facts."
    elif difficulty == "Medium (Standard)":
        return "Medium: understanding and application with small examples."
    elif difficulty == "Hard (Analytical & Coding)":
        return "Hard: analytical questions, code tracing, output prediction and short coding tasks."
    else:
        return "Mixed: about 30% easy, 40% medium and 30% hard questions."


def build_prompt(notes, difficulty, plan, course):
    # Write one line for every selected format
    required = ""
    for format_name in plan:
        count = str(plan[format_name][0])
        marks = str(plan[format_name][1])
        required = required + "- " + count + " " + format_name + " (" + marks + " marks each)\n"

    example = """{
  "mcq": [{"question": "...", "options": ["...", "...", "...", "..."], "answer": "A", "explanation": "..."}],
  "short": [{"question": "...", "answer": "..."}],
  "long": [{"question": "...", "answer": "..."}]
}"""

    prompt = "You are a university examiner for the course: " + course + "\n"
    prompt = prompt + "Difficulty: " + get_difficulty_text(difficulty) + "\n\n"
    prompt = prompt + "Make an exam using ONLY the lecture notes below.\n"
    prompt = prompt + "Questions needed:\n" + required + "\n"
    prompt = prompt + "Reply ONLY with JSON in this shape:\n" + example + "\n"
    prompt = prompt + "Each MCQ has exactly 4 options (do not write A, B, C, D inside the options) "
    prompt = prompt + "and the answer is one letter. Use an empty list for formats not needed.\n\n"
    prompt = prompt + "LECTURE NOTES:\n" + notes
    return prompt


def clean_exam_data(data, plan):
    # Makes sure the AI answer has the right number of questions and options
    exam = {"mcq": [], "short": [], "long": []}

    for format_name in plan:
        key = config.FORMAT_INFO[format_name]["key"]
        wanted = int(plan[format_name][0])
        items = data.get(key, [])
        items = items[:wanted]

        for item in items:
            if type(item) != dict:
                continue
            question = str(item.get("question", ""))

            if key == "mcq":
                options = []
                for option in item.get("options", []):
                    if len(options) < 4:
                        options.append(str(option))
                while len(options) < 4:
                    options.append("-")

                answer = str(item.get("answer", "A")).strip().upper()[:1]
                if answer not in ("A", "B", "C", "D"):
                    answer = "A"

                exam["mcq"].append({
                    "question": question,
                    "options": options,
                    "answer": answer,
                    "explanation": str(item.get("explanation", "")),
                })
            else:
                exam[key].append({
                    "question": question,
                    "answer": str(item.get("answer", "")),
                })

    return exam


def generate_exam_paper(api_key, notes, difficulty, plan, course):
    # Returns (exam, "") if it works, or (None, error message) if it fails
    prompt = build_prompt(notes, difficulty, plan, course)
    error_message = ""
    tries = 0

    # Try up to 2 times
    while tries < 2:
        tries = tries + 1

        # try/except is used here because the internet call can fail
        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=config.MODEL_NAME,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.4,
                ),
            )
            data = json.loads(response.text)
            if type(data) == dict:
                return clean_exam_data(data, plan), ""
            error_message = "The AI answer was in the wrong format."
        except Exception as error:
            error_message = str(error)

    return None, "Could not make the exam. " + error_message
