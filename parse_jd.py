#!/usr/bin/env python3
import os
import sys
import json
import argparse
import urllib.request
import urllib.error
import re
import time

# Constants
API_KEY_ENV = "GEMINI_API_KEY"

def get_api_key():
    """Retrieves the Gemini API key from environment variables or a local .env file."""
    # Check environment variable
    key = os.environ.get(API_KEY_ENV)
    if key and key.strip():
        return key.strip()
        
    # Check workspace .env file
    if os.path.exists(".env"):
        try:
            with open(".env", "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("GEMINI_API_KEY="):
                        val = line.split("=", 1)[1].strip().strip('"').strip("'")
                        if val:
                            return val
        except Exception:
            pass
            
    return None

def parse_resume_projects(content):
    """Parses the text content of resume.tex to extract project blocks."""
    # Locate Projects section
    start_sec = content.find(r"\section{Projects}")
    if start_sec == -1:
        start_sec = content.find(r"\section{PROJECTS}")
        
    if start_sec == -1:
        print("Error: Could not find Projects section (e.g. \\section{Projects}) in resume.", file=sys.stderr)
        sys.exit(1)
        
    # Locate the start of the list within this section
    start_list = content.find(r"\resumeSubHeadingListStart", start_sec)
    if start_list == -1:
        start_list = content.find(r"\begin{itemize}", start_sec)
        
    if start_list == -1:
        print("Error: Could not find start of projects list (\\resumeSubHeadingListStart) in resume.", file=sys.stderr)
        sys.exit(1)
        
    # Locate the end of the projects list
    end_list = content.find(r"\resumeSubHeadingListEnd", start_list)
    if end_list == -1:
        end_list = content.find(r"\end{itemize}", start_list)
        
    if end_list == -1:
        print("Error: Could not find end of projects list (\\resumeSubHeadingListEnd) in resume.", file=sys.stderr)
        sys.exit(1)
        
    projects_block = content[start_list:end_list]
    parts = projects_block.split(r"\resumeProjectHeading")
    
    project_blocks = []
    for part in parts[1:]:
        block = r"\resumeProjectHeading" + part
        block_clean = block.strip()
        if block_clean:
            project_blocks.append(block_clean)
            
    return project_blocks

def get_project_title(latex_block):
    """Helper to extract a clean project title from a LaTeX block."""
    match = re.search(r'\\textbf{([^{}]+)}', latex_block)
    if match:
        title = match.group(1)
        title = title.replace(r'\&', '&').replace(r'\_', '_')
        return title.strip()
    return "Unknown Project"

def robust_latex_json_loads(s):
    """Safely decodes JSON that may contain raw LaTeX backslashes."""
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        pass

    out = []
    in_string = False
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '"' and (i == 0 or s[i-1] != '\\'):
            in_string = not in_string
            out.append(c)
            i += 1
            continue
            
        if in_string and c == '\\':
            rem = s[i+1:]
            if rem.startswith('"') or rem.startswith('\\') or rem.startswith('/'):
                out.append(c)
                out.append(s[i+1])
                i += 2
                continue
            if any(rem.startswith(cmd) for cmd in ["resumeItem", "textbf", "textit", "emph", "section", "begin", "end", "item"]):
                out.append('\\\\')
                i += 1
                continue
            if len(rem) > 0 and rem[0] in "bfnrt":
                if len(rem) > 1 and rem[1].isalpha():
                    out.append('\\\\')
                    i += 1
                    continue
                else:
                    out.append(c)
                    out.append(rem[0])
                    i += 2
                    continue
            elif len(rem) > 0 and rem[0] == "u" and len(rem) >= 5 and all(x in "0123456789abcdefABCDEF" for x in rem[1:5]):
                out.append(c)
                out.append(rem[:5])
                i += 6
                continue
            else:
                out.append('\\\\')
                i += 1
                continue
                
        out.append(c)
        i += 1
        
    return json.loads("".join(out))

def format_advice_above_exp(raw):
    """Formats advice on projects vs experience to be direct and concise."""
    if isinstance(raw, list):
        raw = " ".join(str(x) for x in raw)
    raw = raw.strip()
    sentences = re.split(r'(?<=[.!?])\s+', raw)
    if sentences:
        first_part = sentences[0]
        if first_part.strip().upper() in ["YES.", "NO.", "YES", "NO"] and len(sentences) > 1:
            return f"{first_part.strip()} {sentences[1].strip()}"
        return first_part.strip()
    return raw

def format_advice_irrelevant(raw):
    """Formats irrelevant experience advice into clear, action-oriented bullet points."""
    lines = raw if isinstance(raw, list) else (raw.split("\n") if isinstance(raw, str) else [])
    cleaned = []
    for line in lines:
        line = str(line).strip()
        if not line:
            continue
        if any(intro in line.lower() for intro in ["specific terms to remove", "consider rephrasing", "almost all of your current", "your work experience is"]):
            if ":" in line and not line.endswith(":"):
                line = line.split(":", 1)[1].strip()
            else:
                continue
        item = re.sub(r"^[-*•\d.]+\s*", "", line).strip()
        if item:
            cleaned.append(f"- {item}")
    return "\n".join(cleaned) if cleaned else "- Remove irrelevant backend technologies and enterprise tools not mentioned in the JD."

def format_advice_missing_skills(raw):
    """Formats extra skills into LaTeX lines like \textbf{Category}{: skills} \\."""
    lines = raw if isinstance(raw, list) else (raw.split("\n") if isinstance(raw, str) else [])
    cleaned = []
    for line in lines:
        line = str(line).strip()
        if not line:
            continue
        line = re.sub(r"^[-*•\d.]+\s*", "", line).strip()
        
        # Already LaTeX \textbf{...}{: ...}
        if re.search(r'\\textbf\{[^}]+\}\{\s*:\s*[^}]*\}', line):
            line = line.rstrip(r'\\').strip() + r" \\"
            cleaned.append(line)
        # In form {Category}{: Skills}
        elif re.match(r'\{([^}]+)\}\{\s*:\s*([^}]+)\}', line):
            m = re.match(r'\{([^}]+)\}\{\s*:\s*([^}]+)\}', line)
            cleaned.append(f"\\textbf{{{m.group(1).strip()}}}{{: {m.group(2).strip()}}} \\\\")
        # In form Category: Skills
        elif ":" in line:
            parts = line.split(":", 1)
            cat = parts[0].replace("**", "").replace(r"\textbf", "").replace("{", "").replace("}", "").strip()
            skills = parts[1].replace(r"\\", "").strip()
            cleaned.append(f"\\textbf{{{cat}}}{{: {skills}}} \\\\")
        else:
            if not any(stop in line.lower() for stop in ["recommendation", "based on", "here are", "these are", "note:"]):
                cleaned.append(f"\\textbf{{{line}}}{{: }} \\\\")
                
    return "\n".join(cleaned)

def format_advice_tailoring(raw):
    """Formats tailoring recommendations into LaTeX \resumeItem{} bullets."""
    lines = raw if isinstance(raw, list) else (raw.split("\n") if isinstance(raw, str) else [])
    cleaned = []
    for line in lines:
        line = str(line).strip()
        if not line:
            continue
        if line.startswith("%"):
            cleaned.append(line)
            continue
            
        h_line = line.strip("*# \t:").strip()
        if any(h_line.lower().startswith(prefix) for prefix in ["for project", "to project", "for work", "to work", "for experience", "to experience", "add to"]):
            cleaned.append(f"\n% --- {h_line} ---")
            continue
            
        item_text = re.sub(r"^[-*•\d.]+\s*", "", line).strip()
        if item_text.startswith(r"\resumeItem{"):
            if not item_text.endswith("}"):
                item_text += "}"
            cleaned.append(item_text)
        else:
            item_text = re.sub(r'\*\*([^*]+)\*\*', r'\\textbf{\1}', item_text)
            item_text = re.sub(r'(?<!\\)%', r'\\%', item_text)
            cleaned.append(f"\\resumeItem{{{item_text}}}")
            
    return "\n".join(cleaned)

def call_gemini_api(api_key, jd, projects, full_resume_text, limit=3):
    """Calls Gemini API to match projects and analyze resume tailoring with automatic model fallback."""
    models = [
        "gemini-2.5-flash",
        "gemini-3.5-flash",
        "gemini-2.5-flash-lite",
        "gemini-flash-lite-latest"
    ]
    
    prompt = (
        "You are an expert recruiter and resume optimizing assistant.\n"
        "Analyze the following Job Description, the list of resume projects (written in LaTeX format), "
        "and the full resume text.\n\n"
        "Your task is to:\n"
        "1. Select the top matching projects (rank them by relevance, most relevant first).\n"
        f"2. You MUST select EXACTLY {limit} projects (or all projects if there are fewer than {limit} total projects available).\n"
        "3. Provide a brief, professional justification (1-2 sentences) explaining how each project matches the job's tech stack or domain.\n"
        "4. Provide DIRECT, ACTION-ORIENTED resume advice without lengthy explanations:\n"
        "   - Match Score: Rate how well the candidate's resume matches the Job Description on a scale of 1 to 100.\n"
        "   - Question 1 (Projects vs Experience): Start strictly with 'YES.' or 'NO.' followed by exactly ONE concise, punchy sentence of what to do (e.g., 'YES. Put Projects above Experience to immediately highlight React and TypeScript for this frontend role.'). NO explanations, NO essays.\n"
        "   - Question 2 (Irrelevant Work Experience): Provide direct, concise action bullet points telling the candidate exactly what to remove or rephrase (e.g., specific buzzwords, obsolete tools, or irrelevant enterprise systems to cut). Do NOT explain why; just tell them what to cut or simplify.\n"
        "   - Question 3 (Extra Skills / Missing Technologies): Output strictly LaTeX lines in the format:\n"
        "     \\textbf{Category}{: skill1, skill2, skill3} \\\\\n"
        "     Group missing skills from the JD into categories (e.g., Languages, Frameworks, Developer Tools, Databases). Output ONLY these LaTeX lines without ANY explanation or commentary so they can be copied directly into \\section{Technical Skills}.\n"
        "   - Question 4 (Tailoring Recommendations): Generate forceful, copy-pasteable bullet points to boost the match score to 95%+. Every single bullet point MUST be formatted strictly as a LaTeX item:\n"
        "     \\resumeItem{\\textbf{Action Verb} with realistic achievements, metrics, and technologies from the JD.}\n"
        "     Organize them with LaTeX comments (e.g., '% --- Add to Projects ---' and '% --- Add to Professional Experience ---'). Strictly NO plain text or markdown bullets.\n"
        "5. Extract or identify the company name from the Job Description. If clearly identifiable, return its clean name (e.g., 'Google', 'Meta', 'Amazon', 'HybridGrid'). If not mentioned, return 'Company'.\n\n"
        "CRITICAL JSON FORMATTING REQUIREMENT:\n"
        "Because your response is parsed as JSON, all LaTeX backslashes MUST be double-escaped: use '\\\\resumeItem{\\\\textbf{...}}' and '\\\\textbf{Category}{: ...} \\\\\\\\'.\n"
        "Each field should be a list of strings (one entry per bullet/line) to prevent raw newlines in JSON.\n\n"
        "Your response MUST be a JSON object matching this schema:\n"
        "{\n"
        "  \"company_name\": \"Company Name string\",\n"
        "  \"selected_indices\": [integer, ...],\n"
        "  \"explanations\": {\n"
        "    \"<index>\": \"explanation text\",\n"
        "    ...\n"
        "  },\n"
        "  \"match_score\": integer,\n"
        "  \"advice_projects_above_experience\": [\"YES/NO line\"],\n"
        "  \"advice_irrelevant_work_experience\": [\"- bullet 1\", \"- bullet 2\", ...],\n"
        "  \"advice_missing_technologies\": [\"\\\\textbf{Category}{: skill1, skill2} \\\\\\\\\", ...],\n"
        "  \"advice_tailoring_bullet_points\": [\"% --- Section ---\", \"\\\\resumeItem{\\\\textbf{...}}\", ...]\n"
        "}\n\n"
        f"--- JOB DESCRIPTION ---\n{jd}\n\n"
        "--- RESUME PROJECTS ---\n"
    )
    
    for i, proj in enumerate(projects):
        prompt += f"Project {i}:\n{proj}\n\n"
        
    prompt += f"--- FULL RESUME TEXT ---\n{full_resume_text}\n"
    
    payload = {
        "contents": [{
            "parts": [{
                "text": prompt
            }]
        }],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.1
        }
    }
    
    headers = {"Content-Type": "application/json"}
    
    last_error = None
    for model_idx, model in enumerate(models):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        max_retries = 2
        backoff_factor = 2
        
        for attempt in range(max_retries + 1):
            try:
                print(f"Connecting to Gemini ({model})...")
                req = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers=headers,
                    method="POST"
                )
                with urllib.request.urlopen(req, timeout=60) as response:
                    result = json.loads(response.read().decode("utf-8"))
                    text = result["candidates"][0]["content"]["parts"][0]["text"]
                    return robust_latex_json_loads(text)
            except urllib.error.HTTPError as e:
                last_error = e
                # Check for quota exhausted or rate limit
                if e.code == 429:
                    error_body = e.read().decode("utf-8", errors="ignore")
                    if "RESOURCE_EXHAUSTED" in error_body or "Quota exceeded" in error_body:
                        print(f"Model '{model}' quota exhausted. Switching to fallback model...", file=sys.stderr)
                        break  # Fall back immediately to next model in list
                    elif attempt < max_retries:
                        sleep_time = backoff_factor ** attempt
                        print(f"Model '{model}' rate limited (429). Retrying in {sleep_time}s... (Attempt {attempt + 1}/{max_retries})", file=sys.stderr)
                        time.sleep(sleep_time)
                        continue
                    else:
                        break
                elif e.code in (503, 500) and attempt < max_retries:
                    sleep_time = backoff_factor ** attempt
                    time.sleep(sleep_time)
                    continue
                elif e.code in (404, 503, 500):
                    # Model not available or temporary outage, try next model
                    print(f"Model '{model}' returned HTTP {e.code}. Trying fallback model...", file=sys.stderr)
                    break
                else:
                    print(f"API HTTP Error ({e.code}): {e.read().decode('utf-8')}", file=sys.stderr)
                    sys.exit(1)
            except Exception as e:
                last_error = e
                print(f"Error querying model '{model}': {e}", file=sys.stderr)
                break
                
    print(f"API Error: All fallback models exhausted. Last error: {last_error}", file=sys.stderr)
    sys.exit(1)

