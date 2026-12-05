"""编排器—工作节点：用 section_index 保证汇总顺序与计划一致。

流程同 126；Send 附带序号，synthesizer 按 index 排序后再拼接。
前置：.env 中配置 DEEPSEEK_API_KEY=...
"""

from operator import add
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain.messages import HumanMessage, SystemMessage
from langchain_deepseek import ChatDeepSeek
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send
from pydantic import BaseModel, Field

load_dotenv(override=True)

model = ChatDeepSeek(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}},
)


class Section(BaseModel):
    name: str = Field(description="报告的章节名称")
    description: str = Field(description="本节主题和核心思想的概述")


class Sections(BaseModel):
    sections: list[Section] = Field(
        description="报告的章节列表，建议 2 到 4 章"
    )


planner = model.with_structured_output(Sections)


class OverAllState(TypedDict):
    topic: str
    sections: list[Section]
    completed_sections: Annotated[list[tuple[int, str]], add]
    final_report: str


class WorkerState(TypedDict):
    section: Section
    section_index: int
    completed_sections: Annotated[list[tuple[int, str]], add]


def orchestrator(state: OverAllState) -> OverAllState:
    report_sections = planner.invoke(
        [
            SystemMessage(content="为这份报告生成一个章节规划，章节数控制在 2 到 4 章。"),
            HumanMessage(content=f"报告主题如下：{state['topic']}"),
        ]
    )
    return {"sections": report_sections.sections}


def assign_workers(state: OverAllState):
    return [
        Send(
            "model_call",
            {"section": section, "section_index": index},
        )
        for index, section in enumerate(state["sections"])
    ]


def model_call(state: WorkerState) -> WorkerState:
    content = model.invoke(
        [
            SystemMessage(content="根据章节名称和描述编写 Markdown 内容。"),
            HumanMessage(
                content=(
                    f"章节名称：{state['section'].name}\n"
                    f"章节描述：{state['section'].description}"
                )
            ),
        ]
    ).content
    return {"completed_sections": [(state["section_index"], content)]}


def synthesizer(state: OverAllState) -> OverAllState:
    ordered = [content for _, content in sorted(state["completed_sections"])]
    return {"final_report": "\n\n---\n\n".join(ordered)}


builder = StateGraph(state_schema=OverAllState)
builder.add_node("orchestrator", orchestrator)
builder.add_node("model_call", model_call)
builder.add_node("synthesizer", synthesizer)
builder.add_edge(START, "orchestrator")
builder.add_conditional_edges(
    "orchestrator",
    assign_workers,
    ["model_call"],
)
builder.add_edge("model_call", "synthesizer")
builder.add_edge("synthesizer", END)

graph = builder.compile()


if __name__ == "__main__":
    state = graph.invoke({"topic": "撰写一份关于大语言模型缩放定律的报告"})

    print("章节数量：", len(state["sections"]))
    for index, section in enumerate(state["sections"], start=1):
        print(f"{index}. {section.name} —— {section.description}")

    print("\n最终报告：\n")
    print(state["final_report"])
