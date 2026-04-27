from dotenv import load_dotenv
from crewai import Agent, Task

from tools.llm_factory import build_llm

load_dotenv()


def create_decision_agent(model_provider: str = "ollama"):
    llm = build_llm(model_provider)
    
    agent = Agent(
        role="Software Architecture Decision Expert",
        goal="Recommend architecture and project plan based on requirements",
        backstory=(
            "You are a senior software architect who chooses technology stacks, "
            "system architecture, and development plans based on project constraints."
        ),
        llm=llm,
        verbose=True
    )

    return agent


def decision_task(agent, summarized_output, company_profile):

    prompt = f"""
You are given cleaned software requirements and a company profile.

Use rule-based reasoning and engineering judgement to recommend:

1. System architecture
2. Technology stack
3. Cloud provider
4. Deployment strategy
5. Project management plan
6. Scrum sprint structure
7. Story point estimates

CRITICAL:
- Preserve and pass through the requirements content from input:
  - clean_requirements
  - use_cases
  - acceptance_criteria
- Your output MUST include those keys unchanged or improved, plus architecture and project management.

Return JSON format:

{{
 "clean_requirements": [],
 "use_cases": [],
 "acceptance_criteria": [],
 "architecture": {{
   "system_architecture": "",
   "backend_framework": "",
   "frontend_framework": "",
   "database": "",
   "cache": "",
   "cloud_provider": "",
   "deployment": ""
 }},
 "project_management": {{
   "methodology": "",
   "sprint_duration": "",
   "number_of_sprints": "",
   "team_structure": {{}},
   "story_points": [
     {{
       "task": "",
       "points": 0
     }}
   ]
 }}
}}

Requirements:
{summarized_output}

Company Profile:
{company_profile}
"""

    task = Task(
        description=prompt,
        agent=agent,
        expected_output="Architecture and project plan JSON"
    )

    return task