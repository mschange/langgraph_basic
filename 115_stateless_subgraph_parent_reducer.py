"""多子图编排：Stateless 子图 + 父图 reducer 累加。

流程：
START → call_subgraph → END
         └── 每次 subgraph.invoke 从空状态开始；累加交给父图 output_texts

子图干净；同一 thread_id 下父图 Annotated[..., add] 仍会跨批次累积。
不需要模型或 API Key。
"""

from operator import add
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph


class SubgraphState(TypedDict):
    raw_text: str
    clean_texts: Annotated[list[str], add]


def strip_node(state: SubgraphState) -> SubgraphState:
    return {"clean_texts": [state["raw_text"].strip()]}


sub_builder = StateGraph(state_schema=SubgraphState)
sub_builder.add_node("strip_node", strip_node)
sub_builder.add_edge(START, "strip_node")
sub_builder.add_edge("strip_node", END)

subgraph = sub_builder.compile(checkpointer=False)


class ParentState(TypedDict):
    input_texts: list[str]
    output_texts: Annotated[list[str], add]


def call_subgraph(state: ParentState) -> ParentState:
    outputs = []
    for input_text in state["input_texts"]:
        result = subgraph.invoke({"raw_text": input_text})
        outputs += result["clean_texts"]
    return {"output_texts": outputs}


parent_builder = StateGraph(state_schema=ParentState)
parent_builder.add_node("call_subgraph", call_subgraph)
parent_builder.add_edge(START, "call_subgraph")
parent_builder.add_edge("call_subgraph", END)

parent_graph = parent_builder.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    config = {"configurable": {"thread_id": "stateless-demo"}}

    first = parent_graph.invoke(
        {"input_texts": ["  LangGraph 真有意思 ", "  我喜欢 LangChain "]},
        config=config,
    )
    print("第一次运行结果：", first)

    second = parent_graph.invoke(
        {"input_texts": ["  Hello, LangGraph  ", "  Hello, LangChain "]},
        config=config,
    )
    print("第二次运行结果：", second)
