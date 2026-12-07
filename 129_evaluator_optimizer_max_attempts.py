"""评估器—优化器：主动计数 + recursion_limit 双重循环控制。

流程同 128；attempts 达 MAX_ATTEMPTS 后 give_up 正常结束并保留最后一版。
recursion_limit 作为异常兜底。
前置：.env 中配置 DEEPSEEK_API_KEY=...
"""

from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

load_dotenv(override=True)

model = ChatDeepSeek(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}},
)

MAX_ATTEMPTS = 3


class OverAllState(TypedDict):
    topic: str
    joke: str
    feedback: str
    funny_or_not: str
    attempts: int


class Feedback(BaseModel):
    grade: Literal["好笑", "不好笑"] = Field(
        description="判断这个笑话是否好笑。"
    )
    feedback: str = Field(
        description="如果笑话不好笑，请给出具体的改进建议。"
    )


evaluator = model.with_structured_output(Feedback)


def model_call_generator(state: OverAllState) -> OverAllState:
    if state.get("feedback"):
        message = model.invoke(
            f"""
            写一个关于“{state['topic']}”的笑话。

            请参考下面的改进建议：
            {state['feedback']}
            """
        )
    else:
        message = model.invoke(f"写一个关于“{state['topic']}”的笑话")

    return {"joke": message.content}


def model_call_evaluator(state: OverAllState) -> OverAllState:
    grade = evaluator.invoke(
        f"请评估下面这个笑话是否好笑：\n{state['joke']}"
    )
    return {
        "funny_or_not": grade.grade,
        "feedback": grade.feedback,
        "attempts": state.get("attempts", 0) + 1,
    }


def route_joke(
    state: OverAllState,
) -> Literal["accept", "give_up", "reject_and_feedback"]:
    if state["funny_or_not"] == "好笑":
        return "accept"
    if state.get("attempts", 0) >= MAX_ATTEMPTS:
        return "give_up"
    return "reject_and_feedback"


builder = StateGraph(state_schema=OverAllState)
builder.add_node("model_call_generator", model_call_generator)
builder.add_node("model_call_evaluator", model_call_evaluator)
builder.add_edge(START, "model_call_generator")
builder.add_edge("model_call_generator", "model_call_evaluator")
builder.add_conditional_edges(
    "model_call_evaluator",
    route_joke,
    {
        "accept": END,
        "give_up": END,
        "reject_and_feedback": "model_call_generator",
    },
)

graph = builder.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    config = {
        "configurable": {"thread_id": "joke-loop"},
        "recursion_limit": 8,
    }

    try:
        state = graph.invoke({"topic": "猫", "attempts": 0}, config=config)
        print("最终笑话：\n", state["joke"])
        print("\n最终评估：", state["funny_or_not"])
        print("尝试次数：", state.get("attempts"))
        print("最后反馈：", state["feedback"])
    except GraphRecursionError as error:
        snapshot = graph.get_state(config)
        print("达到递归上限，停止优化：", error)
        print("最后一版笑话：", snapshot.values.get("joke"))
