# LangGraph Basic

LangGraph 入门示例：从图构建到状态、消息、控制流与动态分支。

## 环境要求

- Python 3.10 – 3.12（暂不建议 3.14）
- 依赖见 `requirements.txt`

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

涉及 LLM 的示例还需在项目根目录配置 `.env`：

```
DEEPSEEK_API_KEY=your_api_key_here
```

## 示例一览

### 第一章：构建图

| 文件 | 内容 |
|------|------|
| `01_first_graph.py` | 五步构建流程：State → Node → Edge → compile → invoke |
| `02_mermaid_viz.py` | 用 `draw_mermaid()` 导出 Mermaid 文本 |
| `03_png_export.py` | 用 `draw_mermaid_png()` 导出 PNG（需 `grandalf`） |
| `04_explicit_naming.py` | `add_node(name, func)` 显式命名注册节点 |
| `05_dataclass_state.py` | 用 `dataclass` 定义状态 |
| `06_pydantic_state.py` | 用 Pydantic `BaseModel` 定义状态（生产推荐） |

### 第二章：状态与消息（对应 `02.md`）

| 文件 | 内容 |
|------|------|
| `07_add_messages.py` | `add_messages` 按 id 智能合并消息 |
| `08_default_overwrite.py` | 无归约器时的默认覆盖行为 |
| `09_node_receives_state.py` | 节点如何接收状态快照 |
| `10_partial_update.py` | 部分更新：只返回需要修改的字段 |
| `11_overwrite_reducer.py` | `Overwrite` 临时绕过归约器 |
| `12_input_output_schema.py` | `input_schema` / `output_schema` 隔离 |
| `13_messages_state.py` | `MessagesState` + DeepSeek 对话 |

### 第三章：控制流（对应 `03.md`）

| 文件 | 内容 |
|------|------|
| `14_add_edge.py` | `add_edge` 基础有向边 |
| `15_add_sequence.py` | `add_sequence` 批量顺序连接 |
| `16_omit_end.py` | END 可省略，START 不能省略 |
| `17_static_fanout.py` | 从 START 扇出的静态并行分支 |
| `18_conditional_edges.py` | `add_conditional_edges` 条件路由 |
| `19_path_map.py` | `path_map` 将别名映射到节点 |
| `20_multi_target_router.py` | 路由返回序列 → 多目标并行 |
| `21_multi_path_map.py` | 多目标路由的显式 `path_map` |
| `22_defer_node.py` | `defer=True` 延迟收尾节点 |

### 第四章：动态分支（对应 `04.md`）

| 文件 | 内容 |
|------|------|
| `23_send_fanout.py` | `Send` 动态扇出：多任务并行 + 私有状态 |
| `24_command_goto.py` | `Command(goto=...)` 节点内运行时路由 |

### 第五章：扇入与 MapReduce（对应 `05.md`）

| 文件 | 内容 |
|------|------|
| `25_and_fanin.py` | “与”触发：`add_edge([上游...], 下游)` 等待全部分支 |
| `26_or_fanin.py` | “或”触发：多条独立边，任一上游到达即可触发 |
| `27_mapreduce.py` | `Send` 动态扇出 + reducer 归约（单词计数） |

### 第六章：工具调用与递归控制（对应 `06.md`）

| 文件 | 内容 |
|------|------|
| `28_tool_agent.py` | 工具绑定、`Command` 路由、工具失败重试 |
| `29_langgraph_step.py` | 线性图读取 `langgraph_step` |
| `30_remaining_steps.py` | `RemainingSteps` 在上限前主动结束循环 |
| `31_recursion_error.py` | 图外捕获 `GraphRecursionError` |

### 第七章：边（对应 `07.md`）

| 文件 | 内容 |
|------|------|
| `32_normal_edge.py` | 普通边：固定进入下一个节点 |
| `33_parallel_edges.py` | 多条普通出边：目标节点全部并行激活 |
| `34_conditional_edge.py` | 条件边：路由函数选择一个后续节点 |
| `35_multi_target_edge.py` | 条件边返回节点列表，多目标并行 |
| `36_entry_point.py` | `set_entry_point` 固定入口 |
| `37_conditional_entry.py` | 从 `START` 按状态选择入口 |
| `38_command_route.py` | `Command` 同时更新状态并跳转 |
| `39_finish_point.py` | `set_finish_point` 固定终止 |
| `40_conditional_finish.py` | 路由返回 `END` 或继续执行 |
| `41_order_flow.py` | 订单图：条件入口 + 普通边 + 条件终止 |

### 第八章：重试、超时与错误处理（对应 `08.md`）

需要 LangGraph 1.2 及以上。

| 文件 | 内容 |
|------|------|
| `42_retry_policy.py` | `RetryPolicy`：临时异常重试到第三次成功 |
| `43_node_timeout.py` | 异步节点 `TimeoutPolicy`，超时抛出 `NodeTimeoutError` |
| `44_error_handler.py` | 重试耗尽后用 `NodeError` 兜底并 `Command` 恢复 |
| `45_retry_timeout_handler.py` | 重试、超时、错误处理组合 |

