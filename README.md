# Job Description Parser & Resume Tailor (`JD_Parser`)

An automated resume tailoring system powered by Gemini that compares your LaTeX resume ([resume.tex](file:///Users/mrudul/Desktop/JD_Parser/resume.tex)) against any target Job Description (JD). It ranks and selects your top 3 most relevant projects and generates direct, actionable advice with ready-to-paste LaTeX snippets to bring your match score to **95%+**.

---

## Table of Contents

- [Features](#features)
- [Prerequisites & Setup](#prerequisites--setup)
- [How to Work With It](#how-to-work-with-it)
  - [Method 1: Agent / Chat Mode (Recommended)](#method-1-agent--chat-mode-recommended)
  - [Method 2: Standalone Python CLI (`parse_jd.py`)](#method-2-standalone-python-cli-parse_jdpy)
- [Input Files](#input-files)
- [Generated Output Files](#generated-output-files)
- [Workflow: Updating Your Resume](#workflow-updating-your-resume)
- [File Structure](#file-structure)

---

## Features

- **Automated Project Matching**: Evaluates all projects defined in [resume.tex](file:///Users/mrudul/Desktop/JD_Parser/resume.tex) and selects the top 3 that align closest with the JD tech stack and domain.
- **Match Score Evaluation**: Rates your current match on a scale of 1–100 with a roadmap to reach 95%+.
- **Section Ordering Decision**: Answers strictly with `YES.` or `NO.` on whether to place Projects above Experience.
- **Experience Pruning**: Identifies obsolete or irrelevant tools, buzzwords, and systems to remove or streamline.
- **Missing Skills as LaTeX**: Formats missing keywords into category lines ready for your `\section{Technical Skills}` block.
- **Forceful Tailoring Bullet Points**: Generates copy-pasteable `\resumeItem{\textbf{Action Verb} ...}` bullets with measurable achievements.
- **Zero External Python Dependencies**: Built entirely with Python standard libraries (`urllib`, `json`, `argparse`, `re`).

---

## Prerequisites & Setup

1. **Python 3.8+**:
   Check your Python installation:
   ```bash
   python3 --version
   ```
   *No third-party packages (e.g. `pip install`) are required.*

2. **Gemini API Key**:
   Create a `.env` file in the project root:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```
   Or export it in your environment:
   ```bash
   export GEMINI_API_KEY="your_gemini_api_key_here"
   ```

---

## How to Work With It

You can use this tool in two convenient ways:

### Method 1: Agent / Chat Mode (Recommended)

When working inside Antigravity or an AI workspace:
1. Copy the target job posting text.
2. Paste the Job Description directly into the chat or prompt.
3. The workspace agent automatically adheres to [AGENTS.md](file:///Users/mrudul/Desktop/JD_Parser/AGENTS.md):
   - Identifies the hiring company name (e.g., `Google`, `Amazon`, `Gameforge`).
   - Parses [resume.tex](file:///Users/mrudul/Desktop/JD_Parser/resume.tex) and selects the top 3 matching projects.
   - Generates tailoring advice and match score.
   - Automatically writes `<company_name>.txt`, [projects.tex](file:///Users/mrudul/Desktop/JD_Parser/projects.tex), [output.tex](file:///Users/mrudul/Desktop/JD_Parser/output.tex), and [advice.txt](file:///Users/mrudul/Desktop/JD_Parser/advice.txt).

---

### Method 2: Standalone Python CLI (`parse_jd.py`)

Run the parser directly via the terminal using [parse_jd.py](file:///Users/mrudul/Desktop/JD_Parser/parse_jd.py).

#### Option A: From a JD File (e.g., `your_job_description.txt`)
Paste the job description into [your_job_description.txt](file:///Users/mrudul/Desktop/JD_Parser/your_job_description.txt) and run:
```bash
python3 parse_jd.py --file your_job_description.txt
```

#### Option B: Interactive Terminal Paste
Run without arguments and paste the job description directly into your terminal:
```bash
python3 parse_jd.py
```
*When finished pasting, press `Ctrl+D` (Mac/Linux) or `Ctrl+Z` then `Enter` (Windows) to process.*

#### Option C: Passing as a Command-Line String
```bash
python3 parse_jd.py --jd "Software Engineer position requiring Python, React, and AWS..."
```

#### CLI Flags & Options:
| Flag | Description | Default |
| :--- | :--- | :--- |
| `-f`, `--file` | Path to a text file containing the job description | `None` |
| `-j`, `--jd` | Raw job description string | `None` |
| `-c`, `--company` | Override inferred company name (used for `<company>.txt`) | Inferred from JD |
| `-r`, `--resume` | Path to your source LaTeX resume | `resume.tex` |
| `-o`, `--output` | Destination path for selected LaTeX projects | `projects.tex` |
| `-a`, `--advice` | Destination path for tailoring recommendations | `advice.txt` |
| `-l`, `--limit` | Number of top projects to select | `3` |

---

## Input Files

- [resume.tex](file:///Users/mrudul/Desktop/JD_Parser/resume.tex): Your primary LaTeX resume. It must include a `\section{Projects}` block enclosing projects wrapped in `\resumeProjectHeading`.
- [your_job_description.txt](file:///Users/mrudul/Desktop/JD_Parser/your_job_description.txt): Working scratchpad to paste the latest job description before running the CLI.

---

## Generated Output Files

Whenever an analysis completes, the following files are produced or updated:

1. **`<company_name>.txt`** (e.g., `Google.txt`, `Gameforge.txt`, `Company.txt`):
   - All-in-one dossier for the job application.
   - Contains the top 3 formatted LaTeX projects at the top, followed directly by the tailored advice.
2. **[projects.tex](file:///Users/mrudul/Desktop/JD_Parser/projects.tex) & [output.tex](file:///Users/mrudul/Desktop/JD_Parser/output.tex)**:
   - Formatted LaTeX block containing only the selected 3 projects (`\resumeSubHeadingListStart` to `\resumeSubHeadingListEnd`).
   - Ready to replace your projects section or `\input{projects.tex}`.
3. **[advice.txt](file:///Users/mrudul/Desktop/JD_Parser/advice.txt)**:
   - Match Score (1–100).
   - Projects vs Experience placement suggestion (`YES.` / `NO.`).
   - Irrelevant experience to remove.
   - Missing skills formatted for `\section{Technical Skills}`.
   - Tailored `\resumeItem{...}` additions for projects and work experience.

---

## Workflow: Updating Your Resume

1. **Run the parser** on your target job description.
2. **Review `<company_name>.txt` or [advice.txt](file:///Users/mrudul/Desktop/JD_Parser/advice.txt)**:
   - Check the match score and note if projects should be moved above experience.
   - Remove irrelevant buzzwords from your work experience bullets.
   - Copy missing skills from section `(3)` into the `\section{Technical Skills}` block of your resume.
   - Integrate recommended `\resumeItem` achievement lines from section `(4)`.
3. **Update Projects**:
   - Replace the projects section in [resume.tex](file:///Users/mrudul/Desktop/JD_Parser/resume.tex) with the content of [projects.tex](file:///Users/mrudul/Desktop/JD_Parser/projects.tex) (or include via `\input{projects.tex}`).
4. **Compile your LaTeX resume**:
   ```bash
   pdflatex resume.tex
   ```
   *(Or upload the updated `resume.tex` into Overleaf.)*

---

## File Structure

```text
JD_Parser/
├── AGENTS.md                  # Instructions for AI agents working in this workspace
├── parse_jd.py                # Standalone Python CLI script using Gemini API
├── resume.tex                 # Source LaTeX resume with all candidate projects
├── your_job_description.txt   # File to paste the target job description
├── projects.tex               # Output: Top 3 selected LaTeX project blocks
├── output.tex                 # Output: Synced copy of projects.tex
├── advice.txt                 # Output: Tailoring advice & action points
├── <Company>.txt              # Output: Combined project list + advice per company
└── README.md                  # Documentation and user guide
```

