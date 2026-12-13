# NextGame UI · workflow3 正式版

从工具组根目录打开 [NextGameUI.html](../NextGameUI.html)。页面可离线使用，所列诊断为生成时的快照。查看原文、重建页面和运行命令需要保留四个工具目录。

## 使用

1. 在「工具导航」查找任务、组件或技能。按输入、产物与边界选择入口。需要调用已安装的插件时，先核对其版本。
2. 在「规范检索」按编号或正文搜索，按当前任务绑定的包和修订选用规则。设计和美术可能引用同一个编号。
3. 在「制作评审」登记页面及修订，再记录八项证据、问题或不适用原因。离开前导出 JSON，下一次可重新导入。页面不会自动保存。评审笔记仅作交接，原有发布和验收要求继续生效。

## 命令行

在含有 `nextgame_ui.py` 的目录运行，使用 Python 3.11 或以上版本。目录检索和评审整理使用标准库。各包延续原有依赖和配置。组件资格依赖项目证据，单独下载的源码不含本机凭证。

```powershell
python -B -X utf8 nextgame_ui.py catalog 组件
python -B -X utf8 nextgame_ui.py doctor
python -B -X utf8 nextgame_ui.py rules design NG-UI-GOV-010
python -B -X utf8 nextgame_ui.py component currency
python -B -X utf8 nextgame_ui.py task "任务目录"
python -B -X utf8 nextgame_ui.py review "评审记录.json"
```

- 为 `doctor` 增加 `--installed "实际插件目录"` 可核对源包与安装身份。退出码 0 表示已检查的身份匹配，1 表示仍待核实，2 表示诊断出错。设计端版本锁保持独立。
- 为 `task` 指定 `--index`、`--final-receipt` 或成对的 `--plan` 和 `--checkpoint`。查看 `stage`、`missingEvidence` 和 `next`。不自动选择最新修订或执行历史计划。
- `review` 返回 0 表示填报完整且未登记问题，1 表示仍有问题或缺项，2 表示文件、版本或结构有误。该命令不核实凭证真实性。
- 修改规则、模板或路由后，在根目录运行 `python -B -X utf8 nextgame_ui.py build-workbench`。生成器核对入口、技能、两包规则和评审条款后替换 HTML。

制作依照[工具链说明](../Tools/NextGameUIArt/data/design-toolchain-README.md)推进。源码发布、宿主安装、设计合同、资源入库和界面验收分别记录。