### 第九章：节点缓存与全图默认配置（对应 `09.md`）

需要 LangGraph 1.2 及以上。

| 文件 | 内容 |
|------|------|
| `46_node_cache.py` | `CachePolicy` + `InMemoryCache`：相同输入命中缓存 |
| `47_node_defaults.py` | `set_node_defaults`：重试、缓存、超时、错误处理 |

### 第十章：检查点与状态持久化（对应 `10.md`）

| 文件 | 内容 |
|------|------|
| `48_memory_checkpoint.py` | `InMemorySaver`：同一 `thread_id` 记住多轮对话 |
| `49_postgres_checkpoint.py` | `PostgresSaver`：检查点写入 PostgreSQL |
| `50_durability.py` | `durability`：`exit` / `async` / `sync` |
| `51_io_schema_checkpoint.py` | 并行节点 + 输入输出 Schema 分离 |
| `52_get_state.py` | `get_state` 读取最新检查点 |
| `53_state_history.py` | `get_state_history`，并按 `checkpoint_id` 查看某一步 |

### 第十一章：检查点使用场景（对应 `11.md`）

| 文件 | 内容 |
|------|------|
| `54_multi_turn.py` | 同一 `thread_id` 的多轮对话 |
| `55_interrupt.py` | `interrupt_before` / `interrupt_after`，改状态后继续 |
| `56_failure_recovery.py` | 并行节点失败后，从 PostgreSQL 最新检查点恢复 |
| `57_checkpoint_replay.py` | 从历史检查点重放后续节点 |
| `58_checkpoint_fork.py` | `update_state` 分叉出一条新的执行分支 |

### 第十二章：节点运行时注入（对应 `12.md`）

| 文件 | 内容 |
|------|------|
| `59_runtime_config.py` | 节点读取 `config` 里的 `thread_id` 和 metadata |
| `60_store_seed.py` | 向 PostgreSQL store 写入用户偏好 |
| `61_long_term_memory.py` | `runtime.store` 长期记忆 + checkpointer 短期记忆 |
| `62_runtime_context.py` | `runtime.context` 区分 VIP 和普通用户 |

### 第十三章：动态中断与人工交互（对应 `13.md`）

| 文件 | 内容 |
|------|------|
| `63_dynamic_interrupt.py` | `interrupt()` 暂停，`Command(resume=...)` 交回人工输入 |

### 第十四章：并行中断与按 ID 恢复（对应 `14.md`）

| 文件 | 内容 |
|------|------|
| `64_parallel_interrupt.py` | 姓名和年龄并行中断，按中断 ID 一次交回 |
| `65_partial_resume.py` | 先只恢复姓名，年龄中断继续保留 |

### 第十五章：审批模式与动态路由（对应 `15.md`）

| 文件 | 内容 |
|------|------|
| `66_approval_route.py` | 审批通过才生成诗歌，拒绝走固定回复 |

### 第十六章：审核编辑模式（对应 `16.md`）

| 文件 | 内容 |
|------|------|
| `67_review_edit.py` | 先生成原稿，`interrupt` 后人工改稿，`reviewed_poem` 与 `poem` 分存 |

### 第十七章：工具执行审批（对应 `17.md`）

| 文件 | 内容 |
|------|------|
| `68_tool_approval.py` | 工具内部 `interrupt`，批准后才执行模拟天气查询 |

### 第十八章：单节点串行中断（对应 `18.md`）

| 文件 | 内容 |
|------|------|
| `69_sequential_interrupt.py` | 同一节点内依次中断用户名、年龄、选项 |
| `70_interrupt_history.py` | 两次串行中断，观察当前快照与检查点历史 |

### 第十九章：并行动态中断与历史快照（对应 `19.md`）

| 文件 | 内容 |
|------|------|
| `71_parallel_interrupt_snapshot.py` | 姓名/年龄并行中断，按 ID 恢复并打印状态与历史 |

### 第二十章：静态断点与配置作用域（对应 `20.md`）

| 文件 | 内容 |
|------|------|
| `72_static_breakpoints.py` | `compiled` / `repeated` / `omitted` 三种断点作用域 |

### 第二十一章：并行静态断点与汇合（对应 `21.md`）

| 文件 | 内容 |
|------|------|
| `73_parallel_breakpoints.py` | 并行分支上的静态断点作用于超级步边界 |

### 第二十二章：LangSmith 配置与本地调试（对应 `22.md`）

| 路径 | 内容 |
|------|------|
| `LangSmith_demo/` | `langgraph.json` + `src/agent.py` + `drive.py` 本地开发服务器示例 |

