# NextGameUI 五阶段改版队列

这个项目实例按 ③ 宿主复核、① 诊断续接、② 角色输入、④ 组件查询、⑤ 美术交付推进。`plan.json` 记录七个工单的依赖、文件归属和签收条件。活动会话中的协调 Agent 负责分派和集成，SQLite 保存队列状态和交接记录。

在 NextGame 工程下，将此目录放到 `Docs/NextGameUI/20261130-rollout/`。工程根需要包含相应的 Art 和 UMG 工具。首次执行从空队列开始。接续已有批次时，先恢复该批次的 `work.sqlite`、`packages/` 和计划引用的项目证据。

```powershell
$queue = 'Docs/NextGameUI/20261130-rollout/queue.py'
python -B -X utf8 $queue status
python -B -X utf8 $queue claim --owner <执行者>
python -B -X utf8 $queue verify
```

执行者按派单返回的目录和条件交付。协调 Agent 核对实现和实际入口后，以另一名复核者的身份执行 `review <工单> --by <复核者> --ticket <领取凭证> --note <复核结论>`。后续工单重新比对封存内容和已集成源文件。这个实例的历史复算还依赖项目侧的宿主截图、失败检查点、角色材料和工作簿；这些记录由执行方保管。更换项目或验收样本时，建立新的批次并调整计划和复算入口。
