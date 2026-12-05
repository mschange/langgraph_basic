"""编排器—工作节点：Send 动态 fan-out，Worker 并行写章节后汇总。

流程：
START → orchestrator ──Send × N──▶ model_call ──▶ synthesizer → END

编排器产出 sections；assign_workers 为每章创建 Worker；completed_sections 用 add 合并。
注意：并行完成顺序不一定等于计划顺序。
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
    sections: list[Section] = Field(description="报告的章节列表")


planner = model.with_structured_output(Sections)


class OverAllState(TypedDict):
    topic: str
    sections: list[Section]
    completed_sections: Annotated[list, add]
    final_report: str


class WorkerState(TypedDict):
    section: Section
    completed_sections: Annotated[list, add]


def orchestrator(state: OverAllState) -> OverAllState:
    report_sections = planner.invoke(
        [
            SystemMessage(content="为这份报告生成一个章节规划。"),
            HumanMessage(content=f"报告主题如下：{state['topic']}"),
        ]
    )
    return {"sections": report_sections.sections}


def model_call(state: WorkerState) -> WorkerState:
    section = model.invoke(
        [
            SystemMessage(
                content=(
                    "根据提供的章节名称和章节描述编写报告内容。"
                    "不要在每个章节前添加额外的开场说明。"
                    "使用 Markdown 格式。"
                )
            ),
            HumanMessage(
                content=(
                    f"章节名称：{state['section'].name}\n"
                    f"章节描述：{state['section'].description}"
                )
            ),
        ]
    )
    return {"completed_sections": [section.content]}


def synthesizer(state: OverAllState) -> OverAllState:
    completed_sections = state["completed_sections"]
    completed_report_sections = "\n\n---\n\n".join(completed_sections)
    return {"final_report": completed_report_sections}


def assign_workers(state: OverAllState):
    return [Send("model_call", {"section": section}) for section in state["sections"]]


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
    state = graph.invoke(
        {"topic": "撰写一份关于大语言模型缩放定律的报告"}
    )

    print("章节数量：", len(state["sections"]))
    print("章节规划：")
    for index, section in enumerate(state["sections"], start=1):
        print(f"{index}. {section.name} —— {section.description}")

    print("\n最终报告开头：\n")
    print(state["final_report"][:800])