依赖额外安装：`langgraph-cli[inmem]`、`langgraph-sdk`。复制 `.env.example` 为 `.env` 后按需填写密钥；仅本地调试可将 `LANGSMITH_TRACING=false`。

### 第二十三章：Agent Chat 接入与工具审批（对应 `23.md`）

| 路径 | 内容 |
|------|------|
| `agent-chat-demo/` | 对话图 + HITL 工具审批（同意 / 拒绝 / 编辑） |

依赖额外安装：`langgraph-cli[inmem]`、`langgraph-sdk`、`langchain-deepseek`。需有效 `DEEPSEEK_API_KEY`。前端 graph id 填 `chat_graph`。

### 第二十四章：手写工具调用循环（对应 `24.md`）

| 文件 | 内容 |
|------|------|
| `74_manual_tool_loop.py` | 手写 ReAct：`llm_node` ⇄ `tool_node` 条件回环 |

### 第二十五章：预构建 ToolNode（对应 `25.md`）

| 文件 | 内容 |
|------|------|
| `75_tool_node.py` | 用 `ToolNode(tools=...)` 替换手写工具执行节点 |

### 第二十六章：ToolRuntime 与 Command（对应 `26.md`）

| 文件 | 内容 |
|------|------|
| `76_tool_runtime_command.py` | 工具注入 `ToolRuntime`，用 `Command` 写业务字段 |

### 第二十七章：工具调用失败重试（对应 `27.md`）

| 文件 | 内容 |
|------|------|
| `77_tool_retry.py` | `wrap_tool_call` + `context.max_attempts` 失败重试 |

### 第二十八章：工具结果缓存（对应 `28.md`）

| 文件 | 内容 |
|------|------|
| `78_tool_cache.py` | `wrap_tool_call` 按工具名+参数缓存结果 |

### 第二十九章：流式输出 values（对应 `29.md`）

| 文件 | 内容 |
|------|------|
| `79_stream_values.py` | 同步 `stream`，`stream_mode=["values"]` |
| `80_astream_values.py` | 异步 `astream`，产出结构与同步相同 |
| `81_astream_async_nodes.py` | 异步节点 + `astream` 解包 `(mode, data)` |
| `82_stream_values_parallel.py` | 并行超步只产出一次合并后的 values |

### 第三十章：流式输出 updates（对应 `30.md`）

| 文件 | 内容 |
|------|------|
| `83_stream_updates.py` | 同步 `stream`，节点级增量 |
| `84_astream_updates.py` | 异步 `astream`，按节点名打印增量 |
| `85_stream_updates_parallel.py` | 并行时每个节点各产出一条 updates |

### 第三十一章：流式输出 messages（对应 `31.md`）

| 文件 | 内容 |
|------|------|
| `86_stream_messages.py` | 同步 `messages` + `values`，打印 token 与最终状态 |
| `87_astream_messages.py` | 异步打字机效果 |
| `88_astream_messages_multi_node.py` | 多 LLM 节点，按 `langgraph_node` 分区拼接 |

### 第三十二章：流式输出 tasks（对应 `32.md`）

| 文件 | 内容 |
|------|------|
| `89_stream_tasks.py` | 同步 `tasks`，开始/结束各一条事件 |
| `90_astream_tasks.py` | 异步并行，按开始/结束打印 |
| `91_astream_tasks_timing.py` | 用 `id` 配对统计节点耗时 |

### 第三十三章：流式输出 checkpoints（对应 `33.md`）

| 文件 | 内容 |
|------|------|
| `92_stream_checkpoints.py` | 同步 checkpoints + interrupt / resume |
| `93_astream_checkpoints.py` | 异步版，打印 step / next / interrupts |
| `94_stream_checkpoints_approval.py` | 审批流：updates 取中断，checkpoints 看 next |

### 第三十四章：流式输出 debug（对应 `34.md`）

| 文件 | 内容 |
|------|------|
| `95_stream_debug.py` | 同步 debug + interrupt / resume |
| `96_astream_debug.py` | 异步版，task_result 标注完成/中断/失败 |
| `97_stream_debug_logging.py` | 裁剪字段后 JSON 结构化日志 |

### 第三十五章：astream_events 事件流（对应 `35.md`）

| 文件 | 内容 |
|------|------|
| `98_stream_vs_astream_events.py` | `stream(updates)` 与 `astream_events(v2)` 对照 |
| `99_astream_events_filter.py` | `include_names` 过滤图根，等同 updates |
| `100_astream_events_tools.py` | 同循环处理模型 token 与工具事件 |

### 第三十六章：流式输出 custom（对应 `36.md`）

| 文件 | 内容 |
|------|------|
| `101_stream_custom.py` | 同步 `custom`，节点 `stream_writer` 推送进度 |
| `102_astream_custom.py` | 异步字典进度（stage / status） |
| `103_stream_custom_tools.py` | 工具内写入 + `messages`/`custom` 组合 |

