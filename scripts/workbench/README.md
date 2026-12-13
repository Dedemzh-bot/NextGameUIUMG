# NextGame UI 工作台 · workflow3

[离线工作台](NextGameUI.html)可直接下载后用浏览器打开。要启用原文链接和命令行，将四个仓库的同一标签组装至一个空目录。以下命令在该空目录内运行，安装依赖见各仓库文档。

```powershell
$tag = 'workflow3-20261213'
git clone --branch $tag --depth 1 https://github.com/Dedemzh-bot/NextGameUIUMG.git Tools/CodexMarketplace
git clone --branch $tag --depth 1 https://github.com/Dedemzh-bot/NextGameUIArt.git Tools/NextGameUIArt
git clone --branch $tag --depth 1 https://github.com/Dedemzh-bot/NextGameUIDesign.git Tools/NextGameUIDesign
git clone --branch $tag --depth 1 https://github.com/Dedemzh-bot/NextGameUIResource.git Tools/UIResourceImport
$source = 'Tools/CodexMarketplace/scripts/workbench'
Copy-Item -LiteralPath "$source/NextGameUI.html","$source/nextgame_ui.py","$source/Workbench" -Destination . -Recurse
python -B -X utf8 nextgame_ui.py doctor
```

在组装后的根目录打开 `NextGameUI.html`，用 `Workbench/README.md` 查看使用说明。未提供安装路径、生产凭证不齐或设计端版本锁仍需核对时，诊断会保留待办项。

本次发布包含组件与任务查询、角色材料检查、规则批量读取、增量清单与图集校验。旧任务按原合同和修订恢复。可选的 GOV-010 评审增补保留 Draft 状态。完整回退需对四个仓库分别选回发布前的版本，原安装和项目凭证单独恢复。

| 仓库 | 发布前 Git 提交 |
| --- | --- |
| NextGameUIUMG | `c4371a29e565e4bc41e52b20c7725b96e45e03cd` |
| NextGameUIArt | `922f92f84064610038e4fbc866a041ad82f9a6f7` |
| NextGameUIDesign | `1b41b9821f7e1963f74a34869da7d9462ab069c8` |
| NextGameUIResource | `5046f165658227e9b3236a4c495a5fb5fb218a4e` |
