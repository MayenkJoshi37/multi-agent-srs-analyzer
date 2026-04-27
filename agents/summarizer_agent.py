from dotenv import load_dotenv
from crewai import Agent, Task

from tools.llm_factory import build_llm

load_dotenv()


def create_summarizer_agent(model_provider: str = "ollama"):
    llm = build_llm(model_provider)

    agent = Agent(
        role="Requirements Clarification Expert",
        goal="Transform raw requirements into a clean IEEE 830 SRS",
        backstory=(
            "You are a senior software engineer responsible for refining "
            "ambiguous requirements and converting them into precise SRS "
            "documentation."
        ),
        llm=llm,
        verbose=True
    )

    return agent


def summarizer_task(agent, extractor_output):

    prompt = f"""
You are given extracted requirements in JSON format.

Your tasks:

1. Remove duplicate requirements
2. Clarify vague statements
3. Split complex requirements
4. Resolve conflicts
5. Convert requirements into IEEE 830 style
6. Generate use cases
7. Define acceptance criteria

Return structured JSON format:

{{
 "clean_requirements": [],
 "use_cases": [
  {{
    "id": "",
    "name": "",
    "actor": "",
    "steps": []
  }}
 ],
 "acceptance_criteria": []
}}

Input JSON:
{extractor_output}
"""

    task = Task(
        description=prompt,
        agent=agent,
        expected_output="Cleaned SRS JSON"
    )

    return task