### 第三十七章：多模式组合与选型（对应 `37.md`）

| 文件 | 内容 |
|------|------|
| `104_stream_updates_custom.py` | 同步 `updates` + `custom` |
| `105_astream_messages_custom.py` | 异步 `messages` + `custom`（含工具） |
| `106_astream_unified_protocol.py` | 转成前端统一协议 `{type, payload}` |

### 第三十八章：子图基础与两种调用方式（对应 `38.md`）

| 文件 | 内容 |
|------|------|
| `107_subgraph_manual_invoke.py` | 父节点里 `subgraph.invoke`，字段显式映射 |
| `108_subgraph_as_node.py` | 编译子图直接 `add_node`，共享状态字段 |

### 第三十九章：子图检查点与记忆作用域（对应 `39.md`）

| 文件 | 内容 |
|------|------|
| `109_subgraph_parent_checkpoint.py` | 父图有检查点，手动 invoke 只记调用节点 |
| `110_subgraph_checkpoint_strategies.py` | 挂载子图三种策略 + interrupt 恢复 |
| `111_subgraph_no_cross_call_memory.py` | 父图有记忆 ≠ 子图跨调用记忆 |
| `112_subgraph_multi_invoke_isolated.py` | 同 thread 多次 invoke 彼此隔离 |

### 第四十章：多子图编排与状态污染（对应 `40.md`）

| 文件 | 内容 |
|------|------|
| `113_multi_subgraph_serial.py` | 单节点串行两个 per-thread 子图（历史累积） |
| `114_multi_subgraph_routed.py` | 独立节点 + 路由并行，编排解耦 |
| `115_stateless_subgraph_parent_reducer.py` | Stateless 子图 + 父图 reducer 累加 |

### 第四十一章：子图流式输出（对应 `41.md`）

| 文件 | 内容 |
|------|------|
| `116_subgraph_stream_updates.py` | `subgraphs=True` + updates，观察子图内部节点 |
| `117_subgraph_stream_messages.py` | `subgraphs=True` + messages，逐 token 多轮 |

### 第四十二章：子图跨图跳转 Command.PARENT（对应 `42.md`）

| 文件 | 内容 |
|------|------|
| `118_command_parent.py` | 子图 `Command` 跳转到父图 `node_b` |
| `119_command_parent_update_fields.py` | update 只写入父图 schema 字段 |

### 第四十三章：提示词链模式（对应 `43.md`）

| 文件 | 内容 |
|------|------|
| `120_prompt_chaining.py` | generate → 规则 check → improve → polish |
| `121_prompt_chaining_llm_check.py` | LLM 结构化检查 + 路由读 check_result |

### 第四十四章：并行化模式（对应 `44.md`）

| 文件 | 内容 |
|------|------|
| `122_parallelization.py` | Fan-out 笑话/故事/诗歌，Fan-in 聚合 |
| `123_parallel_voting.py` | 多评委并行写入 grades，投票汇总 |

### 第四十五章：路由模式（对应 `45.md`）

| 文件 | 内容 |
|------|------|
| `124_routing.py` | LLM 结构化分类 + if 映射业务节点 |
| `125_routing_node_map.py` | 用 NODE_MAP 集中管理语义标签 → 节点名 |

### 第四十六章：编排器与工作节点模式（对应 `46.md`）

| 文件 | 内容 |
|------|------|
| `126_orchestrator_worker.py` | Send 动态 fan-out，Worker 并行写章节后汇总 |
| `127_orchestrator_worker_ordered.py` | 带 section_index，汇总按计划顺序拼接 |

### 第四十七章：评估器与优化器模式（对应 `47.md`）

| 文件 | 内容 |
|------|------|
| `128_evaluator_optimizer.py` | 生成 → 评估 → 不合格带反馈重写 |
| `129_evaluator_optimizer_max_attempts.py` | attempts 上限 + recursion_limit 兜底 |

### 第四十八章：智能体循环模式（对应 `48.md`）

| 文件 | 内容 |
|------|------|
| `130_agent_loop.py` | ReAct：model_node ⇄ ToolNode，无 tool_calls 结束 |
| `131_agent_loop_recursion_limit.py` | 同上，加 recursion_limit 兜底 |

## 运行

