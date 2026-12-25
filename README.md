# Illustrator 工科科研绘图 2.0

![Codex 和 Adobe Illustrator 工科科研绘图，右图为独立生成的分段磁环](docs/images/cover.png)

**让 Codex 帮你把工程关系画清楚，并留下能继续修改的 Illustrator 母版。** 新图从论文原图和研究资料出发，先确定表达什么，再组织几何、连线和标签。已有图可以只改指定对象。交稿前按最终排版宽度复核文字、颜色与导出质量。

[安装](#install) · [第一次出图](#quickstart) · [提示词](#prompts) · [文献读图](#research) · [控制框图](#control) · [磁环](#ring) · [局部修改](#edit) · [配色](#palette) · [数据与场图](#data) · [质量检查](#quality) · [故障排查](#troubleshooting) · [复现与开发](#development)

![用 Illustrator 原生对象生成的直流电机转速负反馈示意图](docs/images/feedback.png)

*图 1　示例采用 164 mm × 51 mm 画板。给定与测速值在左侧比较，负载转矩从上方输入，反馈从下方返回。它演示控制关系，未给出设备参数或性能结论。*

[查看输入参数](assets/feedback.example.json) · [查看三篇论文的读图与设计记录](docs/examples/review.md) · [查看成品检查结果](docs/examples/audit.json)

## 这个 Skill 能做什么

| 你的任务 | 可用能力 | 需要提供或核实的内容 |
|---|---|---|
| 自主设计新图 | 查阅论文原图，分析构图与标注，比较原创方案，整理证据 | 图要回答的问题、研究资料、最终用途 |
| 画控制框图或技术路线图 | 内置正交端口图生成器，生成命名模块、箭头、标签与分支 | 输入输出、反馈极性、节点关系、期望布局 |
| 画分段磁环 | 内置同心结构生成器，保留尺寸、分段、角度和磁化方向表 | 径向次序、尺寸、观察端、磁化定义 |
| 编辑已有 AI 文件 | 读取对象与图层，按唯一名称或 UUID 定点修改，检查未改部分 | 文件版本、允许改动的对象与属性 |
| 组合数据图和仿真云图 | MATLAB 导出助手、场量与色标核对、面板排版、公式处理流程 | 原始数据或导出图、单位、工况、截面和时刻 |
| 准备投稿 | 检查成品字号、灰度可辨性、位图、活动文字、DPI 和画板尺寸 | 期刊要求、最终插图宽度、格式与分辨率 |

**能力边界**　仓库带有两个可直接运行的原生绘图生成器。通用机械剖视、电气原理、多物理场和图形摘要由 Codex 参考[工程绘图指南](references/engineering.md)并调用实际可用工具完成。复杂 CAD 视图、真实场解、电路网表和控制性能需要对应源文件与专业软件。Skill 不含这些求解器，也不会由示意图反推出仿真数值。

### 从一个请求到最终文件

~~~mermaid
flowchart TD
  A["用户请求与已有资料"] --> B{"任务范围"}
  B -->|新绘或整体重设计| C["查阅论文原图 · 对比构图"]
  B -->|常规优化| D["保留原图信息 · 仅补查必要资料"]
  B -->|精确修改| E["定位版本、图层与对象"]
  B -->|只读审查| F["检查已有文件 · 报告问题"]
  C --> G["核对科学依据 · 定义尺寸与视觉规范"]
  D --> G
  G --> H["参数图、专业软件或原生对象计划"]
  H --> I["Illustrator 预检与分批绘制"]
  E --> J["按指定属性更新副本"]
  I --> K["检查整图、局部与成品尺度"]
  J --> K
  K -->|发现问题| L["修正相关参数或对象"]
  L --> K
  K -->|完成| M["AI 母版 · 导出图 · 来源与复核记录"]
~~~

<a id="install"></a>
## 1. 安装和连接

### 1.1 先决定需要哪些组件

| 使用方式 | 需要的环境 | 是否启动 Illustrator |
|---|---|---|
| 只读指南和示例 | Markdown 阅读器或 GitHub | 否 |
| 离线生成计划、汇总记录、执行基础测试 | Python 3.10+ 标准库 | 否 |
| 查询文献候选 | Python 与 Crossref 网络访问 | 否 |
| 检查 PDF、PNG、SVG | Python，完整检查另装 PyMuPDF 与 Pillow | 否 |
| 用 Codex 在本机操作 AI 文档 | Windows x64、桌面版 Illustrator、Codex、Node.js 22+ 和 Illustrator MCP | 是 |
| 通过命令行渲染新文档 | 上一行环境，另需可运行的 Codex CLI 和指定的 STDIO 配置 | 是 |
| 从 MATLAB、LaTeX 或仿真软件准备素材 | 只需对应任务用到的软件 | 视后续组图而定 |

示例在 Windows、Illustrator 29.8.2、连接器 0.2.0、Node.js 24 和 Python 3.14 下测试。连接器使用 COM 与 ExtendScript。仓库没有打包 Adobe 软件、第三方 MCP、字体、个人配置或连接器的本地补丁。其他版本请先做一个小样。

### 1.2 安装 Skill

使用 PowerShell。若使用自定义 Codex 目录，下面会优先读取 `CODEX_HOME`。

~~~powershell
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$skill = Join-Path $codexHome 'skills/illustrator-scientific-figure'
if (Test-Path -LiteralPath $skill) {
    Write-Host "已存在同名技能，请先核对版本和本机修改。"
} else {
    git clone https://github.com/xiangxilee/illustrator-scientific-figure.git "$skill"
}
Test-Path -LiteralPath (Join-Path $skill 'SKILL.md')
~~~

最后应返回 `True`。也可以下载仓库 ZIP，解压后把包含 `SKILL.md` 的目录命名为 `illustrator-scientific-figure`，放入技能目录。注意避免多套一层 `-main` 文件夹。

**已安装 1.x 的用户**　保留原技能名即可继续用原有提示词。先查看本地 `assets/palette.json`、`references/palette.md` 和脚本是否做过定制。Git 克隆版可先执行下面的检查。若是手动复制版，备份后对比新旧文件，尤其保留自己的配色来源和项目记录。

~~~powershell
git -C "$skill" status --short --branch
git -C "$skill" remote -v
# 仅当确认远端、当前分支与工作区状态后更新
git -C "$skill" pull --ff-only
~~~

### 1.3 连接 Illustrator

1. 下载 [Illustrator MCP 的 Windows 发布包](https://github.com/changhaozhang663-shaxia/codex-science-figure-mcp/releases/tag/v2026.10.02)，选择 Illustrator 对应文件。完整解压到固定、可写的目录，阅读包中的安装说明。
2. 按该版本说明运行 `check.cmd` 完成包与握手检查，再按需使用 `setup.cmd` 注册服务。已连接的用户跳过重复安装。检查新服务名为 `illustrator-local`。
3. 重新打开 Codex，开启新对话。先用下方命令检查配置，然后在对话中请求读取 Illustrator 版本与文档。检查配置成功只说明服务已注册。
4. 首次使用时处理 Adobe 的启动或授权窗口。不要让待保存对话框挡住自动化调用。

~~~powershell
python --version
node --version
codex --version
codex mcp get illustrator-local
~~~

要使用 [render.mjs](scripts/render.mjs)，服务必须已启用，传输为 STDIO，服务参数只有一个绝对路径的 `server.mjs`，连接器所在目录能解析 MCP SDK，且没有工具白名单或禁用项。配置不匹配时，改用会话里已经允许的 Illustrator 工具。无需开启原始 JSX。

**首次连通测试**　可以把这段话发给 Codex。

> 用 $illustrator-scientific-figure 读取 Illustrator 版本、已打开文档、画板和可用的 Times New Roman 字体。只报告检测结果，不创建或保存文档。

若 Illustrator 尚未运行，状态检查可能启动应用。收到实际版本和文档列表后再试绘。

<a id="quickstart"></a>
## 2. 第一次出图

### 2.1 直接对 Codex 说

> 用 $illustrator-scientific-figure 复现技能里的反馈控制示例。沿用示例的端口、颜色和 164 mm 宽度，另建一个 Illustrator 文档。导出 AI、PDF、PNG 和保留文字的 SVG，检查反馈符号与实际字号。这是教学示例，不要写成实验结果。

想自己核对过程，可以继续执行以下步骤。**只使用对话模式时，可直接跳到[提示词示例](#prompts)。**

### 2.2 先生成离线计划

以下命令均从**仓库根目录**运行。上一节已经设置 `$skill` 时，可以用 `Set-Location -LiteralPath $skill` 进入。示例把临时文件放在已忽略的 `work` 下，正式项目请另选自己的工作目录。

~~~powershell
New-Item -ItemType Directory -Path work -Force | Out-Null
python scripts/diagram.py assets/feedback.example.json work/loop-plan.json
$plan = Get-Content -Raw -Encoding utf8 work/loop-plan.json | ConvertFrom-Json
$plan.create
$plan.operations | Group-Object op | Select-Object Name, Count
$plan.operations | Where-Object name -eq 'return' | ConvertTo-Json -Depth 6
~~~

原始示例应生成 **29 条绘图操作**。查看 `return`，路径先从测速模块左端向左，再向上指向比较点南端。若输入或布局不对，此时直接修正 JSON，不会产生新文档。

### 2.3 调用 Illustrator 实际绘制

~~~powershell
node scripts/render.mjs work/loop-plan.json work/loop-v01
~~~

渲染器读取字体、创建新文档和命名图层，先对操作批次做 `dryRun`，再按 30 个对象分块写入。随后读取原生对象与预检报告，生成预览并导出。已有输出目录会被拒绝。**不要提前创建 `work/loop-v01`。**

| 文件 | 主要用途 |
|---|---|
| `figure.ai` | 后续人工调整和定点修改的母版 |
| `figure.pdf` | 论文排版，检查成品尺寸、字体与位图 |
| `figure.svg` | 矢量交换，检查文字是否仍为 text 元素 |
| `figure.png` | 600 dpi 预览与需要栅格图的场合 |
| `preview.png` | 连接器生成的工作预览，不能代替最终 PNG 验收 |
| `plan.json`、`after.json`、`preflight.json` | 生成参数、原生对象清单和预检记录 |
| `events.jsonl`、各格式回执 | 故障追踪，可能带有文档 ID 和本机路径，不建议公开 |

### 2.4 按论文宽度检查文件

~~~powershell
# 仅在当前 Python 环境未装对应依赖时执行
python -m pip install pymupdf pillow
python scripts/audit.py work/loop-v01 work/audit-164.json --width-mm 164 --colors '#182C40' '#225555' '#AA3377'
Get-Content -Raw -Encoding utf8 work/audit-164.json
~~~

此例实测 PDF 为单页，尺寸 164 mm × 51 mm，文字 9.5 pt，图像实例为 0。SVG 读取到 14 个文字对象。PNG 为 3874 × 1205 像素。导出器可能存在像素取整差异，请同时查看文件和检查记录。

<a id="prompts"></a>
## 3. 可以直接复制的提示词

有效请求通常说明**图要回答的问题、允许使用的依据、不能改动的内容、交付尺寸与格式**。未确定的视觉细节可以交给 Codex，关键物理方向与数据来源需要另行核对。

<details open>
<summary><b>新图 · 机械与物理机理</b></summary>

> 用 $illustrator-scientific-figure 根据我提供的剖面图和参数表，解释转子运动如何引起导体中的涡流与阻尼力矩。先查阅相关论文原图，比较结构主导和机理主导两种布局。只用我提供的几何数据。磁场和电流方向缺少证据时保留待核项。成品宽 180 mm，按结构、矢量、引线和文字分层。

</details>

<details>
<summary><b>组合图 · Maxwell 与 Icepak</b></summary>

> 将我给的 4 张 Maxwell 损耗密度图按相同截面和工况排成 2 × 2。先核对单位、时间和色条范围，不能比较的面板单独说明。不要修改云图内部颜色，在 Illustrator 中增加活动文字图号和统一图例。保留原始图片，交付新的 AI 母版和 PDF。

</details>

<details>
<summary><b>数据图 · MATLAB 曲线与实验点</b></summary>

> 使用已有 FIG 和数据表，核对频率单位及工况。同一工况的实验点与仿真线使用相同颜色，不同方法另用标记和线型区分。按 89 mm 成品宽度组排，核查图例、误差定义、字体和灰度可辨性。不要重拟合或补齐缺失点。

</details>

<details>
<summary><b>精准修改 · 已有 AI 文件</b></summary>

> 打开我指定的 AI 文件副本，只把图层 03 Labels 中的 text-drive 从 Power stage 改为 PWM drive。保留中心锚点、字号和原有颜色。对比其他对象后另存，不要调整整张图或重新搜索论文。

</details>

<details>
<summary><b>只读审查 · 投稿前核验</b></summary>

> 只检查我现有的 PDF、SVG 和 PNG。论文排版宽 89 mm。列出最小实际字号、PNG 有效 PPI、是否含位图、灰度风险和未能验证的科学内容。不要改图或导出新文件。

</details>

<a id="research"></a>
## 4. 文献怎样参与原创设计

### 4.1 先确认研究对象，再看论文原图

新图默认挑选约 3–8 张有参考价值的图。简单任务取少量高相关案例，复杂机理可跨论文对比。实际打开论文页面或 PDF，核对图号、图注和正文。只看到标题或摘要时保留为候选。用户指定不联网时只用现有资料，并记录这一限制。

下面是图 1 的实际阅读记录节选。表中最后一列是本项目的设计判断。

| 论文原图 | 观察到的表达方式 | 本例采用的方法 |
|---|---|---|
| [Kofinas 与 Dounis，2018，图 1](https://doi.org/10.3390/a11100148) | 彩色 PID 支路在求和点汇合 | 用独立运算节点标出比较关系，控制器内部保留为一个模块 |
| [Baciu 与 Lazar，2023，图 3](https://doi.org/10.3390/act12020056) | 局部闭环与外环有各自的返回路径 | 测速回传单独占用下行空间，留出正负号位置 |
| [Ma 等，2024，图 3](https://doi.org/10.3390/electronics13101855) | 电机驱动主链和反馈信号分层组织 | 主链横向排列，负载扰动从上方接入 |

论文给出的是设计参考。示例自行定义单环结构，没有移植论文的控制器参数或实验结果。仓库只保留读图笔记、原始来源链接与自行绘制的示例。

### 4.2 从候选文献建立记录

~~~powershell
python scripts/study.py init create work/record.json
python scripts/study.py search "PID control motor speed" work/candidates.json --count 8
~~~

`search` 向 Crossref 发出公开关键词查询，返回题名、作者、期刊、年份、DOI 等可得元数据，以及待填写的读图字段。`--count` 范围为 1–25，默认 8。检索结果会随索引变化。脚本不会自动获取付费图、判断图像质量或宣称看过原图。不要把私有图稿、未公开参数或内部项目名写进外部查询。

| 记录位置 | 怎样填写 |
|---|---|
| `task` | 图要回答的问题、读者、图种和不能改变的条件 |
| `research.queries` | 实际查询或资料定位方式 |
| `research.references` | 将选中的候选条目复制进来，补齐图号、原图来源、访问情况、授权说明和分析 |
| `research.limitation` | 数量不足、原图不可达或用户限制外查时说明原因 |
| `analysis` | 记录风格、构图、线条、颜色、几何、字体、标注、层级、优点、局限和可借鉴原则 |
| `design` | 配色映射、成品宽度、线宽、文字和层次 |
| `options`、`selected`、`reason` | 比较 2–3 种原创方案，留下简短选择依据。唯一指定构图用 `fixed_layout` 说明 |
| `evidence` | 用来源和处理方式逐条解释关键事实、推导、示意与未知项 |
| `review`、`rules` | 实际查看的尺度、科学核对、修订、限制、内部评价和适用范围 |

确认看过原图后才将对应条目的 `viewed` 设为 `true` 并更新 `access`。图号和 DOI 或 URL 共同用于去重。`init` 还支持 `redesign`、`optimize` 和 `edit`。只改标题时无需完整调研，也不必强制生成设计档案。

### 4.3 怎样判断一条箭头能不能画

| 证据类型 | 示意 | 实际处理 |
|---|---|---|
| `fact` | 模型确认导体位于磁体内侧 | 用已知径向次序画结构 |
| `derived` | 已知观察端与角度定义，计算箭头在图面上的方向 | 随图保存定义、转换和角度表 |
| `schematic` | 为了易读，将传感器放在主链下方 | 不解读为设备的真实安装位置 |
| `unknown` | 没有磁化角、局部场解或控制器参数 | 不猜测，暂略箭头或数字并列明待核项 |

完成复核后，记录可以汇总为可阅读的 Markdown。先用仓库中填好的记录试跑。

~~~powershell
python scripts/study.py report docs/examples/record.json work/example-review.md
~~~

[完整 JSON 记录](docs/examples/record.json) · [生成的阅读与设计报告](docs/examples/review.md) · [文献工作方法](references/research.md)

<a id="control"></a>
## 5. 案例一　控制系统框图

**先核对“谁连到谁”，再决定“放在哪里”。** [参数文件](assets/feedback.example.json)将信号关系、位置与视觉样式分开保存。这样可以在改布局后重新检查每条路径。

![反馈比较点、转速取样点和负载端口的局部放大](docs/images/detail.png)

*图 2　比较点下方是负反馈输入。取样点由单独的实心节点标记。负载箭头进入电机模块，不接入速度给定端。*

### 5.1 读懂一个节点和一条回路

下面截取参数文件中的关键字段。运行时使用完整文件。

~~~json
{
  "nodes": {
    "sense": {
      "label": "Speed sensor",
      "color": "measurement",
      "ports": {"E": "in", "W": "out"}
    }
  },
  "layout": {"sense": [85, 41, 28, 11]},
  "edges": [
    {"id": "return", "from": "sense.W", "to": "sum.S",
     "label": "Measured speed", "color": "feedback"}
  ],
  "routes": {
    "return": {"via": [[23, 41]], "at": [47, 37]}
  }
}
~~~

- `sense` 是稳定对象名，`E` 和 `W` 分别是东侧输入与西侧输出。矩形中心为 (85, 41) mm，宽 28 mm，高 11 mm。
- 西侧输出为 (71, 41) mm，经过 (23, 41) mm，最后指向比较点的南端 (23, 25) mm。`at` 是标签位置。
- 几何坐标以画板左上角为原点，向右为正 x，向下为正 y。字号、线宽、箭头尺寸用 pt。
- 可用 `rect`、`ellipse`、`dot` 与不显示的边界 `terminal`。每侧至多一个端口，复杂分叉用显式节点。连线交叉不自动建立分支。

生成器会检查未连接端口、方向、重复输入、越界坐标、重复 ID、非正交折点、模块重叠和穿框连线。它无法判定系统稳定性、标注是否碰撞或控制规律是否合理。移动模块时同步调整 `routes` 和 `annotations`，再看导出图。

### 5.2 在自己的项目中复用

~~~powershell
Copy-Item -LiteralPath assets/feedback.example.json -Destination work/my-loop.json
# 用编辑器修改新文件的 source、节点、布局、连线与标注
python scripts/diagram.py work/my-loop.json work/my-loop-plan.json
# 确认计划后执行
node scripts/render.mjs work/my-loop-plan.json work/my-loop-v01
~~~

`source` 写入研究资料的定位信息。`example` 标记是否仍是示例，只有与真实来源核对后才改成 `false`。脚本会保留输入参数，便于对比后续版本。

<a id="ring"></a>
## 6. 案例二　参数化磁环与磁化方向

<p align="center"><img src="docs/images/ring.png" width="740" alt="16 段磁环，磁化方向、背铁、磁体、气隙与导体都可独立编辑"></p>

*图 3　16 段教学示例。图中的 M 表示磁化矢量，颜色用于区分材料。白色内孔由白色路径构成。需要透明内孔时应改用复合路径。*

~~~powershell
python scripts/ring.py assets/ring.example.json work/ring-plan.json
$ring = Get-Content -Raw -Encoding utf8 work/ring-plan.json | ConvertFrom-Json
$ring.angles_ccw_deg | Format-Table
# 核对角度与径向次序后再新建
node scripts/render.mjs work/ring-plan.json work/ring-v01
python scripts/audit.py work/ring-v01 work/ring-audit.json --width-mm 107.85
~~~

| 参数 | 示例 | 需要注意 |
|---|---|---|
| `segments` | 16 | 磁体数量不能单独决定磁化阶次或强场侧 |
| `magnet_inner_radius_mm` / `magnet_outer_radius_mm` | 19 / 28 | 均为半径，避免误用直径 |
| `back_iron_mm` / `air_gap_mm` / `conductor_mm` | 4 / 2.5 / 4 | 本模板中由外向内为背铁、磁体、气隙、导体、内孔 |
| `segment_gap_deg` | 0.9° | 段间角缝与径向气隙分别管理 |
| `first_center_deg` | 0° | 第 1 块中心从 +x 起算，逆时针为正 |
| `magnetization` | 带符号阶次 2，相位 0° | 可换成每块的 `global_deg` 列表。没有方向依据时设为 `null` |
| `scale` / `font_pt` | 1 / 9 | 分别控制几何缩放和文字大小 |

在样例采用的圆柱 Halbach 约定下，全局磁化角 α = (1 + p)θ + δ。相邻块中心相差 22.5°，因此第 2 块的磁化角为 67.5°。若资料采用其他坐标约定，先换算再输入。不要把这一表达式套到任意磁环上。详见[参数和角度约定](references/geometry.md)。

<a id="edit"></a>
## 7. 案例三　只改一个对象

![功率级文字修改前后，连接和文本中心锚点不变](docs/images/edit.png)

*图 4　在新建的示例文档中执行一次命名更新，然后按 UUID 对比前后两次检查记录。45 个对象中有 44 个记录完全一致，只有 `text-drive` 的文字、文字运行信息及外接框发生变化。*

在一份新计划顶层加入 `edit`，可在同一个新建文档里验证更新。已有 AI 文档使用下一段的定点编辑流程。

~~~json
{
  "edit": [
    {"op": "update", "name": "text-drive", "text": "PWM drive"}
  ]
}
~~~

1. 确认文件全路径、画板、保存状态与目标文档 ID。默认先制作独立副本，保留未保存的用户编辑。
2. 获取目标对象的 UUID、名称、父层、文字和样式。名称不唯一时用 UUID。
3. 对指定更新做预检，再用唯一请求编号执行。不要把原图重新送入新建生成器。
4. 检查目标及其关联对象。文本居中时，字数改变会改变外接框左边界，应核对中心位置与基线。
5. 将副本保存为新版本。跨文档核对时，用唯一名称和图层路径辅助匹配。

详见 [Illustrator 操作与出错恢复](references/illustrator.md)。

<a id="palette"></a>
## 8. 配色与灰度检查

![Bright、Pale、Light、batlow、roma、romaO 六组方案，由仓库色表生成](docs/images/palette.png)

*图 5　仓库内有 18 套配色记录。这里展示其中 6 套的典型使用方式。实际取值请读 [色板目录](assets/配色_assets/palette_catalog.json)，避免从预览图取色。*

| 需要表达的量 | 适合的方案 | 实用规则 |
|---|---|---|
| 多个无序工况 | Bright、Muted、High-contrast | 固定工况与颜色的关系，同工况实验点和仿真线用标记区分 |
| 版面分区 | Pale | 使用浅色填充配深色字，保留轮廓 |
| 材料类别 | Light、Muted | 同一材料跨子图保持一致，方向用箭头单独编码 |
| 温度、损耗、磁密模值 | batlow | 主体是连续量，标明单位和范围 |
| 相对基准的偏差 | roma | 明确参考中心，检查色条映射与物理含义 |
| 完整周期的相位、方向角 | romaO | 核对角度基准和周期接缝 |

三套连续或循环色表各保存了 256 行 RGB 值。其他连续方案可能只记录插值锚点。详细规则见[科研配色](references/palette.md)，预设值见 [palette.json](assets/palette.json)。

### 8.1 为什么还要看灰度图

![彩色闭环示例转为灰度，反馈路径与负载仍通过不同走向、箭头和文字区分](docs/images/feedback-gray.png)

*图 6　深青反馈线与紫红负载线的 ΔL\* 约为 8.7。示例保留了不同位置、走向和文字标签，便于灰度阅读。若两条曲线在相同位置交叠，建议再增加不同线型或标记。*

~~~powershell
python scripts/audit.py work/loop-v01 work/bright.json --width-mm 164 --colors bright
~~~

使用 `--colors bright` 检查预置七色，用 `--colors '#4477AA' '#228833'` 检查实际前景色，必要时设置 `--background '#FFFFFF'`。命令按传入的颜色列表计算，不从成图中自动分割所有颜色。Bright 七色在白底上有 3 色触发对比度低于 3 的提示，21 个颜色对中有 6 对的明度差小于 10。这些数值用于提醒复核，与色觉缺陷模拟和期刊硬性标准分开处理。

<a id="data"></a>
## 9. MATLAB、仿真云图与数学公式

### 9.1 把已有 MATLAB 图交给 Illustrator

先在 MATLAB 中确认目标图句柄 `fig`。以下代码假设当前目录为仓库根目录，`note` 需要换成真实说明。

~~~matlab
addpath(fullfile(pwd, 'scripts'))
note = "来源文件、数据列、单位、工况及处理步骤";
export_matlab_panel(fig, fullfile(pwd, "work", "panel-v01"), note);
~~~

[导出脚本](scripts/export_matlab_panel.m)保存 FIG、PDF、SVG、PNG、来源说明和可提取的 Line 坐标表。坐标表描述已绘制的数据，不能代替原始实验表。误差棒、散点、曲面、隐藏对象及缺失值需要单独复核。保留数据处理脚本与原始工况标签。

### 9.2 多面板云图

把各面板的场量、单位、工况、截面、视角、时间索引、变形倍率和色标上下限列成表。对比相同物理量时尽量在数据端设定统一尺度。若只有带色标的图片，保留原始像素与色条，不能通过直接替换色条让两组结果显得可比。

例如成品宽度 180 mm，两侧各留 5 mm，列间距 4 mm，双列的面板宽度为 (180 − 2 × 5 − 4) / 2 = **83 mm**。若某面板原图宽 980 px，有效分辨率约为 980 × 25.4 / 83 = **300 PPI**。将整张组图导出为 600 dpi 不会增加原面板的细节。

### 9.3 公式

短变量优先用活动文字，检查希腊字母、斜体、上下标和单位。复杂公式保留 [TeX 模板](assets/formula.tex) 与源式。若用 LaTeX2AI，实测插件可重新打开并编辑公式后再标为可回编。只保留 PDF 和 TeX 时，需要重新编译源式。更多限制见[数据、场图与公式](references/sources.md)。

<a id="quality"></a>
## 10. 交稿之前看什么

### 10.1 先换算成品字号

![同一张 164 mm 宽控制图等比缩到 89 mm 后的字号对比](docs/images/scale.png)

*图 7　按两种成品宽度等比例展示。网页会再次缩放图片，图中数字依据源文件与排版宽度计算。*

~~~powershell
python scripts/audit.py work/loop-v01 work/audit-89.json --width-mm 89 --min-pt 7
~~~

[164 mm 检查结果](docs/examples/audit.json)与 [89 mm 检查结果](docs/examples/single-column.json)使用同一份导出文件。9.5 × 89 / 164 ≈ **5.155 pt**，触发字号提醒。可将控制回路折成上下两行，重新设置字号和模块间距，随后再次导出。单纯提高 PNG 分辨率无法解决文字太小的问题。

| 检查项 | 自动检查能说明什么 | 还要看什么 |
|---|---|---|
| 原生对象 | 连接器汇报名称、类型、图层、边界等 | 组内路径、字形、箭头和真实编辑效果 |
| PDF | 页数、首页尺寸、可提取文字与字体、图像实例、缩放后字号 | 文字错位、线宽、裁剪、其他页面和期刊规范 |
| SVG | viewBox、文字对象与图像元素数量、简单文本字号估计 | CSS、嵌套变换、转曲、替代字体和导入差异 |
| PNG | 像素宽高、DPI 元数据和排版有效 PPI | 最小源图分辨率、局部清晰度与色彩转换 |
| 科学核对 | 脚本可检查记录缺项及部分结构错误 | 原始数据、方向、参考系、单位与实验结论 |

`audit.py` 默认寻找 `figure.pdf`、`figure.svg`、`figure.png`。检查 MATLAB 输出可改用 `--stem panel`。`--dpi` 默认为 600，`--min-pt` 默认为 7，按期刊要求调整。若只有部分格式，报告会列出未能检查的文件。PDF 只深入检查第一页。复杂 SVG 无法可靠估计时返回空值，需用渲染结果和原始排版复核。

### 10.2 一次完整复核

- [ ] **全图**　确认主次、阅读顺序、留白、视图方向和子图编号。
- [ ] **局部**　放大检查端口、负号、角度、箭头、引线、剪切、缺字与小数点。
- [ ] **成品**　按目标物理宽度检查文字和线宽，复核灰度与色觉可辨性。
- [ ] **依据**　对照尺寸、工况、单位、原始计算与图例。标明示意范围。
- [ ] **编辑**　检查 AI 原生对象与文字，转曲版另存，保留源参数和数据。
- [ ] **修订**　修正具体问题，重新导出，并记录仍然无法确认的内容。

### 10.3 评分和经验记录

| 维度 | 分值上限 | 评价依据 |
|---|---:|---|
| 科学准确性 | 30 | 来源、结构、方向与数据含义 |
| 视觉设计 | 25 | 阅读顺序、信息层次、布局与辨识度 |
| 出版规范 | 20 | 目标尺寸、字号、格式和具体期刊要求 |
| 完成度 | 15 | 交付范围、复现材料与复核记录 |
| 可编辑性 | 10 | 图层、命名、路径、活动文字与源式 |

这是项目内部的主观评价。由实际复核者填写分数和理由，脚本检查记录、汇总并保留限制。科学状态为 `pending` 或 `fail`、证据缺失、评分越界或未完成三尺度检查时，不汇总总分。分数不代表期刊认证。

把设计经验随项目保存，分类为 `experimental`（待验证）、`project`（仅限本项目）或 `verified`（随附验证证据和适用范围）。换材料、软件版本、色彩配置或成品尺寸后重新核对。详细规则见[质量检查](references/quality.md)。

<a id="troubleshooting"></a>
## 11. 常见问题与故障恢复

| 现象 | 优先检查 | 处理 |
|---|---|---|
| 找不到技能 | 技能目录下是否直接包含 `SKILL.md` | 排除多层解压目录，重新开启对话，用完整技能名显式调用 |
| 找不到连接器 | `codex mcp get illustrator-local` 的名称与状态 | 检查安装目录是否移动，先做连接器握手测试 |
| 服务已注册但没有画图 | Illustrator 是否启动、是否有弹窗、是否能读取文档 | 先解决启动或字体问题，再做新文档小样 |
| `Use the configured Codex tools directly` | STDIO 类型、参数数量、工具权限与 SDK | 通过会话中的已授权 MCP 工具操作，保留原有权限范围 |
| `Missing font` | 字体 PostScript 名和字形覆盖 | 查询实际字体，更新参数，复核换字体后的文本宽度 |
| `Unconnected ports` 或 `Wrong side of port` | 端口方向、末段走向、折点坐标 | 修正节点或路径，不要仅靠移动箭头制造连通外观 |
| 同名文件或目录已存在 | 上次是否已生成部分结果 | 先核对现有文件和回执，确认后使用新的版本名 |
| `audit.py` 返回 2 | JSON 中的 `incomplete` | 核对文件名、依赖和文件完整性。一般提醒在 `findings`，配色在 `palette_hints` |
| `study.py report` 返回 2 | 报告末尾的缺项和科学核对结果 | 补齐真实依据后输出新的报告，不能用虚构信息填空 |
| SVG 字看起来偏小 | 是否只有 viewBox、是否经缩放或 CSS 变换 | 结合成品宽度与 PDF 读数核对，避免一律按 0.75 倍换算 |

**连接超时或只画了一部分时，先停止写入。** 查看输出目录中的 `events.jsonl`，对照最后一次写入的 `requestId`，用 `illustrator_task_status`、`illustrator_documents` 和 `illustrator_inspect` 核对实际完成的步骤。批处理可能已经部分生效。确认应用空闲并处理差异后再恢复连接，仅补做未完成部分。保留用户已有文件和未保存的修改。

<a id="development"></a>
## 12. 复现与开发

### 12.1 仓库导航

| 入口 | 作用 |
|---|---|
| [SKILL.md](SKILL.md) 与 [agents/openai.yaml](agents/openai.yaml) | 技能触发条件、模式、执行策略与界面提示 |
| [study.py](scripts/study.py) | `init` 建立记录、`search` 查询文献候选、`report` 汇总检查 |
| [diagram.py](scripts/diagram.py) 与 [ring.py](scripts/ring.py) | 参数校验，生成原生绘图计划 |
| [render.mjs](scripts/render.mjs) | 调用已配置的 MCP，只新建文档 |
| [audit.py](scripts/audit.py) | 对照排版尺寸检查导出文件和指定配色 |
| [references](references) | 文献、工程图种、几何、配色、数据、Illustrator 与质量指南 |
| [assets](assets) | 两种输入示例、公式源、配色与许可 |
| [docs/examples](docs/examples) | 已填好的读图记录与实际检查数据 |
| [tests/test_v2.py](tests/test_v2.py) | 无需启动 Adobe 软件的回归测试 |

### 12.2 本地运行

~~~powershell
python -m unittest discover -s tests -v
node --check scripts/render.mjs
~~~

离线测试覆盖端口方向、漏接、重复输入、穿框、越界、单标签差异、磁化角、灰度、字号换算、记录缺失与科学核对失败等情况。测试不访问 Crossref，也不写入 Illustrator。完整验收还需执行第 2 节实机绘制、打开预览并查看最终文件。

### 12.3 2.0 实测样例

| 样例 | 计划与实机记录 | 导出结果 |
|---|---|---|
| 闭环框图 | 29 条操作，45 个检查对象，14 个原生文字框 | 164 × 51 mm，SVG 保留 14 个文字对象 |
| 分段磁环 | 50 条操作，84 个检查对象，16 块磁体 | 107.85 × 74 mm，SVG 保留 5 个文字对象 |
| 功率级标签更新 | 比较同文档前后 45 条对象记录，唯一变化对象为 `text-drive` | 已导出更新后的 AI、PDF、SVG 与 PNG |

箭头会产生组和子路径，所以检查对象数可多于计划操作数。以上均为特定样例的实测数据。其他图种仍要单独验证。

### 12.4 来源与使用范围

- [Illustrator MCP](https://github.com/changhaozhang663-shaxia/codex-science-figure-mcp) 提供原生对象操作能力，安装和适配情况以对应版本为准。
- 文献候选查询使用 [Crossref REST API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/)。请尊重论文及其配图的访问和使用条件。
- 分类和背景方案参考 [Paul Tol 的配色资料](https://sronpersonalpages.nl/~pault/)。batlow、roma 和 romaO 来自 [Fabio Crameri 的 Scientific colour maps](https://www.fabiocrameri.ch/colourmaps/)。仓库保留 [cmcrameri 元数据](assets/配色_assets/cmcrameri_METADATA.txt)和[对应许可](assets/配色_assets/cmcrameri_LICENSE.txt)。
- 本文插图由示例参数、Illustrator 实际导出和仓库配色数据生成。第三方论文原图、学习资料包和未公开研究文件均不随仓库分发。
