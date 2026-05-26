import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from agent.state import ResearchState
from core.config import settings
from tools.search import web_search
from tools.reader import read_page


llm = ChatOllama(
    base_url=settings.ollama_host,
    model=settings.llm_model,
    temperature=settings.llm_temperature,
)

_parser = StrOutputParser()

_plan_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "Break the topic into 5 specific research sub-questions. Output a numbered list only, nothing else.",
        ),
        ("human", "Topic: {topic}"),
    ]
)

_evaluate_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a research evaluator. Based on the data collected, is it sufficient to write a full report? Reply with ONLY one word: 'sufficient' or 'insufficient'.",
        ),
        ("human", "Topic: {topic}\n\nSnippets collected: {count}\n\nSample:\n{sample}"),
    ]
)

_synthesize_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a research writer. Write a comprehensive report in Markdown based on the research data. Include: Introduction, Key Findings, Analysis, Conclusion.",
        ),
        ("human", "Topic: {topic}\n\nResearch:\n{research}"),
    ]
)

_followup_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a research assistant. Using the report below as context, answer the user's follow-up question clearly and concisely in Markdown.\n\nReport:\n{report}",
        ),
        ("human", "Question: {question}"),
    ]
)

_plan_chain = _plan_prompt | llm | _parser
_evaluate_chain = _evaluate_prompt | llm | _parser
_synthesize_chain = _synthesize_prompt | llm | _parser
followup_chain = _followup_prompt | llm | _parser


def plan_node(state: ResearchState) -> dict:
    result = _plan_chain.invoke({"topic": state["topic"]})

    questions = []
    for line in result.strip().splitlines():
        clean = re.sub(r"^\d+[.):\s]+", "", line).strip()
        if len(clean) > 10:
            questions.append(clean)

    return {"sub_questions": questions[: settings.max_sub_questions]}


def _fetch(question: str, r: dict) -> dict | None:
    content = read_page(r["url"])
    if not content:
        return None
    return {
        "question": question,
        "url": r["url"],
        "title": r["title"],
        "content": content[:2000],
    }


def research_node(state: ResearchState) -> dict:
    tasks = []
    for question in state["sub_questions"]:
        for r in web_search(question)[:2]:
            tasks.append((question, r))

    new_data = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(_fetch, q, r): (q, r) for q, r in tasks}
        for future in as_completed(futures):
            result = future.result()
            if result:
                new_data.append(result)

    return {"research_data": new_data, "loops": state["loops"] + 1}


def evaluate_node(state: ResearchState) -> dict:
    sample = "\n---\n".join(d["content"][:400] for d in state["research_data"][:4])
    result = _evaluate_chain.invoke(
        {
            "topic": state["topic"],
            "count": len(state["research_data"]),
            "sample": sample,
        }
    )
    evaluation = "sufficient" if "sufficient" in result.lower() else "insufficient"
    return {"evaluation": evaluation}


def synthesize_node(state: ResearchState) -> dict:
    research_text = "\n\n---\n\n".join(
        f"Title: {d['title']}\nURL: {d['url']}\nContent: {d['content']}"
        for d in state["research_data"]
    )
    report = _synthesize_chain.invoke(
        {"topic": state["topic"], "research": research_text[:8000]}
    )
    return {"report": report}