```bash
# 第一章
python 01_first_graph.py
python 02_mermaid_viz.py
python 03_png_export.py
python 04_explicit_naming.py
python 05_dataclass_state.py
python 06_pydantic_state.py

# 第二章
python 07_add_messages.py
python 08_default_overwrite.py
python 09_node_receives_state.py
python 10_partial_update.py
python 11_overwrite_reducer.py
python 12_input_output_schema.py
python 13_messages_state.py   # 需要 DEEPSEEK_API_KEY

# 第三章
python 14_add_edge.py
python 15_add_sequence.py
python 16_omit_end.py
python 17_static_fanout.py        # 需要 DEEPSEEK_API_KEY
python 18_conditional_edges.py    # 需要 DEEPSEEK_API_KEY
python 19_path_map.py             # 需要 DEEPSEEK_API_KEY
python 20_multi_target_router.py  # 需要 DEEPSEEK_API_KEY
python 21_multi_path_map.py       # 需要 DEEPSEEK_API_KEY
python 22_defer_node.py           # 需要 DEEPSEEK_API_KEY

# 第四章
python 23_send_fanout.py          # 需要 DEEPSEEK_API_KEY
python 24_command_goto.py         # 需要 DEEPSEEK_API_KEY

# 第五章
python 25_and_fanin.py
python 26_or_fanin.py
python 27_mapreduce.py

# 第六章
python 28_tool_agent.py          # 需要 DEEPSEEK_API_KEY
python 29_langgraph_step.py
python 30_remaining_steps.py
python 31_recursion_error.py

# 第七章
python 32_normal_edge.py
python 33_parallel_edges.py
python 34_conditional_edge.py
python 35_multi_target_edge.py
python 36_entry_point.py
python 37_conditional_entry.py
python 38_command_route.py
python 39_finish_point.py
python 40_conditional_finish.py
python 41_order_flow.py

# 第八章（需要 langgraph >= 1.2）
python 42_retry_policy.py
python 43_node_timeout.py
python 44_error_handler.py
python 45_retry_timeout_handler.py

# 第九章（需要 langgraph >= 1.2）
python 46_node_cache.py
python 47_node_defaults.py

# 第十章
python 48_memory_checkpoint.py       # 需要 DEEPSEEK_API_KEY
python 49_postgres_checkpoint.py     # 需要 DEEPSEEK_API_KEY、PostgreSQL、langgraph-checkpoint-postgres
python 50_durability.py              # 需要 DEEPSEEK_API_KEY
python 51_io_schema_checkpoint.py    # 需要 DEEPSEEK_API_KEY
python 52_get_state.py               # 需要 DEEPSEEK_API_KEY
python 53_state_history.py           # 需要 DEEPSEEK_API_KEY

# 第十一章
python 54_multi_turn.py              # 需要 DEEPSEEK_API_KEY
python 55_interrupt.py               # 需要 DEEPSEEK_API_KEY
python 56_failure_recovery.py        # 需要 DEEPSEEK_API_KEY、PostgreSQL
python 57_checkpoint_replay.py       # 需要 DEEPSEEK_API_KEY、PostgreSQL
python 58_checkpoint_fork.py         # 需要 DEEPSEEK_API_KEY

# 第十二章
python 59_runtime_config.py
python 60_store_seed.py                 # 需要 PostgreSQL
python 61_long_term_memory.py           # 需要 DEEPSEEK_API_KEY、PostgreSQL，先运行 60
python 62_runtime_context.py            # 需要 DEEPSEEK_API_KEY

# 第十三章
python 63_dynamic_interrupt.py          # 运行后在终端输入姓名

# 第十四章
python 64_parallel_interrupt.py         # 运行后依次输入年龄和姓名
python 65_partial_resume.py             # 先恢复姓名，再恢复年龄

# 第十五章
python 66_approval_route.py             # 运行后对两个会话分别输入 y 或 n
python 66_approval_route.py --live-model  # 批准后才调用模型，需要 DEEPSEEK_API_KEY

# 第十六章
python 67_review_edit.py                # 运行后回车保留原诗，或逐行改稿并以 . 提交
python 67_review_edit.py --live-model   # 生成原稿时调用模型，需要 DEEPSEEK_API_KEY

# 第十七章
python 68_tool_approval.py              # 运行后输入 y/n 审批天气工具
python 68_tool_approval.py --city 上海  # 指定城市
python 68_tool_approval.py --live-model # 对话用真实模型，天气仍为模拟，需要 DEEPSEEK_API_KEY

# 第十八章
python 69_sequential_interrupt.py       # 依次输入用户名、年龄、male/female
python 70_interrupt_history.py          # 固定恢复值，打印快照与历史

# 第十九章
python 71_parallel_interrupt_snapshot.py  # 按提示输入姓名和年龄，查看快照与历史

# 第二十章
python 72_static_breakpoints.py           # 默认跑完三种作用域模式
python 72_static_breakpoints.py --mode compiled
python 72_static_breakpoints.py --mode repeated
python 72_static_breakpoints.py --mode omitted

# 第二十一章
python 73_parallel_breakpoints.py         # 四次 invoke 观察并行断点与汇合

# 第二十二章（需另开终端先启动开发服务器）
cd LangSmith_demo
cp .env.example .env                      # 按需填写；仅本地调试可关 LANGSMITH_TRACING
langgraph validate
langgraph dev --no-browser --port 2024    # 另开终端
python drive.py                           # 逐个 resume，再 input=None 越过静态断点

# 第二十三章（需模型密钥 + 开发服务器）
cd agent-chat-demo
cp .env.example .env                      # 填写 DEEPSEEK_API_KEY
langgraph validate
langgraph dev --no-browser --port 2024    # 另开终端；Agent Chat 的 apiUrl 指到本机
python drive.py                           # SDK：同意一次天气查询，再拒绝一次

# 第二十四章
python 74_manual_tool_loop.py             # 需要 DEEPSEEK_API_KEY

# 第二十五章
python 75_tool_node.py                    # 需要 DEEPSEEK_API_KEY

# 第二十六章
python 76_tool_runtime_command.py         # 需要 DEEPSEEK_API_KEY

# 第二十七章
python 77_tool_retry.py                   # 需要 DEEPSEEK_API_KEY；天气工具约 70% 失败会重试

# 第二十八章
python 78_tool_cache.py                   # 需要 DEEPSEEK_API_KEY；同城第二次命中缓存

# 第二十九章
python 79_stream_values.py
python 80_astream_values.py
python 81_astream_async_nodes.py
python 82_stream_values_parallel.py

# 第三十章
python 83_stream_updates.py
python 84_astream_updates.py
python 85_stream_updates_parallel.py

# 第三十一章
python 86_stream_messages.py              # 需要 DEEPSEEK_API_KEY
python 87_astream_messages.py             # 需要 DEEPSEEK_API_KEY
python 88_astream_messages_multi_node.py  # 需要 DEEPSEEK_API_KEY

# 第三十二章
python 89_stream_tasks.py
python 90_astream_tasks.py
python 91_astream_tasks_timing.py

# 第三十三章
python 92_stream_checkpoints.py
python 93_astream_checkpoints.py
python 94_stream_checkpoints_approval.py

# 第三十四章
python 95_stream_debug.py
python 96_astream_debug.py
python 97_stream_debug_logging.py

# 第三十五章
python 98_stream_vs_astream_events.py
python 99_astream_events_filter.py
python 100_astream_events_tools.py    # 需要 DEEPSEEK_API_KEY

# 第三十六章
python 101_stream_custom.py
python 102_astream_custom.py
python 103_stream_custom_tools.py     # 需要 DEEPSEEK_API_KEY

# 第三十七章
python 104_stream_updates_custom.py
python 105_astream_messages_custom.py # 需要 DEEPSEEK_API_KEY
python 106_astream_unified_protocol.py

# 第三十八章
python 107_subgraph_manual_invoke.py
python 108_subgraph_as_node.py

# 第三十九章
python 109_subgraph_parent_checkpoint.py
python 110_subgraph_checkpoint_strategies.py              # 默认 per_invocation
python 110_subgraph_checkpoint_strategies.py per_thread
python 110_subgraph_checkpoint_strategies.py stateless
python 111_subgraph_no_cross_call_memory.py               # 需要 DEEPSEEK_API_KEY
python 112_subgraph_multi_invoke_isolated.py              # 需要 DEEPSEEK_API_KEY

# 第四十章
python 113_multi_subgraph_serial.py                       # 需要 DEEPSEEK_API_KEY
python 114_multi_subgraph_routed.py                       # 需要 DEEPSEEK_API_KEY
python 115_stateless_subgraph_parent_reducer.py

# 第四十一章
python 116_subgraph_stream_updates.py
python 117_subgraph_stream_messages.py                    # 需要 DEEPSEEK_API_KEY

# 第四十二章
python 118_command_parent.py
python 119_command_parent_update_fields.py

# 第四十三章
python 120_prompt_chaining.py                             # 需要 DEEPSEEK_API_KEY
python 121_prompt_chaining_llm_check.py                   # 需要 DEEPSEEK_API_KEY

# 第四十四章
python 122_parallelization.py                             # 需要 DEEPSEEK_API_KEY
python 123_parallel_voting.py

# 第四十五章
python 124_routing.py                                     # 需要 DEEPSEEK_API_KEY
python 125_routing_node_map.py                            # 需要 DEEPSEEK_API_KEY

# 第四十六章
python 126_orchestrator_worker.py                         # 需要 DEEPSEEK_API_KEY
python 127_orchestrator_worker_ordered.py                 # 需要 DEEPSEEK_API_KEY

# 第四十七章
python 128_evaluator_optimizer.py                         # 需要 DEEPSEEK_API_KEY
python 129_evaluator_optimizer_max_attempts.py            # 需要 DEEPSEEK_API_KEY

# 第四十八章
python 130_agent_loop.py                                  # 需要 DEEPSEEK_API_KEY
python 131_agent_loop_recursion_limit.py                  # 需要 DEEPSEEK_API_KEY
```

