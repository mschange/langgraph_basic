"""Command.PARENT 的 update：只写入父图 schema 中存在的字段。

子图 update 里的 sub_only 会被丢弃；parent_only 会写入父图。
跨图跳转时，update 字段设计要以父图 schema 为准。
不需要模型或 API Key。
"""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command


class SubState(TypedDict):
    sub_only: str


def sub_node(state: SubState) -> Command:
    print("[子图] sub_node 执行, sub_only=", state.get("sub_only"))
    return Command(
        update={
            "sub_only": "子图值",
            "parent_only": "来自子图的更新",
        },
        goto="node_b",
        graph=Command.PARENT,
    )


sub_builder = StateGraph(state_schema=SubState)
sub_builder.add_node("sub_node", sub_node)
sub_builder.add_edge(START, "sub_node")
sub_builder.add_edge("sub_node", END)

sub_graph = sub_builder.compile()


class ParentState(TypedDict):
    parent_only: str
    visited_node_b: bool


def node_b(state: ParentState) -> ParentState:
    print("[父图] node_b 看到的状态：", dict(state))
    return {"visited_node_b": True}


parent_builder = StateGraph(state_schema=ParentState)
parent_builder.add_node("sub_graph", sub_graph)
parent_builder.add_node("node_b", node_b)
parent_builder.add_edge(START, "sub_graph")
parent_builder.add_edge("node_b", END)

parent_graph = parent_builder.compile()


if __name__ == "__main__":
    result = parent_graph.invoke({"sub_only": "初始子图值"})
    print("\n最终结果：", result)
    assert "parent_only" in result
    assert result["parent_only"] == "来自子图的更新"
    assert "sub_only" not in result
    assert result.get("visited_node_b") is True
