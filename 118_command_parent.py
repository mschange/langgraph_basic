"""子图跨图跳转：Command(goto=..., graph=Command.PARENT)。

流程：
父图 START → sub_graph ──Command──▶ node_b → END
              （node_a 无入边，不执行）
子图 START → sub_node → END

update 写入父图状态；goto 解析为父图节点名。
不需要模型或 API Key。
"""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command


class SubState(TypedDict):
    data: str


def sub_node(state: SubState) -> Command:
    print("[子图] sub_node 执行")

    return Command(
        update={"data": state["data"] + " → 子图"},
        goto="node_b",
        graph=Command.PARENT,
    )


sub_builder = StateGraph(state_schema=SubState)
sub_builder.add_node("sub_node", sub_node)
sub_builder.add_edge(START, "sub_node")
sub_builder.add_edge("sub_node", END)

sub_graph = sub_builder.compile()


class ParentState(TypedDict):
    data: str
    visited_node_a: bool
    visited_node_b: bool


def node_a(state: ParentState) -> ParentState:
    print("[父图] node_a 执行")
    return {"visited_node_a": True}


def node_b(state: ParentState) -> ParentState:
    print("[父图] node_b 执行")
    return {"visited_node_b": True}


parent_builder = StateGraph(state_schema=ParentState)
parent_builder.add_node("sub_graph", sub_graph)
parent_builder.add_node("node_a", node_a)
parent_builder.add_node("node_b", node_b)
parent_builder.add_edge(START, "sub_graph")
parent_builder.add_edge("node_a", "node_b")
parent_builder.add_edge("node_b", END)

parent_graph = parent_builder.compile()


if __name__ == "__main__":
    result = parent_graph.invoke({"data": "初始"})
    print("\n最终结果：", result)
