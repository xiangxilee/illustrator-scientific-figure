---
name: illustrator-scientific-figure
description: 在 Adobe Illustrator 中用 illustrator-local MCP 新建、局部修改、组排、配色和审查可编辑科研论文插图。适合 .ai 文件、机械剖面与 Halbach 电磁原理图、MATLAB 矢量曲线排版、Maxwell 和 Icepak 云图组图、LaTeX2AI 公式及投稿导出。纯 MATLAB 绘图、一般图像生成或纯文字讨论无需调用。
---

# Illustrator 科研绘图

先区分从零绘制、局部修改、排版和只读检查。已有图优先定位用户指定的版本。只读时不创建或保存文档。用户给的期刊规范、尺寸、配色及明确更正优先于默认值。

## 选取工作方法

- 新绘、配色、组图与审图先读 [科研图配色](references/palette.md)。按配色规范用 Bright 区分类别和曲线，Pale 填背景，Light 或 Muted 区分材料，batlow 表示连续幅值，roma 表示相对参考值的偏差，romaO 表示周期角。跨图保持同一语义映射，保留线型与标记。已确认版本以原配色为准，除非用户要求改色。

- 通过 illustrator-local 的 illustrator_status 和 illustrator_documents 获取当前连接、文档 ID、路径和画板。核对对象与目标文件。打开文件、局部改图、组图、出错恢复时读 [MCP 操作](references/illustrator.md)。
- 机械、电磁、Halbach 环形图和尺寸标注读 [参数与物理约定](references/geometry.md)。其中 scripts/ring.py 将参数生成可审阅的原生对象计划。需要全新图时可用 scripts/render.mjs 从本机已配置的同一 MCP 渲染，适用于当前对话未刷新工具的情况。旧图不要用新建脚本重画。
- 数据图、仿真云图或公式读 [数据和公式](references/sources.md)。按需调用 scripts/export_matlab_panel.m 或使用 assets/formula.tex。纯示意图无需启动 MATLAB。
- 核查参数来源、设备和工况。涉及真实数据或物理关系而资料不全时先查已有文件，继续做已确定部分。缺少角度时省略箭头并说明，缺尺寸可画明确标注为示意的草稿。图片估读应交代标定和不确定度。示例参数不得替代研究数据。

## 版式与验收

- 新图默认白底、英文 Times New Roman、按成品尺寸 8–9 pt 起排，轮廓 0.5–0.75 pt，引线 0.4–0.55 pt。用 illustrator_fonts 查询实际 PostScript 名，中文另配有字形覆盖的字体。材料按类别区分，方向以箭头表示，黑白打印可用线型与标记再区分。图例和子图编号全图统一。
- 按结构、磁体、方向、引线、文字、公式或子图分层，命名稳定。尽量保留路径、活动文字、嵌入或链接图的各自属性。不要把原生对象合成一张位图冒充可编辑文件。
- 先检查成品尺寸下的整图和局部预览，再看 illustrator_preflight 的字体、细线、越界、分辨率、丢链和重叠。人工复核引线是否碰到箭头或穿过数字、箭头是否指向正确对象、角度和坐标正负、单位、上下标、剪切和灰度可辨性。对照来源，不从预检分数推断物理正确性。发现问题时修正后重新审图。
- 默认交付新版本 AI、矢量 PDF、600 dpi PNG，能保留文字时附 SVG，按用户要求增减。保留生成计划和数据依据。确认目标文件存在，PDF 页、字体和图形正确，PNG 像素与 mm × dpi / 25.4 相符并检查 DPI 元数据，SVG 检查 viewBox 与文字。主文件保留活动文本，需转曲时另存副本。交付说明实际验证项、假设和未解决问题，单独标注示例。
