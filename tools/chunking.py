from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_text(text: str, chunk_size: int = 1000, chunk_overlap: int = 150):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )

    chunks = splitter.split_text(text)

    return chunks


def format_chunks_for_prompt(chunks: list[str]) -> str:
    if not chunks:
        return ""

    total = len(chunks)
    parts: list[str] = []
    for i, chunk in enumerate(chunks, start=1):
        parts.append(f"--- CHUNK {i}/{total} ---\n{chunk}")
    return "\n\n".join(parts)