"""路由模式：LLM 结构化分类 → 路由函数映射 → 业务节点。

流程：
START → model_call_router → route_decision
                              ├──▶ model_call_1（故事）→ END
                              ├──▶ model_call_2（笑话）→ END
                              └──▶ model_call_3（诗歌）→ END

模型只输出 story/joke/poem；节点名由 route_decision 决定。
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


def route_decision(
    state: OverAllState,
) -> Literal["model_call_1", "model_call_2", "model_call_3", END]:
    if state["decision"] == "story":
        return "model_call_1"
    if state["decision"] == "joke":
        return "model_call_2"
    if state["decision"] == "poem":
        return "model_call_3"
    return END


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
    print("最终输出：\n", state["output"])
