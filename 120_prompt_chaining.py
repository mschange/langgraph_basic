"""提示词链：generate → check → improve → polish。

流程：
START → generate_joke ──pass──▶ END
                    └──no_pass──▶ improve_joke → polish_joke → END

各阶段单独存字段；check_punchline 为规则检查（问号/感叹号）。
前置：.env 中配置 DEEPSEEK_API_KEY=...
"""

from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain.messages import HumanMessage
from langchain_deepseek import ChatDeepSeek
from langgraph.graph import END, START, StateGraph

load_dotenv(override=True)

model = ChatDeepSeek(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}},
)


class OverAllState(TypedDict):
    topic: str
    joke: str
    improved_joke: str
    final_joke: str


def generate_joke(state: OverAllState) -> OverAllState:
    message = model.invoke(
        [HumanMessage(content=f"写一个关于“{state['topic']}”的简短笑话")]
    )
    return {"joke": message.content}


def check_punchline(state: OverAllState) -> Literal["pass", "no_pass"]:
    joke = state["joke"]
    if "?" in joke or "!" in joke:
        return "pass"
    return "no_pass"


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
builder.add_node("improve_joke", improve_joke)
builder.add_node("polish_joke", polish_joke)
builder.add_edge(START, "generate_joke")
builder.add_conditional_edges(
    "generate_joke",
    check_punchline,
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
    print("\n改进后的笑话：\n", response.get("improved_joke", ""))
    print("\n最终笑话：\n", response.get("final_joke", ""))
