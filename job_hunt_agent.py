"""
Job Hunt Agent
Reads a job posting and rewrites your resume for it.
3 agents: Researcher -> Matcher -> Writer
"""

from pathlib import Path

from crewai import LLM, Agent, Crew, Process, Task
from dotenv import load_dotenv

load_dotenv()  # reads ANTHROPIC_API_KEY from your .env file

# ---------- 1. The brain ----------
llm = LLM(model="gemini/gemini-3.5-flash-lite", max_tokens=8192)

# ---------- 2. Your inputs ----------
job_posting = Path("job_posting.txt").read_text(encoding="utf-8")
resume = Path("resume.md").read_text(encoding="utf-8")

# ---------- 3. The agents ----------
researcher = Agent(
    role="Job Posting Researcher",
    goal="Pull out what this employer actually wants from the job posting",
    backstory=(
        "You have screened thousands of applications as a technical recruiter. "
        "You can tell must-have skills from nice-to-haves, and you notice the "
        "exact keywords a posting repeats."
    ),
    llm=llm,
    verbose=True,
)

matcher = Agent(
    role="Resume Matcher",
    goal="Compare the candidate's resume against the job requirements, honestly",
    backstory=(
        "You are a career coach who never flatters. You show candidates where "
        "they already match, where the proof is weak, and where there is a real gap."
    ),
    llm=llm,
    verbose=True,
)

writer = Agent(
    role="Resume Writer",
    goal="Rewrite the resume for this job without inventing anything",
    backstory=(
        "You write clear, specific resumes for early-career tech roles. You only "
        "use facts that are already in the candidate's resume. You never add "
        "skills, tools, numbers or jobs the candidate did not list."
    ),
    llm=llm,
    verbose=True,
)

# ---------- 4. The tasks ----------
research_task = Task(
    description=(
        "Read this job posting and analyze it.\n\n"
        "JOB POSTING:\n{job_posting}"
    ),
    expected_output=(
        "A short brief with: the job title and seniority, 5 to 8 must-have "
        "skills, nice-to-have skills, the main responsibilities, and the exact "
        "keywords an applicant tracking system would look for."
    ),
    agent=researcher,
)

match_task = Task(
    description=(
        "Compare the resume below against the job brief from the Researcher.\n\n"
        "RESUME:\n{resume}"
    ),
    expected_output=(
        "Three lists: STRONG MATCHES (requirement and the resume line that proves "
        "it), WEAK MATCHES (experience exists but is worded badly or buried), and "
        "GAPS (requirements the resume cannot support). End with the 3 changes "
        "that would help most."
    ),
    agent=matcher,
    context=[research_task],
)

write_task = Task(
    description=(
        "Rewrite the resume for this job using the job brief and the match "
        "report. Reorder sections so the most relevant experience comes first. "
        "Rewrite bullets to use the posting's keywords where they are true. "
        "Do not invent experience, skills, employers, dates or numbers. If a gap "
        "cannot be covered honestly, leave it out of the resume.\n\n"
        "ORIGINAL RESUME:\n{resume}"
    ),
    expected_output=(
        "The full tailored resume in Markdown, followed by a section titled "
        "'What I changed' and a section titled 'Gaps to work on'."
    ),
    agent=writer,
    context=[research_task, match_task],
    output_file="tailored_resume.md",
)

# ---------- 5. The crew ----------
crew = Crew(
    agents=[researcher, matcher, writer],
    tasks=[research_task, match_task, write_task],
    process=Process.sequential,
    verbose=True,
)

if __name__ == "__main__":
    result = crew.kickoff(inputs={"job_posting": job_posting, "resume": resume})
    print("\nDone. Open tailored_resume.md to see your new resume.")