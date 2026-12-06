# rpi扩展在rpi-web内的ui校对

| # | 扩展 | 已装版本 | rpi-web 内的 UI | 触发方式 |
|---|---|---|---|---|
| 1 | `rpi-web`（宿主自身） | 0.1.114 | 整个工作区：侧栏、时间线、执行轨迹、设置、文件预览、Provider 管理 | 服务启动 |
| 2 | `rpi-todo` | 0.3.7 | 待办清单卡 `TodoCard` | 调用 `todo` 工具 |
| 3 | `rpi-ask-user` | 0.1.13 | 提问弹窗 + 历史提问卡 `AskCard` | 调用 `ask_user` 工具 |
| 4 | `rpi-permission-gate` | 0.1.8 | 审批弹窗 `DialogOverlay`（拦截 bash/write/edit/background） | host 启动带 `--permission-gate` |
| 5 | `rpi-plan-mode` | 0.2.6 | 计划卡片 `PlanCard` | `plan_mode_start` → `plan_mode_complete` |
| 6 | `rpi-orchestrator` | 0.1.20 | DAG 计划卡片（与 plan-mode 共用 `PlanCard`） | `plan` 工具返回 graph.render 文本 |
| 7 | `rpi-subagents` | 0.1.21 | 委派卡片 `DelegationCard` | `delegate_task` 工具 |
| 8 | `rpi-codemode` | 0.1.20 | 子调用检查面板（"Inspect child calls"） | 模型调用 `codemode` 执行一段 JS；JS 内部通过 `tools.call()` 再调用其它工具时，展开 codemode 那条调用出现面板 |
| 9 | `rpi-office` | 0.1.4 | 文件预览（docx/xlsx/pptx，UI 本体属于 rpi-web 的 `FilePreview`，office 只供数据） | office 工具返回文件路径，用户点击预览 |

## 1
![截图 1](img/1.png)
permission扩展ui

## 2
![截图 2](img/2.png)
codemode ui有点糙，虽然不影响使用，所有键可以正常点按

## 3
![截图 3](img/3.png)
plan mode complete显示的面板并没有对md格式进行渲染

## 4
![截图 4](img/4.png)
plan_mode_start的显示有点丑陋，但确实符合语义：计划目标

## 5
![截图 5](img/5.png)
ask_user本次修改后，确实解决了提问卡全局化锁住web的问题，但目前显示效果较差。参考zcode,后续会让提示卡遮挡对话框，并精简提问题型（详见代办）

总而言之，目前扩展在rpi-web中的ui无使用上的障碍，已知缺陷是能够在后续修复中得到快速解决的。
