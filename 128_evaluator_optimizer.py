"""评估器—优化器：生成 → 评估 → 不合格则带反馈重写。

流程：
START → generator → evaluator ──好笑──▶ END
                       │
                       └──不好笑 + 反馈──▶ generator ...

评估器输出 grade + feedback；生成器必须消费 feedback。
前置：.env 中配置 DEEPSEEK_API_KEY=...
"""

from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

load_dotenv(override=True)

model = ChatDeepSeek(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}},
)


class OverAllState(TypedDict):
    topic: str
    joke: str
    feedback: str
    funny_or_not: str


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
        f"""
        请评估下面这个笑话是否好笑：

        {state['joke']}
        """
    )
    return {
        "funny_or_not": grade.grade,
        "feedback": grade.feedback,
    }


def route_joke(
    state: OverAllState,
) -> Literal["accept", "reject_and_feedback", END]:
    if state["funny_or_not"] == "好笑":
        return "accept"
    if state["funny_or_not"] == "不好笑":
        return "reject_and_feedback"
    return END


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
        "reject_and_feedback": "model_call_generator",
    },
)

graph = builder.compile()


if __name__ == "__main__":
    state = graph.invoke({"topic": "猫"})

    print("最终笑话：\n", state["joke"])
    print("\n最终评估：", state["funny_or_not"])
    print("最后反馈：", state["feedback"])
