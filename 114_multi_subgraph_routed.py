"""多子图编排（路由）：独立父图节点 + 条件路由，可并行按需触发。

流程：
START → router ─┬─▶ call_fruit_subgraph ──▶ END
                └─▶ call_vegetable_subgraph ──▶ END

解决「谁在什么时候执行」，不解决 per-thread 历史累积。
前置：.env 中配置 DEEPSEEK_API_KEY=...
"""

import sys
from collections.abc import Sequence
from typing import Literal, TypedDict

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


def call_fruit_subgraph(state: ParentState) -> ParentState:
    messages = [
        SystemMessage(content="用最简短的话介绍用户输入的水果"),
        HumanMessage(content=state["fruit"]),
    ]
    result = fruit_subgraph.invoke({"messages": messages})
    return {"fruit_introduction": result["messages"][-1].content}


def call_vegetable_subgraph(state: ParentState) -> ParentState:
    messages = [
        SystemMessage(content="用最简短的话介绍用户输入的蔬菜"),
        HumanMessage(content=state["vegetable"]),
    ]
    result = vegetable_subgraph.invoke({"messages": messages})
    return {"vegetable_introduction": result["messages"][-1].content}


def router(
    state: ParentState,
) -> Sequence[Literal["call_fruit_subgraph", "call_vegetable_subgraph", END]]:
    next_nodes = []
    if state.get("fruit"):
        next_nodes.append("call_fruit_subgraph")
    if state.get("vegetable"):
        next_nodes.append("call_vegetable_subgraph")
    if not next_nodes:
        next_nodes.append(END)
    return next_nodes


parent_builder = StateGraph(state_schema=ParentState)
parent_builder.add_node("call_fruit_subgraph", call_fruit_subgraph)
parent_builder.add_node("call_vegetable_subgraph", call_vegetable_subgraph)
parent_builder.add_conditional_edges(
    START,
    router,
    path_map=["call_fruit_subgraph", "call_vegetable_subgraph", END],
)
parent_builder.add_edge("call_fruit_subgraph", END)
parent_builder.add_edge("call_vegetable_subgraph", END)

parent_graph = parent_builder.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    config = {"configurable": {"thread_id": "independent-nodes-demo"}}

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
