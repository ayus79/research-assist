# Project Logic - AI Research Assist

## Bird's eye view

```
User types topic
      ↓
FastAPI → LangGraph (research_graph.astream)
      ↓
  [plan] → [research] → [evaluate] → loop? → [synthesize]
      ↓                                              ↓
  SSE events streamed to browser            report cached
      ↓                                              ↓
  Follow-up question               plain LangChain chain (astream tokens)
```

---

## 1. Entry point - `main.py`

- FastAPI app starts
- Mounts `/static` for CSS
- Two HTML routes: `GET /` → `index.html`, `GET /report?topic=` → `report.html`
- Includes `api_router` at prefix `/api`

---

## 2. Frontend flow

### Index page (`index.html`)
- User types a topic and submits
- JS redirects to `/report?topic=<encoded topic>`

### Report page (`report.html`)
- On load, opens an `EventSource` to `/api/stream?topic=...`
- Listens for SSE events:
  - `status` → appends a line to the progress log
  - `report` → renders markdown into the report card
  - `done` → hides spinner, reveals follow-up chat box
  - `error` → shows error in log, closes connection
- Follow-up chat: on submit, opens a second `EventSource` to `/api/followup?topic=...&question=...`
  - `chunk` → appends token to AI bubble (typing effect)
  - `done` → re-enables input

---

## 3. API layer

### `GET /api/stream` - `route.py` → `views.py` → `stream_research()`
- Returns `EventSourceResponse` wrapping an async generator
- Drives `research_graph.astream(initial_state, stream_mode="updates")`
- Each node completion fires one or more SSE events

### `GET /api/followup` - `route.py` → `views.py` → `stream_followup()`
- Returns `EventSourceResponse` wrapping an async generator
- Looks up cached report from `_report_cache[topic]`
- Calls `followup_chain.astream(...)` - streams tokens one by one

---

## 4. The LangGraph - `agent/graph.py`

```
START → plan → research → evaluate ─┐
                   ↑                 │ sufficient OR loops >= max
                   └─────────────────┘
                                     ↓
                                synthesize → END
```

### Nodes
| Node | Input from state | Does | Writes to state |
|---|---|---|---|
| `plan` | `topic` | LLM breaks topic into sub-questions | `sub_questions` |
| `research` | `sub_questions` | Search + read pages (parallel) | `research_data`, `loops` |
| `evaluate` | `research_data`, `topic` | LLM judges if data is enough | `evaluation` |
| `synthesize` | `research_data`, `topic` | LLM writes markdown report | `report` |

### Conditional edge (`_should_continue`)
```python
if evaluation == "sufficient" or loops >= max_research_loops:
    → "synthesize"
else:
    → "research"   # loop back and gather more
```

### Why `Annotated[list, operator.add]` in state?
Because `research_data` accumulates across loops. Without it, each loop would overwrite the previous data. With `operator.add`, LangGraph appends the new list to the existing one.

---

## 5. Node internals - `agent/nodes.py`

All prompts, chains, and the LLM are **module-level singletons** - created once at import, reused on every call.

```python
llm = ChatOllama(...)           # one instance
_plan_chain = prompt | llm | parser   # built once
```

### `research_node` - parallel fetching
```
for each sub_question:
    collect (question, url) pairs

ThreadPoolExecutor(max_workers=8)
    → fires all read_page() calls simultaneously
    → collects results as they finish (as_completed)
```
Without this: 10 serial HTTP calls. With this: all 10 fire at once.

---

## 6. Tools

### `tools/search.py`
```
web_search(query) → DDGS.text() → list of {title, url, snippet}
```
DuckDuckGo search, sync, returns top N results from config.

### `tools/reader.py`
```
read_page(url) → WebBaseLoader → split into chunks → return first 3 joined
```
`_splitter` is a module-level singleton - not rebuilt per call.

---

## 7. Follow-up - plain LangChain, no graph

```
followup_chain = _followup_prompt | llm | _parser
```

- `_report_cache[topic]` stores the report after synthesis
- Follow-up sends the cached report + question to the chain
- `chain.astream()` yields tokens one by one → typing effect in browser

**Why no graph here?** It's a single prompt → response. No loops, no branching, no shared state needed. A plain chain is simpler and gives direct token streaming.

---

## 8. Streaming - two different levels

| Where | Method | What streams | Effect in browser |
|---|---|---|---|
| Main research | `graph.astream(stream_mode="updates")` | One event per node completing | Progress log updates |
| Follow-up | `chain.astream()` | One event per token | Typing effect |

---

## 9. Config - `core/config.py`

All magic numbers live here, overridable via `.env`:

| Key | Default | Controls |
|---|---|---|
| `ollama_host` | `http://localhost:11434` | Where Ollama runs |
| `llm_model` | `qwen2.5:14b` | Which model to use |
| `max_search_results` | `5` | Results per DDG query |
| `max_sub_questions` | `5` | How many sub-questions to plan |
| `max_research_loops` | `2` | Max times to loop before forcing synthesis |
| `chunk_size` | `1000` | Text splitter chunk size |
| `chunk_overlap` | `100` | Overlap between chunks |
