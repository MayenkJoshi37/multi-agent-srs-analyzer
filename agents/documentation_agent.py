from dotenv import load_dotenv
from crewai import Agent, Task

from tools.llm_factory import build_llm

load_dotenv()


def create_documentation_agent(model_provider: str = "ollama"):
    llm = build_llm(model_provider)

    agent = Agent(
        role="Technical Documentation Specialist",
        goal="Generate clear software project documentation from structured analysis",
        backstory=(
            "You are an expert technical writer who converts engineering analysis "
            "into clear documentation suitable for developers and stakeholders."
        ),
        llm=llm,
        verbose=True
    )

    return agent


def documentation_task(agent, decision_output):
    
    prompt = f"""
Create a HIGH-QUALITY, PROFESSIONAL software engineering report in Markdown.

GOAL:
The output should look like a real industry SRS / technical report — clean, structured, readable, and well-formatted.

STRICT RULES:
- Output ONLY Markdown (no code fences, no extra text).
- Use proper hierarchy:
  - `##` for main sections
  - `###` for subsections
- Use clean spacing (blank line between sections and lists).
- Use bullet points (`- `) and numbered lists (`1. `) properly.
- Use **bold** only for key terms and important terms inside content.
- Avoid repetition and avoid generic filler text.
- Make content slightly detailed and explanatory (not just one-line points).
- Group related items logically (do NOT dump flat lists).
- Maintain consistent formatting across sections.

IMPORTANT:
- You MUST strictly use the data provided in the input JSON.
- Do NOT skip sections.
- Do NOT leave sections empty.
- If something is missing → explicitly mention it under “Missing Requirements”.
- You MUST extract and use `project_management.story_points` correctly.

You MUST include these sections in this exact order:

## Project Overview
## Functional Requirements
## Non-Functional Requirements
## Use Cases
## Architecture Decisions
## Technology Stack
## Project Management Plan
## Sprint Plan
## Risks and Missing Requirements
## Story Points

-----------------------------
SECTION GUIDELINES
-----------------------------

## Project Overview
- 1-2 well-written paragraphs explaining system purpose and value

### Scope
- Clearly define system boundaries

### Stakeholders / Actors
- List all relevant actors clearly

### Assumptions
- Mention realistic assumptions

---

## Functional Requirements

### User Features
### Admin Features (if applicable)

Format:
- **FR-1:** Description (Priority: High)
  - Supporting detail / behavior
  - Acceptance hint (if useful)

---

## Non-Functional Requirements

Group by category:

### Performance
### Security
### Usability
### Reliability
### Scalability
### Others (if needed)

Each requirement should be clear and measurable where possible.

---

## Use Cases

Each use case MUST follow:

### UC-<n>: Name

- **Actor:**  
- **Preconditions:**  
- **Main Flow:**  
  1. Step 1  
  2. Step 2  
- **Postconditions:**  

---

## Architecture Decisions

Use subsections:

### System Architecture  
### Backend  
### Frontend  
### Database  
### Cache  
### Deployment  

Each should include:
- Selected option
- Short justification (1 line max)

---

## Technology Stack

Group cleanly:

- **Frontend:**  
- **Backend:**  
- **Database:**  
- **Cache:**  
- **Cloud:**  
- **Deployment:**  

---

## Project Management Plan

### Methodology  
### Team Structure  
### Ceremonies  
### Deliverables  

---

## Sprint Plan

- **Sprint 1:** ...
- **Sprint 2:** ...
- Keep concise but meaningful

---

## Risks and Missing Requirements

### Risks  
### Missing Requirements  
### Open Questions  

---

## Story Points

You MUST extract `project_management.story_points` from input JSON.

Convert them into a proper markdown table EXACTLY like this:

| Task | Points |
|------|--------|
| REQ-1 | 5 |
| REQ-2 | 8 |

RULES:
- Each row MUST come from story_points list
- Use `id` as Task
- Use `points` as Points
- Ensure all entries are included
- If story_points is missing or empty → write:

No story points were provided.

-----------------------------

INPUT JSON:
{decision_output}
"""
    
    task = Task(
        description=prompt,
        agent=agent,
        expected_output="Full project documentation text"
    )

    return task