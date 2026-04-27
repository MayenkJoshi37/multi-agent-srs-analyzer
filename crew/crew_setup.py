import json

from crewai import Task

from agents.extractor_agent import create_extractor_agent, extractor_task
from agents.summarizer_agent import create_summarizer_agent, summarizer_task
from agents.decision_agent import create_decision_agent, decision_task
from agents.documentation_agent import create_documentation_agent, documentation_task

from tools.json_validator import validate_json, validate_against_schema
from tools.chunking import format_chunks_for_prompt


def _run_task_with_validation(agent, task: Task, schema_path: str, max_attempts: int = 3):
    last_error = None

    for attempt in range(1, max_attempts + 1):
        raw = agent.execute_task(task)
        if raw is None or str(raw).strip() == "":
            last_error = "Empty response from model (no JSON returned)."
            ok_json = False
            parsed_or_err = last_error
        else:
            ok_json, parsed_or_err = validate_json(str(raw))

        if not ok_json:
            last_error = f"Invalid JSON: {parsed_or_err}"
        else:
            parsed = parsed_or_err
            ok_schema, schema_errors = validate_against_schema(parsed, schema_path)
            if ok_schema:
                return parsed
            last_error = "Schema validation errors:\n" + "\n".join(schema_errors)

        repair_prompt = (
            "Return ONLY valid JSON (no markdown, no code fences, no extra text). "
            "It must match the required schema exactly: correct keys, types, and required fields. "
            "Do not add extra keys. Fix commas/quotes.\n\n"
            f"Last error:\n{last_error}\n"
        )
        task = Task(
            description=repair_prompt + "\n\nOriginal task:\n" + task.description,
            agent=agent,
            expected_output=task.expected_output,
        )

    raise ValueError(last_error or "Unknown validation failure")


def run_pipeline(text_chunks, company_profile, model_provider: str = "ollama"):

    extractor_agent = create_extractor_agent(model_provider=model_provider)
    summarizer_agent = create_summarizer_agent(model_provider=model_provider)
    decision_agent = create_decision_agent(model_provider=model_provider)
    documentation_agent = create_documentation_agent(model_provider=model_provider)

    chunks_text = format_chunks_for_prompt(text_chunks) if isinstance(text_chunks, list) else str(text_chunks)

    extractor = extractor_task(extractor_agent, chunks_text)
    extractor_json = _run_task_with_validation(
        extractor_agent,
        extractor,
        schema_path="schemas/extractor_schema.json",
        max_attempts=3,
    )

    summarizer = summarizer_task(summarizer_agent, json.dumps(extractor_json, ensure_ascii=False))
    summarizer_json = _run_task_with_validation(
        summarizer_agent,
        summarizer,
        schema_path="schemas/summarizer_schema.json",
        max_attempts=3,
    )

    decision = decision_task(
        decision_agent,
        json.dumps(summarizer_json, ensure_ascii=False),
        company_profile,
    )
    decision_json = _run_task_with_validation(
        decision_agent,
        decision,
        schema_path="schemas/decision_schema.json",
        max_attempts=3,
    )

    documentation = documentation_task(
        documentation_agent,
        json.dumps(decision_json, ensure_ascii=False),
    )

    # Documentation is markdown text, not JSON.
    result = documentation_agent.execute_task(documentation)
    return {
    "report": result,
    "decision": decision_json
    }