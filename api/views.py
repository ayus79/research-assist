import json
from agent.graph import research_graph
from agent.nodes import followup_chain
from core.log_config import log_message

_report_cache: dict[str, str] = {}


async def stream_research(topic: str):
    initial_state = {
        "topic": topic,
        "sub_questions": [],
        "research_data": [],
        "evaluation": "",
        "report": "",
        "loops": 0,
    }

    try:
        async for event in research_graph.astream(initial_state, stream_mode="updates"):
            for node_name, update in event.items():

                if node_name == "plan":
                    for q in update.get("sub_questions", []):
                        yield {
                            "data": json.dumps({"type": "status", "message": f"→ {q}"})
                        }

                elif node_name == "research":
                    count = len(update.get("research_data", []))
                    yield {
                        "data": json.dumps(
                            {"type": "status", "message": f"Gathered {count} snippets"}
                        )
                    }

                elif node_name == "evaluate":
                    verdict = update.get("evaluation", "")
                    yield {
                        "data": json.dumps(
                            {"type": "status", "message": f"Verdict: {verdict}"}
                        )
                    }

                elif node_name == "synthesize":
                    report = update.get("report", "")
                    _report_cache[topic] = report
                    yield {"data": json.dumps({"type": "report", "content": report})}

        yield {"data": json.dumps({"type": "done"})}

    except Exception as e:
        log_message(f"stream_research error | topic={topic!r} | {e}", error=True)
        yield {"data": json.dumps({"type": "error", "message": str(e)})}


async def stream_followup(topic: str, question: str):
    try:
        report = _report_cache.get(topic, "")

        async for chunk in followup_chain.astream(
            {"report": report, "question": question}
        ):
            yield {"data": json.dumps({"type": "chunk", "content": chunk})}

        yield {"data": json.dumps({"type": "done"})}

    except Exception as e:
        log_message(
            f"stream_followup error | topic={topic!r} | question={question!r} | {e}",
            error=True,
        )
        yield {"data": json.dumps({"type": "error", "content": str(e)})}
