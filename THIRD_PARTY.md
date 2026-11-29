# 第三方资料与署名

## 许可范围

仓库根目录的 MIT 许可适用于本项目原创程序、脚本和技术文档，不自动覆盖第三方队标、赛事标志、队伍名称、商标或外部资料。复用这些材料时，应分别遵守其原始条款。

本工具与 Valve、PGL、HLTV、Seeklogo 及各战队均无关联。队伍名称与队标仅用于识别参赛队伍，相关权利归各自权利人所有。

## 当前队标：PGL 新加坡 Major 2026 官网

当前模拟器使用的 32 张队标于 2026-11-29 直接下载自 PGL 官方赛事页面：

- 来源页面：https://www.pglesports.com/cs2/pgl-major-singapore-2026/
- 官网原图：`assets/logos_pgl/original/`
- 处理后的透明 PNG：`assets/logos_pgl/`
- 逐图来源、原始图片直链、处理说明和 SHA-256：`assets/credits.json`

处理仅包括裁切透明边缘、等比缩放、居中到 192 × 192 透明画布，以及转换为适合离线内嵌的 PNG。没有重绘队标或更改其归属。

PGL 页面中的 GOSH 对应本项目内部 ID `bcgame`，The One 对应 `onewin`；其余名称与内部 ID 的对应关系也记录在逐图清单中。上述队标不因收录到本仓库而改用 MIT 许可。

## 历史素材

`assets/logos_downloaded/`、`assets/logos_v2/` 和 `assets/logos_src/` 仅作历史归档，不是当前界面的队标来源。其中用户提供的原始下载文件未保留可核实的原网站信息，具体处理记录见 `assets/CREDITS.md`。

历史归档中的未知来源素材不被声明为 MIT 授权素材。如后续无法补齐分发依据，应从公开发行包中移除，而不是补写未经核实的出处。

## 赛事资料

赛事名称、日期、阶段数量、参赛规模与季后赛信息可通过上述 PGL 官方页面核对。赛制说明另参考 Valve Major Supplemental Rulebook；排名、种子和赛果快照的来源及截止日期见 README。外部赛事资料与报道的权利归原发布者所有。

## 署名结构参考

第三方声明和逐图清单的组织方式参考了 FanQAQ 的公开项目：

https://github.com/FanQAQ/cs2-singapore-major-2026-pickem-predictor

本项目当前的 32 张队标直接取自 PGL 官网，并非复制该参考仓库中的 PNG；未复制其预测模型、数据或程序代码。

## 桌面运行环境

桌面发行版基于 Electron，发行目录中的 `LICENSES.chromium.html` 等文件保留 Chromium 及相关组件的许可信息。这些运行环境的许可与本项目原创代码的 MIT 许可分别适用。
