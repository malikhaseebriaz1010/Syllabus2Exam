# 🎓 Syllabus2Exam

Upload lecture slides or notes and get a printable exam paper and a teacher answer key (PDF).
Made for the Programming Fundamentals (Python) project, University of South Asia.

## Files
| File | Job |
|---|---|
| `app.py` | Main file, connects everything |
| `design.py` | All design and layout (CSS, banner, cards, preview) |
| `config.py` | Settings (university, model, limits) and API key loading |
| `input_module.py` | Reads PDF / PPTX / TXT / MD files and checks inputs |
| `processing_module.py` | Builds the prompt and talks to Gemini |
| `output_module.py` | Makes the Question Paper and Answer Key PDFs |

## Run on your computer
```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # Windows: copy .env.example .env
```
Open `.env` and write your key: `GEMINI_API_KEY=your_real_key`
(free key from https://aistudio.google.com/apikey), then:
```bash
streamlit run app.py
```

## Keep the key safe
- The key stays in `.env` (your computer) or in Streamlit Secrets (online). It is never inside the code.
- `.env` is listed in `.gitignore`, so it is never uploaded to GitHub.

## Deploy for free (Streamlit Community Cloud)
1. Push this project to GitHub (without `.env`).
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **Create app**, choose your repository, branch `main` and main file `app.py`.
4. Open **Advanced settings** and paste into **Secrets**:
   ```
   GEMINI_API_KEY = "your_real_key"
   ```
5. Click **Deploy**.
