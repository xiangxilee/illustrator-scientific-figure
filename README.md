# illustrator-scientific-figure

用 Codex 和 Adobe Illustrator 制作可编辑的科研论文插图。支持分层绘制机械与电磁示意图、按名称修改对象、排版 MATLAB 图形、检查图层和导出文件。

## 使用条件

- 生成参数化绘图计划只需 Python 3.10 或更高版本，使用标准库。
- 实际渲染需要 Windows、Adobe Illustrator、Node.js 22+、Codex CLI，以及已经配置并启用的 [Illustrator MCP](https://github.com/changhaozhang663-shaxia/codex-science-figure-mcp/releases/tag/v2026.10.02)。连接器需命名为 `illustrator-local`，使用 STDIO 和单个绝对路径的 `server.mjs` 参数。本仓库不含 Illustrator、第三方连接器或其本机补丁。
- MATLAB 和 LaTeX 仅在对应的图表或公式任务中使用。

将仓库克隆到 Codex 的技能目录下，保留文件夹名 `illustrator-scientific-figure`。在新对话中用 `$illustrator-scientific-figure` 调用。已有同名技能时，先核对改动，避免覆盖。

## 生成示例

在仓库根目录打开 PowerShell。以下命令先生成一份可检查的 JSON 计划，不启动 Illustrator。

```powershell
New-Item -ItemType Directory -Path work -Force | Out-Null
python scripts/ring.py assets/ring.example.json work/plan.json
```

核对参数、分段角度和图层后，运行以下命令。渲染器会新建 Illustrator 文档，保存 AI、PDF、PNG、SVG、预览和检查记录。每次使用新的输出路径。

```powershell
codex mcp get illustrator-local
node scripts/render.mjs work/plan.json work/proof-v01
```

示例尺寸和充磁角度仅用于演示。缺少磁化方向依据时将 `magnetization` 设为 `null`，仅绘制几何结构。正式投稿前核对来源、单位、文字、引线和导出尺寸。

## 参考

- [参数、角度和坐标约定](references/geometry.md)
- [Illustrator 分层、局部修改与恢复](references/illustrator.md)
- [MATLAB、仿真云图与公式](references/sources.md)
- [科研配色及数据来源](references/palette.md)

分类与背景配色采用 Paul Tol 的 Bright、Pale 等方案。连续色表 batlow、roma 和周期色表 romaO 来自 Fabio Crameri 的 Scientific colour maps，随仓库保留 [cmcrameri 许可](assets/配色_assets/cmcrameri_LICENSE.txt)。
