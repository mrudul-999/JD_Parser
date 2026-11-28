# JD Parser & Resume Tailor

Tailors your LaTeX resume (`resume.tex`) to any job description using Google Gemini. It automatically picks your **top 3 matching projects** and gives you ready-to-paste LaTeX bullets to boost your ATS match score to **95%+**.

---

## Quickstart

### 1. Setup API Key
Create a `.env` file in the project root:
```bash
echo "GEMINI_API_KEY=your_key_here" > .env
```
*(No `pip install` required — runs on standard Python 3.8+)*

### 2. Run

**Option A — From a file (easiest):**
Paste the job description into `your_job_description.txt` and run:
```bash
python3 parse_jd.py --file your_job_description.txt
```

**Option B — Interactive paste:**
```bash
python3 parse_jd.py
```
*(Paste your text and press `Ctrl+D` on Mac/Linux or `Ctrl+Z` on Windows)*

**Option C — Chat / Agent mode:**
Paste the job description directly into the chat prompt. The agent handles the rest.

---

## Output Files

| File | What it contains |
| :--- | :--- |
| **`<Company>.txt`** | Complete dossier: Top 3 matching projects + tailoring advice |
| **`projects.tex`** | Top 3 projects formatted in LaTeX (ready to paste into `resume.tex`) |
| **`advice.txt`** | Match score (1–100), experience to cut, missing skills, and tailored `\resumeItem{}` bullets |

---

## CLI Options

```bash
python3 parse_jd.py [OPTIONS]
```

- `-f, --file PATH` — Path to job description text file.
- `-j, --jd TEXT` — Raw job description string.
- `-c, --company NAME` — Set company name for the output file (inferred automatically if omitted).
- `-l, --limit NUM` — Number of matching projects to return (default: `3`).
- `-r, --resume PATH` — Source LaTeX resume (default: `resume.tex`).
