"""并行化（多次独立判断）：多评委写同一 grades 字段，投票汇总。

流程：
START ─┬─▶ judge_a ─┐
       ├─▶ judge_b ─┼─▶ vote → END
       └─▶ judge_c ─┘

grades 使用 Annotated[list[str], add]；多数票决定 final_grade。
不需要模型或 API Key（评委逻辑可替换为 LLM）。
"""

from collections import Counter
from operator import add
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


class VoteState(TypedDict):
    content: str
    grades: Annotated[list[str], add]
    final_grade: str


def judge_a(state: VoteState) -> VoteState:
    return {"grades": ["pass"]}


def judge_b(state: VoteState) -> VoteState:
    return {"grades": ["fail"]}


def judge_c(state: VoteState) -> VoteState:
    return {"grades": ["pass"]}


def vote(state: VoteState) -> VoteState:
    winner, _ = Counter(state["grades"]).most_common(1)[0]
    return {"final_grade": winner}


builder = StateGraph(state_schema=VoteState)
builder.add_node("judge_a", judge_a)
builder.add_node("judge_b", judge_b)
builder.add_node("judge_c", judge_c)
builder.add_node("vote", vote)
builder.add_edge(START, "judge_a")
builder.add_edge(START, "judge_b")
builder.add_edge(START, "judge_c")
builder.add_edge(["judge_a", "judge_b", "judge_c"], "vote")
builder.add_edge("vote", END)

graph = builder.compile()


if __name__ == "__main__":
    result = graph.invoke({"content": "待审内容"})
    print("评委打分：", result["grades"])
    print("最终结论：", result["final_grade"])
