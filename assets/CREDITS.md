# 队标素材来源

## 当前版本：PGL 官方队标

当前应用的 32 张队标均在 2026-11-29 直接下载自 PGL Major Singapore 2026 官方赛事页面：

https://www.pglesports.com/cs2/pgl-major-singapore-2026/

- 官网原始 SVG / WebP：`assets/logos_pgl/original/`
- 统一处理后的 192 × 192 透明 PNG：`assets/logos_pgl/`
- 逐图清单：`assets/credits.json`
- 单文件界面：`dist/CS-Major-模拟器.html`，内嵌处理后的 PNG，离线可用

逐图清单记录项目内部 ID、PGL 队伍名称、原图路径、处理后路径、来源页面、原始图片直链、下载日期、处理方式和原图 SHA-256。PGL 的 GOSH 对应项目内部 ID `bcgame`，The One 对应 `onewin`。

处理包括保留原设计与透明通道、裁切透明边缘、等比缩放并居中到 192 × 192 透明 PNG。没有重绘队标，也没有将第三方队标声明为 MIT 授权素材。

重新获取和处理队标：

```bash
python tools/fetch_pgl_logos.py
python tools/process_pgl_logos.py
python tools/apply_pgl_logos.py
```

获取脚本需要网络；处理脚本需要 Pillow，以及本机安装的 Chrome 或 Edge 来栅格化 SVG。

## 历史素材

`assets/logos_downloaded/`、`assets/logos_v2/` 和 `assets/logos_src/` 仅作历史归档，不再作为当前界面的队标来源。

历史版本曾使用用户在 2026-11-29 提供的下载文件，原始格式包括 PNG、AVIF 和 SVG，原下载网站未知。旧版处理说明和原文件对应关系保留在 `assets/logos_downloaded/manifest.json`，用于区分历史素材与当前 PGL 官方版本。

上一版还曾从 Seeklogo 替换以下 4 张图标，仅作历史记录，不表示当前素材来自这些页面：

- Chinggis Warriors：https://seeklogo.com/vector-logo/547452/chinggis-warriors
- DENDELE CS：https://seeklogo.com/vector-logo/679491/dendele-cs
- FUT Esports：https://seeklogo.com/vector-logo/509813/fut-esports
- 100 Thieves：https://seeklogo.com/vector-logo/612975/100-thieves

队伍名称与队标均为各战队所有者的商标，仅用于队伍识别。本工具与 Valve、PGL、HLTV、Seeklogo 及各战队均无关联。许可范围另见根目录 `THIRD_PARTY.md`。