def get_job_description_interactive():
    """Reads Job Description from standard input interactively."""
    print("=" * 70)
    print("Please enter/paste the Job Description below.")
    print("When done, press Ctrl+D (Unix) or Ctrl+Z (Windows) followed by Enter to process:")
    print("=" * 70)
    try:
        lines = []
        while True:
            line = sys.stdin.readline()
            if not line:
                break
            lines.append(line)
        jd = "".join(lines).strip()
        if not jd:
            print("Error: Job Description cannot be empty.", file=sys.stderr)
            sys.exit(1)
        return jd
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(
        description="Tailor resume projects and generate resume advice based on a Job Description."
    )
    parser.add_argument(
        "--jd", "-j",
        help="Job Description text string directly."
    )
    parser.add_argument(
        "--file", "-f",
        help="Path to a text file containing the Job Description."
    )
    parser.add_argument(
        "--resume", "-r",
        default="resume.tex",
        help="Path to the source LaTeX resume file (default: resume.tex)."
    )
    parser.add_argument(
        "--output", "-o",
        default="projects.tex",
        help="Path to save the matched projects LaTeX file (default: projects.tex)."
    )
    parser.add_argument(
        "--advice", "-a",
        default="advice.txt",
        help="Path to save the resume advice text file (default: advice.txt)."
    )
    parser.add_argument(
        "--limit", "-l",
        type=int,
        default=3,
        help="Number of matching projects to return (default: 3)."
    )
    parser.add_argument(
        "--company", "-c",
        help="Company name for the job posting (used to create <company_name>.txt). If omitted, inferred automatically from the JD."
    )
    
    args = parser.parse_args()
    
    # 1. Retrieve the Job Description
    jd = ""
    if args.jd:
        jd = args.jd.strip()
    elif args.file:
        if not os.path.exists(args.file):
            print(f"Error: Job Description file '{args.file}' not found.", file=sys.stderr)
            sys.exit(1)
        with open(args.file, "r", encoding="utf-8") as f:
            jd = f.read().strip()
    else:
        # Prompt interactively if not provided
        jd = get_job_description_interactive()
        
    # 2. Read full resume content and parse projects
    print(f"\nReading resume from '{args.resume}'...")
    if not os.path.exists(args.resume):
        print(f"Error: Resume file '{args.resume}' not found.", file=sys.stderr)
        sys.exit(1)
        
    with open(args.resume, "r", encoding="utf-8") as f:
        full_resume_text = f.read()
        
    projects = parse_resume_projects(full_resume_text)
    print(f"Found {len(projects)} total projects in resume.")
    
    # 3. Retrieve API key
    api_key = get_api_key()
    if not api_key:
        print("Error: Gemini API key not found. Please set GEMINI_API_KEY environment variable.", file=sys.stderr)
        sys.exit(1)
        
    # 4. Call API to match projects and generate advice
    print("Analyzing job description and generating recommendations using Gemini...")
    result = call_gemini_api(api_key, jd, projects, full_resume_text, limit=args.limit)
    
    selected_indices = result.get("selected_indices", [])
    if len(selected_indices) > args.limit:
        selected_indices = selected_indices[:args.limit]
        
    explanations = result.get("explanations", {})
    
    if not selected_indices:
        print("Warning: API returned no matching projects.", file=sys.stderr)
        sys.exit(1)
        
    print("\n" + "=" * 50)
    print(f" SELECTED PROJECTS (Top {len(selected_indices)} Matches)")
    print("=" * 50)
    
    selected_blocks = []
    for idx in selected_indices:
        # Ensure index is valid
        try:
            idx_int = int(idx)
        except ValueError:
            continue
            
        if 0 <= idx_int < len(projects):
            proj_block = projects[idx_int]
            selected_blocks.append(proj_block)
            proj_title = get_project_title(proj_block)
            explanation = explanations.get(str(idx), explanations.get(idx_int, "No explanation provided."))
            print(f"\n* {proj_title}")
            print(f"  Justification: {explanation}")
            
    # 5. Write selected projects to output file
    print(f"\nWriting matched projects to '{args.output}'...")
    output_content = (
        "% =============================================================================\n"
        f"% Tailored Resume Projects - Generated for matching Job Description\n"
        "% Generated automatically by parse_jd.py\n"
        "% =============================================================================\n\n"
        "\\resumeSubHeadingListStart\n\n"
    )
    
    for block in selected_blocks:
        output_content += block + "\n\n"
        
    output_content += "\\resumeSubHeadingListEnd\n"
    
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(output_content)
    print(f"Success! Projects saved to '{args.output}'.")
    
    # Also sync to output.tex / projects.tex so both stay updated
    secondary_file = "output.tex" if args.output == "projects.tex" else "projects.tex"
    try:
        with open(secondary_file, "w", encoding="utf-8") as f:
            f.write(output_content)
        print(f"Also synced matched projects to '{secondary_file}'.")
    except Exception:
        pass
        
    # 6. Format and write advice to text file
    print(f"Writing tailored resume advice to '{args.advice}'...")
    
    advice_above_exp = format_advice_above_exp(result.get('advice_projects_above_experience', 'No analysis available.'))
    advice_irrelevant = format_advice_irrelevant(result.get('advice_irrelevant_work_experience', []))
    advice_missing = format_advice_missing_skills(result.get('advice_missing_technologies', []))
    advice_tailoring = format_advice_tailoring(result.get('advice_tailoring_bullet_points', []))
    match_score = result.get('match_score', 'N/A')
    
    advice_content = (
        "=============================================================================\n"
        " Resume Tailoring Advice & Analysis\n"
        "=============================================================================\n\n"
        f"Match Score: {match_score}/100\n"
        "Goal: Bring the match score to 95%+\n\n"
        "1) Should projects go above job experience?\n"
        "------------------------------------------\n"
        f"{advice_above_exp.strip()}\n\n"
        "2) What part of work experience is irrelevant for this job description?\n"
        "----------------------------------------------------------------------\n"
        f"{advice_irrelevant.strip()}\n\n"
        "3) Extra technologies/skills missing that you can add later:\n"
        "-----------------------------------------------------------\n"
        f"{advice_missing.strip()}\n\n"
        "4) Tailoring Recommendations (Forceful Additions to hit 95%+ Match):\n"
        "---------------------------------------------------------------------\n"
        f"{advice_tailoring.strip()}\n"
    )
    
    with open(args.advice, "w", encoding="utf-8") as f:
        f.write(advice_content)
        
    print(f"Success! Advice saved to '{args.advice}'.")

    # 7. Write matched projects + advice to <company_name>.txt
    raw_company = (args.company or result.get("company_name", "")).strip()
    if not raw_company or raw_company.lower() in ["company", "unknown", "n/a", "none"]:
        # If not detected from prompt/arg, fallback to a clean default
        company_name = "Company"
    else:
        company_name = raw_company

    # Sanitize for safe filename
    company_slug = re.sub(r'[^\w\s-]', '', company_name).strip()
    company_slug = re.sub(r'[-\s]+', '_', company_slug)
    if not company_slug:
        company_slug = "Company"
    company_filename = f"{company_slug}.txt"

    company_content = (
        f"% =============================================================================\n"
        f"% Resume Projects & Tailoring Advice for: {company_name}\n"
        f"% Generated automatically by parse_jd.py\n"
        f"% =============================================================================\n\n"
        f"{output_content}\n\n"
        f"{advice_content}\n"
    )

    with open(company_filename, "w", encoding="utf-8") as f:
        f.write(company_content)
    print(f"Success! Created '{company_filename}' with top {len(selected_blocks)} projects and tailored advice.\n")

if __name__ == "__main__":
    main()

