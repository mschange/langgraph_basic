"""多子图编排（串行）：单节点内依次 invoke 两个 per-thread 子图。

流程：
START → call_subgraph → END
         ├── fruit_subgraph.invoke(...)
         └── vegetable_subgraph.invoke(...)

同一 thread_id 下，第二次请求会读到该子图第一次的旧 messages（跨子图不串味）。
前置：.env 中配置 DEEPSEEK_API_KEY=...
"""

import sys
from typing import TypedDict

from dotenv import load_dotenv
from loguru import logger

from langchain.messages import HumanMessage, SystemMessage
from langchain_deepseek import ChatDeepSeek
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph

logger.remove()
logger.add(sys.stdout, colorize=True)

load_dotenv(override=True)

model = ChatDeepSeek(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}},
)


def fruit_node(state: MessagesState) -> MessagesState:
    messages = state["messages"]

    logger.info("水果子图 fruit_node 收到的消息：")
    for index, message in enumerate(messages, start=1):
        logger.opt(colors=True).info(
            "<cyan>[消息 {}]</cyan> 类型=<magenta>{}</magenta> 内容=<green>{}</green>",
            index,
            message.type,
            message.content,
        )

    response = model.invoke(input=messages)
    return {"messages": [response]}


fruit_builder = StateGraph(state_schema=MessagesState)
fruit_builder.add_node("fruit_node", fruit_node)
fruit_builder.add_edge(START, "fruit_node")
fruit_builder.add_edge("fruit_node", END)

fruit_subgraph = fruit_builder.compile(checkpointer=True)


def vegetable_node(state: MessagesState) -> MessagesState:
    messages = state["messages"]

    logger.info("蔬菜子图 vegetable_node 收到的消息：")
    for index, message in enumerate(messages, start=1):
        logger.opt(colors=True).info(
            "<cyan>[消息 {}]</cyan> 类型=<magenta>{}</magenta> 内容=<green>{}</green>",
            index,
            message.type,
            message.content,
        )

    response = model.invoke(input=messages)
    return {"messages": [response]}


vegetable_builder = StateGraph(state_schema=MessagesState)
vegetable_builder.add_node("vegetable_node", vegetable_node)
vegetable_builder.add_edge(START, "vegetable_node")
vegetable_builder.add_edge("vegetable_node", END)

vegetable_subgraph = vegetable_builder.compile(checkpointer=True)


class ParentState(TypedDict):
    fruit: str
    vegetable: str
    fruit_introduction: str
    vegetable_introduction: str


def call_subgraph(state: ParentState) -> ParentState:
    fruit = state["fruit"]
    vegetable = state["vegetable"]

    fruit_messages = [
        SystemMessage(content="用最简短的话介绍用户输入的水果"),
        HumanMessage(content=fruit),
    ]
    vegetable_messages = [
        SystemMessage(content="用最简短的话介绍用户输入的蔬菜"),
        HumanMessage(content=vegetable),
    ]

    fruit_result = fruit_subgraph.invoke({"messages": fruit_messages})
    vegetable_result = vegetable_subgraph.invoke({"messages": vegetable_messages})

    return {
        "fruit_introduction": fruit_result["messages"][-1].content,
        "vegetable_introduction": vegetable_result["messages"][-1].content,
    }


parent_builder = StateGraph(state_schema=ParentState)
parent_builder.add_node("call_subgraph", call_subgraph)
parent_builder.add_edge(START, "call_subgraph")
parent_builder.add_edge("call_subgraph", END)

parent_graph = parent_builder.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    config = {"configurable": {"thread_id": "multi-call-diff-demo"}}

    first = parent_graph.invoke(
        {"fruit": "桑葚", "vegetable": "西兰苔"},
        config=config,
    )
    print("第一次运行结果：", first)

    second = parent_graph.invoke(
        {"fruit": "香蕉", "vegetable": "西兰花"},
        config=config,
    )
    print("第二次运行结果：", second)
