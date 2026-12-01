"""子图流式输出（updates）：subgraphs=True 观察子图内部节点。

流程：
父图 START → call_subgraph → END
子图 START → strip → punctuate → END

chunk 为 (命名空间, "updates", 负载)；根图命名空间是 ()，子图非空。
不需要模型或 API Key。
"""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class SubgraphState(TypedDict):
    raw_text: str
    stripped_text: str
    punctuated_text: str


def subgraph_strip_node(state: SubgraphState) -> SubgraphState:
    return {"stripped_text": state["raw_text"].strip()}


def subgraph_punctuate_node(state: SubgraphState) -> SubgraphState:
    return {"punctuated_text": state["stripped_text"] + "。"}


sub_builder = StateGraph(state_schema=SubgraphState)
sub_builder.add_node("subgraph_strip_node", subgraph_strip_node)
sub_builder.add_node("subgraph_punctuate_node", subgraph_punctuate_node)
sub_builder.add_edge(START, "subgraph_strip_node")
sub_builder.add_edge("subgraph_strip_node", "subgraph_punctuate_node")
sub_builder.add_edge("subgraph_punctuate_node", END)

subgraph = sub_builder.compile()


class ParentState(TypedDict):
    input_text: str
    cleaned_text: str


def call_subgraph(state: ParentState) -> ParentState:
    result = subgraph.invoke({"raw_text": state["input_text"]})
    return {"cleaned_text": result["punctuated_text"]}


parent_builder = StateGraph(state_schema=ParentState)
parent_builder.add_node("call_subgraph", call_subgraph)
parent_builder.add_edge(START, "call_subgraph")
parent_builder.add_edge("call_subgraph", END)

parent_graph = parent_builder.compile()


if __name__ == "__main__":
    input_text = "   LangGraph 真有意思        "

    print("========== 全部 chunk ==========")
    for chunk in parent_graph.stream(
        {"input_text": input_text},
        subgraphs=True,
        stream_mode=["updates"],
    ):
        print(chunk)

    print("\n========== 只看子图 ==========")
    for namespace, mode, payload in parent_graph.stream(
        {"input_text": "  hello  "},
        subgraphs=True,
        stream_mode=["updates"],
    ):
        if namespace:
            print("子图更新：", payload)
