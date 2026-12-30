# Job Hunt Agent

A small multi-agent Python app that reads a job posting and rewrites your resume for it, without inventing anything.

You give it a job posting and your current resume. Three AI agents work one after another and produce a tailored resume plus a list of gaps you still need to close.

## How it works

Built with [CrewAI](https://github.com/crewAIInc/crewAI). Each agent has one job and passes its output to the next:

1. **Researcher** reads the job posting and extracts the job title, must-have skills, nice-to-have skills, responsibilities and the keywords an applicant tracking system would look for.
2. **Matcher** compares your resume with that brief and lists strong matches, weak matches and real gaps, then suggests the three changes that would help most.
3. **Writer** rewrites the resume using only facts already in it, puts the most relevant experience first, and adds a "What I changed" section and a "Gaps to work on" section.

Splitting the work into three agents keeps each prompt short, and when the output is bad it is easy to see which agent caused it.

## Run it

You need Python 3.10 to 3.13 and an API key for a model provider (Claude or Gemini).

```bash
# 1. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows PowerShell
# source venv/bin/activate     # Mac / Linux

# 2. Install packages
pip install "crewai[anthropic]" python-dotenv
# For Gemini instead: pip install "crewai[google-genai]" python-dotenv
```

Create a `.env` file in the project folder (never commit it) with one key:

```
ANTHROPIC_API_KEY=your-key-here
# or, for Gemini:
# GEMINI_API_KEY=your-key-here
```

Add your two input files in the same folder:

- `job_posting.txt`: the full text of the job posting
- `resume.md`: your current resume as plain text

In `job_hunt_agent.py`, set the model on the `llm = LLM(...)` line to one your account can use (for example an `anthropic/...` or `gemini/...` model name), then run:

```bash
python job_hunt_agent.py
```

The result is saved to `tailored_resume.md`. It is overwritten on each run, so rename it if you want to keep it.

## Privacy

`.env`, `resume.md`, `tailored_resume.md` and `job_posting.txt` are listed in `.gitignore`, so your API key and personal details stay off GitHub.

## Limits

This is a first draft generator. Read every line of the output and make sure each bullet is true and sounds like you before you send it to anyone. Free model tiers can return busy (503) or rate limit (429) errors, so wait a few minutes and run it again.

## What I would improve next

- Read the job posting from a link instead of a text file
- Add a fourth agent that writes a short cover letter
- Ask the Matcher for a match score and skip the rewrite when it is too low
- Wrap it in a Streamlit app so the posting can be pasted into a text box
