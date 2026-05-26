# Research Assist

An autonomous AI research agent that takes a topic, searches the web, and generates a comprehensive report — all running locally with no API keys required.

## How It Works

1. Enter a research topic in the browser
2. The agent breaks it down into sub-questions
3. It searches DuckDuckGo and reads the top results (in parallel)
4. An LLM evaluates whether the gathered data is sufficient — if not, it loops and researches again
5. A full markdown report is synthesized and streamed to your browser in real time
6. Ask follow-up questions and get answers grounded in the generated report

```
Plan → Research → Evaluate → (loop if needed) → Synthesize → Report
```

## Stack

- **[FastAPI](https://fastapi.tiangolo.com/)** — web server with SSE streaming
- **[LangGraph](https://langchain-ai.github.io/langgraph/)** — stateful multi-step agent workflow
- **[Ollama](https://ollama.com/)** — local LLM inference (default model: `qwen2.5:14b`)
- **[DuckDuckGo Search](https://pypi.org/project/ddgs/)** — free web search, no API key needed

## Prerequisites

- Python 3.11+
- [Ollama](https://ollama.com/) installed and running

```bash
ollama pull qwen2.5:14b
```

## Setup

```bash
# Create and activate virtual environment
python -m venv env
source env/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn main:app --port 8012 --reload
```

Open [http://localhost:8012](http://localhost:8012) in your browser.

## Configuration

All settings are optional. Create a `.env` file in the project root to override defaults:

| Variable | Default | Description |
|---|---|---|
| `ollama_host` | `http://localhost:11434` | Ollama server URL |
| `llm_model` | `qwen2.5:14b` | Model to use |
| `llm_temperature` | `0.3` | LLM temperature |
| `max_search_results` | `5` | DuckDuckGo results per query |
| `max_sub_questions` | `5` | Number of sub-questions to plan |
| `max_research_loops` | `2` | Max research iterations before synthesizing |
| `chunk_size` | `1000` | Text chunk size for page reading |
| `chunk_overlap` | `100` | Overlap between chunks |

## API

| Endpoint | Description |
|---|---|
| `GET /` | Topic input page |
| `GET /report?topic=...` | Research report page |
| `GET /api/stream?topic=...` | SSE stream: research progress + final report |
| `GET /api/followup?topic=...&question=...` | SSE stream: token-by-token follow-up answer |
| `GET /health` | Health check |
