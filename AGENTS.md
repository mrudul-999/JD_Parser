# Workspace Agent Rules: Job Description Parser

Whenever the user provides or pastes a new Job Description (JD) in the CLI or chat:

1. **Identify the Company Name**:
   - Extract the hiring company name from the JD text (e.g., `Google`, `Amazon`, `Meta`).
   - If not explicitly mentioned, infer a clean identifier or default to `Company`.
   - Sanitize the name into a valid filename: `<company_name>.txt` (e.g., `Google.txt`, `Amazon.txt`).

2. **Select Top 3 Matching Projects**:
   - Parse `resume.tex` and evaluate all projects against the JD requirements and tech stack.
   - Select exactly the top 3 most relevant projects.

3. **Generate Actionable Tailoring Advice**:
   - **Match Score**: Rate 1-100 and state the goal to hit 95%+.
   - **Projects vs Experience**: Start strictly with `YES.` or `NO.` followed by one punchy sentence.
   - **Irrelevant Work Experience**: Direct action bullet points on obsolete/unrelated tools or terms to remove or rephrase.
   - **Missing Technologies**: Group missing JD skills into LaTeX lines: `\textbf{Category}{: skill1, skill2} \\`.
   - **Tailoring Recommendations**: Forceful, copy-pasteable LaTeX `\resumeItem{\textbf{Action Verb} ...}` additions.

4. **Create `<company_name>.txt`**:
   - Create the file `<company_name>.txt` in the root workspace.
   - Place the **three matching projects** at the top (formatted with `\resumeSubHeadingListStart` ... `\resumeSubHeadingListEnd`).
   - Place the **tailored advice directly below those projects**.

5. **Sync Files**:
   - Also update `projects.tex` and `output.tex` with the selected projects.
   - Update `advice.txt` with the generated advice.
