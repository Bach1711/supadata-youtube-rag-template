import argparse
import json
import os
import time
from pathlib import Path
from typing import Dict, List

from dotenv import load_dotenv
from supadata import Supadata, SupadataError

load_dotenv()


def fetch_transcript(
    client: Supadata,
    url: str,
    lang: str = "en",
    poll_interval: int = 3,
    timeout: int = 120,
) -> str:
    """Fetch a YouTube transcript using the Supadata SDK (supports sync & async jobs)."""
    response = client.transcript(url=url, lang=lang, text=True, mode="auto")

    if hasattr(response, "content"):
        return response.content

    job_id = response.job_id
    print(f"Async transcription started (job_id={job_id}). Waiting for completion...")
    deadline = time.time() + timeout

    while time.time() < deadline:
        job = client.transcript.get_job_status(job_id)
        if job.status == "completed":
            return job.result.content
        if job.status == "failed":
            raise RuntimeError(f"Job {job_id} failed: {job.error}")
        time.sleep(poll_interval)

    raise TimeoutError(f"Timed out waiting for job {job_id}.")


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 150) -> List[str]:
    """Split transcript text into overlapping chunks for RAG pipelines."""
    words = text.split()
    chunks: List[str] = []
    current: List[str] = []
    current_len = 0

    for word in words:
        if current_len + len(word) + 1 > chunk_size and current:
            chunks.append(" ".join(current))
            overlap_words: List[str] = []
            overlap_len = 0
            for w in reversed(current):
                if overlap_len + len(w) + 1 > overlap:
                    break
                overlap_words.insert(0, w)
                overlap_len += len(w) + 1
            current = overlap_words
            current_len = overlap_len

        current.append(word)
        current_len += len(word) + 1

    if current:
        chunks.append(" ".join(current))

    return chunks


def build_rag_payload(url: str, text: str, chunk_size: int, overlap: int) -> List[Dict]:
    chunks = chunk_text(text, chunk_size=chunk_size, overlap=overlap)
    return [
        {
            "id": f"{url}#chunk-{idx}",
            "text": chunk,
            "metadata": {
                "source": url,
                "chunk_index": idx,
                "total_chunks": len(chunks),
            },
        }
        for idx, chunk in enumerate(chunks)
    ]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract YouTube transcripts and generate RAG-ready JSON chunks with Supadata."
    )
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument("--lang", default="en", help="Preferred language code (default: en)")
    parser.add_argument("--chunk-size", type=int, default=1000, help="Max characters per chunk")
    parser.add_argument("--overlap", type=int, default=150, help="Overlap characters between chunks")
    parser.add_argument("--out", default="output.json", help="Output JSON file path")
    args = parser.parse_args()

    api_key = os.getenv("SUPADATA_API_KEY")
    if not api_key:
        raise SystemExit("Error: Set SUPADATA_API_KEY in your environment or .env file.")

    client = Supadata(api_key=api_key)

    try:
        transcript_text = fetch_transcript(client, url=args.url, lang=args.lang)
        payload = build_rag_payload(
            url=args.url,
            text=transcript_text,
            chunk_size=args.chunk_size,
            overlap=args.overlap,
        )
        Path(args.out).write_text(
            json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"Saved {len(payload)} RAG-ready chunks to {args.out}")
    except SupadataError as exc:
        raise SystemExit(f"Supadata API error: {exc}") from exc


if __name__ == "__main__":
    main()
