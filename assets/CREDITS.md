# 队标素材来源

## 当前版本：PGL 官方队标

当前应用的 32 张队标均在 2026-11-29 直接下载自 PGL Major Singapore 2026 官方赛事页面：

https://www.pglesports.com/cs2/pgl-major-singapore-2026/

- 官网原始 SVG / WebP：`assets/logos_pgl/original/`
- 统一处理后的 192 × 192 透明 PNG：`assets/logos_pgl/`
- 逐图清单：`assets/credits.json`
- 单文件界面：`dist/CS-Major-模拟器.html`，内嵌处理后的 PNG，离线可用

逐图清单记录项目内部 ID、PGL 官方队伍名称、官方缩写、原图路径、处理后路径、来源页面、原始图片直链、下载日期、处理方式和原图 SHA-256。

界面的队伍名称和缩写以清单中的 `team`、`short` 为准，例如 GOSH / GOSH、The One / ONE、PVISION / PVI、The MongolZ / MGLZ、Lynn Vision Gaming / LVG。内部 ID 为兼容已有存档保持稳定，不作为界面显示名称。

处理包括保留原设计与透明通道、裁切透明边缘、等比缩放并居中到 192 × 192 透明 PNG。没有重绘队标，也没有将第三方队标声明为 MIT 授权素材。

重新获取、处理和同步队标：

```bash
python tools/fetch_pgl_logos.py
python tools/sync_pgl_team_names.py
python tools/process_pgl_logos.py
python tools/apply_pgl_logos.py
python tools/verify_pgl_logos.py
```

获取和同步脚本需要网络；处理脚本需要 Pillow，以及本机安装的 Chrome 或 Edge 来栅格化 SVG。

队伍名称与队标均为各战队所有者的商标，仅用于队伍识别。本工具与 Valve、PGL、HLTV 及各战队均无关联。许可范围另见根目录 `THIRD_PARTY.md`。