## 核心概念

构建 LangGraph 应用固定为五步：

1. 定义状态 Schema（TypedDict / dataclass / Pydantic）
2. 定义节点函数
3. 创建 `StateGraph`，添加节点与边
4. `compile()` 得到可执行图
5. `invoke()` 运行

状态字段可用归约器控制合并方式，例如：

```python
logs: Annotated[list[str], add]  # 追加，而非覆盖
messages: Annotated[list, add_messages]  # 按 id 合并消息
```

控制流常用 API：

```python
builder.add_edge(A, B)                       # 固定边
builder.set_entry_point(A)                   # 等价于 add_edge(START, A)
builder.set_finish_point(A)                  # 等价于 add_edge(A, END)
builder.add_edge([A, B], C)                  # “与”扇入：A、B 都完成后才到 C
builder.add_sequence([A, B, C])              # 批量顺序连接
builder.add_conditional_edges(src, router)   # 条件路由
builder.add_node("audit", fn, defer=True)    # 延迟收尾
Send("worker", private_state)                # 动态扇出任务
return Command(goto="next", update={...})    # 节点内跳转（可同时更新状态）
graph.invoke({}, config={"recursion_limit": 10})  # 单次调用的执行步上限
remaining_steps: RemainingSteps               # 框架注入的剩余步数
builder.add_node(                                # 节点级重试、超时、失败兜底
    "call_api",
    fn,
    retry_policy=RetryPolicy(max_attempts=3, retry_on=TemporaryError),
    timeout=TimeoutPolicy(run_timeout=0.2),
    error_handler=handle_error,                  # 可用 NodeError，并用 Command 恢复
    cache_policy=CachePolicy(ttl=60),           # 还需 compile(cache=InMemoryCache())
)
builder.set_node_defaults(...)                  # 未单独配置的节点使用图级默认策略
graph = builder.compile(checkpointer=InMemorySaver())  # 按 thread_id 保存状态
graph.invoke(state, config, durability="async")   # exit / async / sync
graph.get_state(config)                          # 最新检查点
graph.get_state_history(config)                  # 历史检查点
graph.invoke(None, config)                       # 从中断点或检查点继续
graph.update_state(config, values, as_node=START)  # 分叉：改状态后从后继继续
builder.compile(interrupt_before=["node"], interrupt_after=["node"])
graph.invoke(None, config, interrupt_before=[...], interrupt_after=[...])  # 运行时静态断点
# 省略运行时断点参数时：有编译默认则继承；无编译默认则可连续跑完
builder.compile(store=store)                       # 节点用 runtime.store 读长期记忆
StateGraph(State, context_schema=UserContext)    # 节点用 runtime.context 读本次上下文
def node(state, config: RunnableConfig): ...     # 读取 thread_id 等调用配置
username = interrupt("请输入您的姓名")           # 动态中断，当前调用返回 __interrupt__
graph.invoke(Command(resume=username), config)  # 把人工输入交回 interrupt()
graph.invoke(Command(resume={interrupt_id: value}), config)  # 多个中断按 ID 恢复
graph.invoke(Command(resume=True), config)            # 布尔审批结果交回 interrupt()
return Command(goto="llm_node", update={"is_approved": True})  # 写入决定并选择唯一后继
graph.invoke(Command(resume=reviewed_text), config)   # 审核编辑：交回完整修改稿字符串
approval = interrupt({"action": "get_weather", "args": {...}})  # 工具内部审批暂停
username = interrupt("用户名"); age = interrupt("年龄")  # 同节点串行中断，逐次恢复
list(graph.get_state_history(config))               # 从新到旧查看检查点历史
# 并行中断：resume 映射键必须是本轮 Interrupt.id，不能用 field 名
graph.invoke(Command(resume={interrupt_id: answer}), config)
# 并行图中静态断点停在超级步边界；未列入断点的同轮节点也不会单独跑完
builder.add_edge(["node_b", "node_e"], "node_c")  # 两个上游都完成后才汇合
# 交给 langgraph dev 时 compile() 不要传 checkpointer；持久化由服务器提供
graph = builder.compile(interrupt_before=["confirm_node"])
# 动态中断用 Command(resume=...)；静态断点继续用 input=None
# 工具审批：一次 interrupt 提交全部 tool_calls，resume 带回 decisions 列表
Command(resume={"decisions": [{"type": "approve"}]})
Command(resume={"decisions": [{"type": "reject", "message": "..."}]})
Command(resume={"decisions": [{"type": "edit", "edited_action": {"name": "...", "args": {...}}}]})
# 手写 ReAct：有 tool_calls → tool_node，否则 END；工具结果必须带回 tool_call_id
builder.add_conditional_edges("llm_node", router, path_map=["tool_node", END])
builder.add_edge("tool_node", "llm_node")
builder.add_node("tool_node", ToolNode(tools=tools))  # 预构建：查找/校验/异常包装/并行
# 工具声明 runtime: ToolRuntime 可注入；返回 Command 时须自带匹配的 ToolMessage
return Command(update={"weather_res": res, "messages": [ToolMessage(...)]})
# ToolNode(wrap_tool_call=...) 可拦截单次工具调用；重试上限放在 context 中
graph.invoke(state, context=UserContext(max_attempts=3))
# wrap_tool_call 也可做结果缓存：键=(工具名, args JSON)，命中仍须新建 ToolMessage
for mode, data in graph.stream(input, stream_mode=["values"]): ...  # 超步级完整状态
async for mode, data in graph.astream(input, stream_mode=["values"]): ...
for mode, data in graph.stream(input, stream_mode=["updates"]): ...  # {节点名: 增量}
# messages：token 级 (AIMessageChunk, metadata)；多节点用 metadata["langgraph_node"] 分流
for mode, data in graph.stream(input, stream_mode=["messages"]):
    chunk, metadata = data
# tasks：任务开始(input/triggers)与结束(result/error/interrupts)各一条，用 id 配对
for mode, data in graph.stream(input, stream_mode=["tasks"]): ...
# checkpoints：需 checkpointer + thread_id；看 next / tasks[].interrupts 判断中断或结束
for mode, snapshot in graph.stream(input, stream_mode=["checkpoints"], config=config): ...
graph.stream(Command(resume=...), stream_mode=["checkpoints"], config=config)
# debug：统一 {step, timestamp, type, payload}；type=checkpoint|task|task_result|task_stream
for mode, event in graph.stream(input, stream_mode=["debug"], config=config): ...
# astream_events：独立 API（非 stream_mode），仅异步；须 version="v2"；可用 include_names 等过滤
async for event in graph.astream_events(input, version="v2"): ...
# custom：节点 Runtime / 工具 ToolRuntime 调用 stream_writer；须订阅 stream_mode=["custom"]
runtime.stream_writer("进度...")  # 或 dict；无人订阅时为空操作
for mode, data in graph.stream(input, stream_mode=["custom", "messages"]): ...
# 多模式组合：传列表得 (mode, data)；astream_events 不能写进 stream_mode
for mode, data in graph.stream(input, stream_mode=["updates", "custom"]): ...
# 后端可转成 {type, payload} 再推前端，与 LangGraph 版本解耦
# 子图：compile() 产物可当节点；手动 invoke 做字段映射，或 add_node 挂载共享状态
result = subgraph.invoke({"raw_text": state["input_text"]})  # 手动调用
parent_builder.add_node("subgraph_node", subgraph)           # 节点挂载
# 子图检查点策略（挂载时父图须有 checkpointer）：
subgraph = builder.compile()                   # per-invocation：单次内可恢复
subgraph = builder.compile(checkpointer=True)  # per-thread：跨调用累积
subgraph = builder.compile(checkpointer=False) # stateless：interrupt 不可恢复
# 多子图：各自有检查点命名空间，污染多在「同一子图跨调用」；父图 reducer 也会累积
parent_builder.add_conditional_edges(START, router, path_map=[...])  # 可并行按需触发
# 子图流式：subgraphs=True；列表 stream_mode 产出 (命名空间, mode, 负载)；根图命名空间为 ()
for ns, mode, data in graph.stream(input, subgraphs=True, stream_mode=["updates"]): ...
# 子图跨图跳转：update 写父图字段；goto 为父图节点名；graph=Command.PARENT 不能省略
return Command(update={...}, goto="node_b", graph=Command.PARENT)
# 提示词链：顺序依赖 + 条件门控；各阶段单独存字段，便于检查与回退
builder.add_conditional_edges("generate", check, {"pass": END, "no_pass": "improve"})
# 并行化：多起点 fan-out；列表边 fan-in；同字段并行写须 Annotated[..., add]
builder.add_edge(START, "a"); builder.add_edge(START, "b")
builder.add_edge(["a", "b"], "aggregator")
# 路由：LLM 输出业务语义标签；纯函数映射到节点名；未知分类须兜底
NODE_MAP = {"story": "model_call_1", "joke": "model_call_2", "poem": "model_call_3"}
builder.add_conditional_edges("router", route_decision, {...})
# 编排器—Worker：运行时 Send 动态 fan-out；并行写同字段须 reducer；顺序靠 index
return [Send("model_call", {"section": s}) for s in state["sections"]]
# 评估器—优化器：生成须消费 feedback；grade 路由；主动 attempts + recursion_limit 防死循环
builder.add_conditional_edges("evaluator", route, {"accept": END, "reject": "generator"})
# Agent 循环：bind_tools + ToolNode；路由只看最后一条消息是否有 tool_calls
builder.add_conditional_edges("model_node", router, path_map=["tool_node", END])
builder.add_edge("tool_node", "model_node")
```

## 状态定义怎么选

| 方式 | 适用场景 |
|------|----------|
| TypedDict | 学习 / 快速原型 |
| dataclass | 简单脚本，需要默认值 |
| Pydantic | 生产环境（类型校验 + 序列化） |
| MessagesState | LLM 对话（内置 messages + add_messages） |
