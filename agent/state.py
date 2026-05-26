import operator
from typing import Annotated, TypedDict


class ResearchState(TypedDict):
    topic: str
    sub_questions: list[str]
    research_data: Annotated[list[dict], operator.add]
    evaluation: str
    report: str
    loops: int
