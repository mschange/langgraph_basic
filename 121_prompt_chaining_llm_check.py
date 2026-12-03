"""提示词链：用 LLM 结构化输出做语义检查，再由路由读 check_result。

流程：
START → generate_joke → check_punchline_by_llm
                              ├──pass──▶ END
                              └──no_pass──▶ improve_joke → polish_joke → END

节点产出 check_result / check_reason；条件边不让模型直接操纵图结构。
前置：.env 中配置 DEEPSEEK_API_KEY=...
"""

from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain.messages import HumanMessage
from langchain_deepseek import ChatDeepSeek
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

load_dotenv(override=True)

model = ChatDeepSeek(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}},
)


class CheckResult(BaseModel):
    result: Literal["pass", "no_pass"] = Field(
        description="笑话是否具备清晰的包袱"
    )
    reason: str = Field(description="判断理由")


checker = model.with_structured_output(CheckResult)


class OverAllState(TypedDict):
    topic: str
    joke: str
    improved_joke: str
    final_joke: str
    check_result: str
    check_reason: str


def generate_joke(state: OverAllState) -> OverAllState:
    message = model.invoke(
        [HumanMessage(content=f"写一个关于“{state['topic']}”的简短笑话")]
    )
    return {"joke": message.content}


def check_punchline_by_llm(state: OverAllState) -> OverAllState:
    result = checker.invoke(
        f"判断下面这个笑话是否有清晰的包袱：\n{state['joke']}"
    )
    return {
        "check_result": result.result,
        "check_reason": result.reason,
    }


def route_check(state: OverAllState) -> Literal["pass", "no_pass"]:
    return state["check_result"]  # type: ignore[return-value]


def improve_joke(state: OverAllState) -> OverAllState:
    message = model.invoke(
        [
            HumanMessage(
                content=(
                    "通过添加双关语，让下面这个笑话变得更有趣：\n"
                    f"{state['joke']}"
                )
            )
        ]
    )
    return {"improved_joke": message.content}


def polish_joke(state: OverAllState) -> OverAllState:
    message = model.invoke(
        [
            HumanMessage(
                content=(
                    "为下面这个笑话添加一个出人意料的反转：\n"
                    f"{state['improved_joke']}"
                )
            )
        ]
    )
    return {"final_joke": message.content}


builder = StateGraph(state_schema=OverAllState)
builder.add_node("generate_joke", generate_joke)
builder.add_node("check_punchline_by_llm", check_punchline_by_llm)
builder.add_node("improve_joke", improve_joke)
builder.add_node("polish_joke", polish_joke)
builder.add_edge(START, "generate_joke")
builder.add_edge("generate_joke", "check_punchline_by_llm")
builder.add_conditional_edges(
    "check_punchline_by_llm",
    route_check,
    {
        "pass": END,
        "no_pass": "improve_joke",
    },
)
builder.add_edge("improve_joke", "polish_joke")
builder.add_edge("polish_joke", END)

graph = builder.compile()


if __name__ == "__main__":
    response = graph.invoke({"topic": "猫"})

    print("初始笑话：\n", response.get("joke", ""))
    print("\n检查结论：", response.get("check_result"))
    print("检查理由：", response.get("check_reason"))
    print("\n改进后的笑话：\n", response.get("improved_joke", ""))
    print("\n最终笑话：\n", response.get("final_joke", ""))
