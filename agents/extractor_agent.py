from dotenv import load_dotenv
from crewai import Agent, Task

from tools.llm_factory import build_llm

load_dotenv()


def create_extractor_agent(model_provider: str = "ollama"):
    llm = build_llm(model_provider)

    agent = Agent(
        role="Requirements Extraction Specialist",
        goal="Extract structured software requirements",
        backstory="Expert in software requirement analysis",
        llm=llm,
        verbose=True
    )

    return agent


def extractor_task(agent, text_chunks: str):

    prompt = f"""
Analyze the following software requirement text and extract structured information.

Tasks:
1. Identify actors
2. Extract functional requirements
3. Extract non-functional requirements
4. Detect conflicts
5. Detect missing requirement categories

Requirement categories include:
Security, Performance, Scalability, Reliability, Availability,
Maintainability, Usability, Compliance, Backup, Monitoring.

Output JSON format:

{{
 "actors": [],
 "functional_requirements": [
   {{
     "id": "",
     "description": "",
     "priority": ""
   }}
 ],
 "non_functional_requirements": [
   {{
     "id": "",
     "category": "",
     "description": "",
     "priority": ""
   }}
 ],
 "conflicts": [],
 "missing_requirements": []
}}

Text:
{text_chunks}
"""

    task = Task(
        description=prompt,
        agent=agent,
        expected_output="Structured JSON containing extracted requirements"
    )

    return task