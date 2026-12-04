"""并行化（任务拆分）：Fan-out 笑话/故事/诗歌，Fan-in 后聚合。

流程：
START ─┬─▶ call_model_1（笑话）─┐
       ├─▶ call_model_2（故事）─┼─▶ aggregator → END
       └─▶ call_model_3（诗歌）─┘

各分支写不同字段，无需 reducer；聚合顺序由 aggregator 固定。
前置：.env 中配置 DEEPSEEK_API_KEY=...
"""

from typing import TypedDict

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
    story: str
    poem: str
    combined_output: str


def call_model_1(state: OverAllState) -> OverAllState:
    message = model.invoke(
        [HumanMessage(content=f"写一个关于“{state['topic']}”的简短的笑话")]
    )
    return {"joke": message.content}


def call_model_2(state: OverAllState) -> OverAllState:
    message = model.invoke(
        [HumanMessage(content=f"写一个关于“{state['topic']}”的简短的故事")]
    )
    return {"story": message.content}


def call_model_3(state: OverAllState) -> OverAllState:
    message = model.invoke(
        [HumanMessage(content=f"写一首关于“{state['topic']}”的简短的诗")]
    )
    return {"poem": message.content}


def aggregator(state: OverAllState) -> OverAllState:
    combined = f"下面是一个关于“{state['topic']}”的故事、笑话和诗歌！\n\n"
    combined += f"故事：\n{state['story']}\n\n"
    combined += f"笑话：\n{state['joke']}\n\n"
    combined += f"诗歌：\n{state['poem']}"
    return {"combined_output": combined}


builder = StateGraph(state_schema=OverAllState)
builder.add_node("call_model_1", call_model_1)
builder.add_node("call_model_2", call_model_2)
builder.add_node("call_model_3", call_model_3)
builder.add_node("aggregator", aggregator)
builder.add_edge(START, "call_model_1")
builder.add_edge(START, "call_model_2")
builder.add_edge(START, "call_model_3")
builder.add_edge(
    ["call_model_1", "call_model_2", "call_model_3"],
    "aggregator",
)
builder.add_edge("aggregator", END)

graph = builder.compile()


if __name__ == "__main__":
    response = graph.invoke({"topic": "猫"})

    print("笑话：\n", response["joke"])
    print("\n故事：\n", response["story"])
    print("\n诗歌：\n", response["poem"])
    print("\n汇总结果：\n", response["combined_output"])
