# YouTube Transcript to RAG Starter Template (Supadata Python SDK)

<a href="https://supadata.ai/r/GPCXMCFD" rel="sponsored" target="_blank"><img src="https://supadata.ai/badge/powered-by-supadata-light.svg" alt="Powered by Supadata" width="232" height="54" /></a>

A clean, production-ready Python starter template that extracts YouTube transcripts using the official [Supadata Python SDK](https://supadata.ai/r/GPCXMCFD) and splits them into overlapping JSON chunks ready for LLMs and vector databases.

## Features

- Extracts transcripts from any YouTube URL via the [Supadata API](https://supadata.ai/r/GPCXMCFD) (`mode="auto"` with automatic AI fallback when native captions are unavailable).
- Handles both instant responses and long-video asynchronous polling automatically.
- Splits transcripts into overlapping, word-safe chunks with structured metadata for RAG pipelines (Pinecone, Qdrant, pgvector, Chroma, etc.).
- Zero heavy framework dependencies.

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/Bach1711/supadata-youtube-rag-template.git
cd supadata-youtube-rag-template
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure your API key

Get a free API key from [Supadata](https://supadata.ai/r/GPCXMCFD), then copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env` and add your key:

```env
SUPADATA_API_KEY=your_actual_api_key
```

### 4. Run the template

```bash
python main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --lang en --out chunks.json
```

### Example Output (`chunks.json`)

```json
[
  {
    "id": "https://www.youtube.com/watch?v=dQw4w9WgXcQ#chunk-0",
    "text": "...",
    "metadata": {
      "source": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
      "chunk_index": 0,
      "total_chunks": 4
    }
  }
]
```

## License

MIT
