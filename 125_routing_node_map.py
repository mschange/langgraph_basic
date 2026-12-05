"""路由模式：用 NODE_MAP 把语义标签映射到节点名。

流程同 124；route_decision 用字典集中管理映射，未知分类兜底到 END。
前置：.env 中配置 DEEPSEEK_API_KEY=...
"""

from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain.messages import HumanMessage, SystemMessage
from langchain_deepseek import ChatDeepSeek
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

load_dotenv(override=True)

model = ChatDeepSeek(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}},
)


class Route(BaseModel):
    step: Literal["poem", "story", "joke"] = Field(
        description="路由流程中的下一执行步骤",
    )


router = model.with_structured_output(Route)

NODE_MAP = {
    "story": "model_call_1",
    "joke": "model_call_2",
    "poem": "model_call_3",
}


class OverAllState(TypedDict):
    input: str
    decision: str
    output: str


def model_call_1(state: OverAllState) -> OverAllState:
    result = model.invoke(
        [
            SystemMessage(content="你是一个故事作者，请根据用户请求写一个简短故事。"),
            HumanMessage(content=state["input"]),
        ]
    )
    return {"output": result.content}


def model_call_2(state: OverAllState) -> OverAllState:
    result = model.invoke(
        [
            SystemMessage(content="你是一个脱口秀编剧，请根据用户请求写一个简短笑话。"),
            HumanMessage(content=state["input"]),
        ]
    )
    return {"output": result.content}


def model_call_3(state: OverAllState) -> OverAllState:
    result = model.invoke(
        [
            SystemMessage(content="你是一个诗人，请根据用户请求写一首简短的诗。"),
            HumanMessage(content=state["input"]),
        ]
    )
    return {"output": result.content}


def model_call_router(state: OverAllState) -> OverAllState:
    decision = router.invoke(
        [
            SystemMessage(
                content=(
                    "根据用户的请求，将其路由到 story、joke 或 poem。"
                    "请求编写故事时返回 story，请求编写笑话时返回 joke，"
                    "请求编写诗歌时返回 poem。"
                )
            ),
            HumanMessage(content=state["input"]),
        ]
    )
    return {"decision": decision.step}


def route_decision(state: OverAllState):
    return NODE_MAP.get(state["decision"], END)


builder = StateGraph(state_schema=OverAllState)
builder.add_node("model_call_router", model_call_router)
builder.add_node("model_call_1", model_call_1)
builder.add_node("model_call_2", model_call_2)
builder.add_node("model_call_3", model_call_3)
builder.add_edge(START, "model_call_router")
builder.add_conditional_edges(
    "model_call_router",
    route_decision,
    {
        "model_call_1": "model_call_1",
        "model_call_2": "model_call_2",
        "model_call_3": "model_call_3",
        END: END,
    },
)
builder.add_edge("model_call_1", END)
builder.add_edge("model_call_2", END)
builder.add_edge("model_call_3", END)

graph = builder.compile()


if __name__ == "__main__":
    state = graph.invoke({"input": "写一个关于猫的笑话"})
    print("路由决策：", state.get("decision"))
    print("映射节点：", NODE_MAP.get(state.get("decision", ""), END))
    print("最终输出：\n", state.get("output", ""))
