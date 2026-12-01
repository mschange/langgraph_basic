"""子图流式输出（messages）：subgraphs=True 逐 token，按 langgraph_node 过滤。

流程：
父图 START → call_subgraph → END
子图 START → llm_node → END（checkpointer=True，同 thread 保留多轮）

chunk 为 (命名空间, "messages", (消息块, 元数据))。
前置：.env 中配置 DEEPSEEK_API_KEY=...
"""

from typing import TypedDict

from dotenv import load_dotenv
from langchain.messages import HumanMessage, SystemMessage
from langchain_deepseek import ChatDeepSeek
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph

load_dotenv(override=True)

model = ChatDeepSeek(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}},
)


class SubgraphState(MessagesState):
    system_prompt: SystemMessage


def llm_node(state: SubgraphState) -> SubgraphState:
    messages = [state["system_prompt"]] + state["messages"]
    response = model.invoke(messages)
    return {"messages": [response]}


sub_builder = StateGraph(state_schema=SubgraphState)
sub_builder.add_node("llm_node", llm_node)
sub_builder.add_edge(START, "llm_node")
sub_builder.add_edge("llm_node", END)

subgraph = sub_builder.compile(checkpointer=True)


class ParentState(TypedDict):
    user_input: str
    assistant_response: str


def call_subgraph(state: ParentState) -> ParentState:
    result = subgraph.invoke(
        {
            "system_prompt": SystemMessage(content="你是个善解人意的助手"),
            "messages": [HumanMessage(content=state["user_input"])],
        }
    )
    return {"assistant_response": result["messages"][-1].content}


parent_builder = StateGraph(state_schema=ParentState)
parent_builder.add_node("call_subgraph", call_subgraph)
parent_builder.add_edge(START, "call_subgraph")
parent_builder.add_edge("call_subgraph", END)

parent_graph = parent_builder.compile(checkpointer=InMemorySaver())

config = {"configurable": {"thread_id": "subgraph_stream_demo"}}


if __name__ == "__main__":
    print("=" * 30, "第一次运行", "=" * 30)

    for namespace, mode, data in parent_graph.stream(
        {"user_input": "花儿为什么这样红？"},
        config=config,
        subgraphs=True,
        stream_mode=["messages"],
    ):
        message_chunk, metadata = data
        if metadata.get("langgraph_node") == "llm_node":
            print(message_chunk.content, end="", flush=True)

    print("\n", "=" * 30, "第二次运行", "=" * 30)

    for namespace, mode, data in parent_graph.stream(
        {"user_input": "刚才我们聊了什么？"},
        config=config,
        subgraphs=True,
        stream_mode=["messages"],
    ):
        message_chunk, metadata = data
        if metadata.get("langgraph_node") == "llm_node":
            print(message_chunk.content, end="", flush=True)

    print()
