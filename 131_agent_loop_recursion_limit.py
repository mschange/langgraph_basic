"""智能体循环：加上 recursion_limit 兜底，防止工具反复调用死循环。

流程同 130；invoke 时设置 recursion_limit，超限捕获 GraphRecursionError。
前置：.env 中配置 DEEPSEEK_API_KEY=...
"""

from typing import Literal

from dotenv import load_dotenv
from langchain.messages import HumanMessage
from langchain.tools import tool
from langchain_deepseek import ChatDeepSeek
from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt.tool_node import ToolNode

load_dotenv(override=True)

model = ChatDeepSeek(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}},
)


@tool(parse_docstring=True)
def get_weather(city: str) -> str:
    """
    根据城市查询当日天气

    Args:
        city: 城市名称
    """
    return f"{city} 今天天气不错"


tools = [get_weather]
model_with_tools = model.bind_tools(tools=tools)


def model_node(state: MessagesState) -> MessagesState:
    messages = state["messages"]
    response = model_with_tools.invoke(input=messages)
    return {"messages": [response]}


def router(state: MessagesState) -> Literal["tool_node", END]:
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "tool_node"
    return END


builder = StateGraph(state_schema=MessagesState)
builder.add_node("model_node", model_node)
builder.add_node("tool_node", ToolNode(tools=tools))
builder.add_edge(START, "model_node")
builder.add_conditional_edges(
    "model_node",
    router,
    path_map=["tool_node", END],
)
builder.add_edge("tool_node", "model_node")

graph = builder.compile()


if __name__ == "__main__":
    try:
        response = graph.invoke(
            {"messages": [HumanMessage(content="今天北京天气怎么样？")]},
            config={"recursion_limit": 10},
        )
        for message in response["messages"]:
            message.pretty_print()
    except GraphRecursionError:
        print("达到递归上限，Agent 已停止")
