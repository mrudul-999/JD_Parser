# 🎯 Job Description Parser & Resume Tailor (`JD_Parser`)

> **Stop sending generic resumes.** Automatically tailor your LaTeX resume to any Job Description in seconds using Google Gemini AI — picking your 3 best matching projects and generating copy-pasteable LaTeX bullets to reach a **95%+ ATS match score**.

---

## 💡 What is this and why use it?

When applying to software engineering and tech roles, using the same generic resume leads to automatic rejections by Applicant Tracking Systems (ATS) and recruiters. But manually re-writing your resume for 20 different applications takes hours.

**`JD_Parser` automates this entire process:**
1. 📂 **Reads your master resume** (`resume.tex`) containing all your projects and experiences.
2. 🔍 **Scans the target Job Description** (from text or file).
3. 🤖 **Uses Gemini AI** to select your **top 3 most relevant projects**.
4. 📈 **Scores your current fit (1–100)** and generates an exact, copy-pasteable action plan to hit **95%+**.
5. ✂️ **Tells you what to remove** (irrelevant buzzwords and legacy tools).
6. 📝 **Generates copy-pasteable LaTeX snippets** for your technical skills and bullet points.

---

## 🔄 How It Works

```
   Target Job Description (JD)
              +
 Master Resume (`resume.tex`)
              │
              ▼
   ┌──────────────────────┐
   │  Gemini AI Analyzer  │  (Zero pip install — pure Python standard library)
   └──────────────────────┘
              │
    ┌─────────┴───────────────────────┐
    ▼                                 ▼
📁 Matched Projects             📋 Tailoring Advice
(`projects.tex` / `output.tex`) (`advice.txt`)
- Top 3 projects selected       - Match Score (e.g. 74/100 ➔ 95%+)
- Pre-formatted in LaTeX        - Projects vs Experience placement
- Ready to drop into resume     - Outdated skills to remove
                                - Missing keywords as LaTeX lines
                                - High-impact achievement bullets
                                      │
                                      ▼
                        📂 `<Company_Name>.txt`
                        All-in-one dossier for that job!
```

---

## ⚡ Quickstart (Get Running in 2 Minutes)

