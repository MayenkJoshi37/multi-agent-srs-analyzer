import os

from crewai import LLM


def build_llm(provider: str) -> LLM:
    provider = (provider or "").strip().lower()

    if provider == "groq":
        return LLM(
            model=os.getenv(
                "GROQ_MODEL",
                "groq/meta-llama/llama-4-scout-17b-16e-instruct",
            ),
            api_key=os.getenv("GROQ_API_KEY"),
            max_retries=5,
        )

    # Default: Ollama
    # CrewAI uses LiteLLM under the hood; `ollama/<model>` routes locally.
    return LLM(
        model=os.getenv("OLLAMA_MODEL", "ollama/llama3.1:8b"),
        api_base=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        max_retries=3,
    )