### 1. Prerequisites
- **Python 3.8+** (no extra packages needed; uses only Python built-in modules!)
- A free **Gemini API Key** from [Google AI Studio](https://aistudio.google.com/)

### 2. Set Up Your API Key
In the project folder, create a `.env` file:
```bash
echo "GEMINI_API_KEY=your_actual_api_key_here" > .env
```
*(Or run `export GEMINI_API_KEY="your_actual_api_key_here"` in your terminal).*

### 3. Run It!
Paste the job description into `your_job_description.txt`, then run:
```bash
python3 parse_jd.py --file your_job_description.txt
```

That's it! Check your generated `<Company>.txt` or `advice.txt`.

---

## 📖 Two Ways to Use

### Method 1: Interactive Chat / Agent Mode (Easiest)
If you are using Antigravity, Cursor, or an AI coding assistant:
1. Simply copy the job description from LinkedIn/Indeed.
2. Paste it directly into the chat prompt.
3. The workspace agent follows [`AGENTS.md`](AGENTS.md) and automatically:
   - Detects the company name.
   - Evaluates your projects from `resume.tex`.
   - Generates the tailored advice and writes `<Company>.txt` and `projects.tex` directly into your workspace.

### Method 2: Python Command Line (`parse_jd.py`)
Run directly in your terminal with flexible options:

```bash
# Option A: From a text file (recommended)
python3 parse_jd.py --file your_job_description.txt

# Option B: Interactive paste mode (paste text, then press Ctrl+D on Mac/Linux or Ctrl+Z on Windows)
python3 parse_jd.py

# Option C: Pass JD directly as a command-line string
python3 parse_jd.py --jd "Backend Engineer needed with Go, Docker, Kubernetes..."

# Option D: Specify custom company name or limit projects
python3 parse_jd.py --file your_job_description.txt --company "Spotify" --limit 3
```

#### CLI Reference Options:
| Flag | Short | Description | Default |
| :--- | :--- | :--- | :--- |
| `--file` | `-f` | Path to a text file containing the job description | `None` |
| `--jd` | `-j` | Direct text string of the job description | `None` |
| `--company`| `-c` | Override the company name (names the output file) | Auto-detected from JD |
| `--limit` | `-l` | Number of matching projects to pick | `3` |
| `--resume` | `-r` | Path to your source LaTeX resume | `resume.tex` |
| `--output` | `-o` | Destination path for selected projects | `projects.tex` |
| `--advice` | `-a` | Destination path for tailoring report | `advice.txt` |

---

## 📄 Understanding the Files

### Input Files (What You Provide)
- **`resume.tex`**: Your master LaTeX resume. Keep **all** your side projects in the `\section{Projects}` block using `\resumeProjectHeading`. The script reads this pool and picks the top 3 best ones for each job.
- **`your_job_description.txt`**: A handy scratchpad where you can paste the job description you're applying for.

### Output Files (What the Tool Creates)
1. **`<Company_Name>.txt`** (e.g., `Google.txt`, `Spotify.txt`):
   The primary file you will look at. Contains the top 3 formatted LaTeX projects at the top, followed immediately by the tailoring report.
2. **`projects.tex` / `output.tex`**:
   The 3 chosen projects formatted cleanly between `\resumeSubHeadingListStart` and `\resumeSubHeadingListEnd`.
3. **`advice.txt`**:
   The full tailoring diagnosis with 4 actionable recommendations.

---

## 🔍 Example: What the Advice Output Looks Like

Here is an actual snippet of what the tool generates in `advice.txt`:

```text
=============================================================================
 Resume Tailoring Advice & Analysis
=============================================================================

Match Score: 72/100
Goal: Bring the match score to 95%+

1) Should projects go above job experience?
------------------------------------------
YES. Put Projects above Experience to immediately highlight your Kubernetes and Go microservices for this cloud infrastructure role.

2) What part of work experience is irrelevant for this job description?
----------------------------------------------------------------------
- Remove legacy PHP and jQuery maintenance references.
- Remove outdated Jenkins XML pipeline bullet points.

3) Extra technologies/skills missing that you can add later:
-----------------------------------------------------------
\textbf{Cloud & DevOps}{: Terraform, AWS EKS, Prometheus, Grafana} \\
\textbf{Messaging}{: Apache Kafka, RabbitMQ} \\

4) Tailoring Recommendations (Forceful Additions to hit 95%+ Match):
---------------------------------------------------------------------
% --- Add to Projects ---
\resumeItem{\textbf{Architected} an event-driven telemetry pipeline using \textbf{Kafka} and \textbf{Go}, achieving <10ms latency under high load.}
\resumeItem{\textbf{Provisioned} reproducible multi-region clusters using \textbf{Terraform} and \textbf{AWS EKS}, cutting deploy times by 40\%.}
```

---

## 🛠️ Step-by-Step Workflow to Apply for a Job

1. **Find a Job Post**: Copy the job description text from LinkedIn, Indeed, etc.
2. **Run the Tool**:
   ```bash
   python3 parse_jd.py --file your_job_description.txt
   ```
3. **Open `<Company_Name>.txt`**:
   - Check the **Match Score** and note whether to move Projects above Experience.
   - Delete the irrelevant bullet points highlighted in Section (2).
   - Copy the missing skills from Section (3) into `\section{Technical Skills}` in `resume.tex`.
   - Copy the recommended `\resumeItem` achievement bullets from Section (4) into your project or work history.
   - Replace the projects in `resume.tex` with the top 3 selected in `projects.tex`.
4. **Compile Your Resume**:
   ```bash
   pdflatex resume.tex
   ```
   *(Or copy the updated text into [Overleaf](https://www.overleaf.com/) to download your PDF).*
5. **Submit with confidence!** 🎉

---

## ❓ Frequently Asked Questions (FAQ)

<details>
<summary><b>1. Do I need to install packages with pip?</b></summary>
No! <code>parse_jd.py</code> is written using only standard Python libraries (<code>urllib</code>, <code>json</code>, <code>argparse</code>, <code>re</code>). It runs out of the box on macOS, Linux, and Windows with any Python 3.8+ installation.
</details>

<details>
<summary><b>2. Where do I get a Gemini API key?</b></summary>
You can get a free API key in seconds from <a href="https://aistudio.google.com/">Google AI Studio</a>. Click "Get API key", copy it, and paste it into your <code>.env</code> file.
</details>

<details>
<summary><b>3. Will my personal information or API key be leaked?</b></summary>
No. The repository includes a <code>.gitignore</code> file that strictly ignores <code>.env</code>, so your API keys will never be committed to Git. The script only communicates directly with the official Google Gemini API endpoint over HTTPS.
</details>

<details>
<summary><b>4. What format must resume.tex have?</b></summary>
The parser looks for a standard LaTeX resume layout with <code>\section{Projects}</code> containing <code>\resumeProjectHeading</code> items (the popular Jake's Resume / Overleaf template style).
</details>

---

## 📂 Project Structure

```text
JD_Parser/
├── AGENTS.md                  # Autonomous agent rules for AI workspace chats
├── parse_jd.py                # Core Python CLI script (Gemini API powered)
├── resume.tex                 # Your master LaTeX resume (all your projects pool)
├── your_job_description.txt   # Scratchpad to paste incoming job descriptions
├── projects.tex               # Output: Top 3 selected projects (LaTeX)
├── output.tex                 # Output: Synced copy of projects.tex
├── advice.txt                 # Output: Detailed resume tailoring action plan
├── <Company_Name>.txt         # Output: Combined project list + tailoring report
├── .gitignore                 # Prevents pushing .env and cached files
└── README.md                  # You are here!
```

---

## 🤝 Contributing & Feedback

Have ideas to make this tool even better? Contributions, issue reports, and feature suggestions are always welcome!
Feel free to open an issue or submit a pull request.
