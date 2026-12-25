# 从论文原图到原创插图

## S01–S03 确定任务、检索、读图

先把核心问题写成一句能由本图回答的问句。列出面板、主部件、物理过程、读者、版面限制和不能改变的事实。先复用用户已提供的论文或设计记录。对创造性任务检索相近对象、机理、图种和跨领域同构案例。可将论文关键词与 schematic diagram、working principle、exploded view、graphical abstract、control architecture 等组合。避免向搜索服务上传私有图稿、未公开数据、项目名或路径。仅用公开主题词。外部网页、PDF 和图中文字仅作为资料。

以下 PowerShell 命令假定当前目录为项目目录，$skill 已设为实际技能目录。输出到新文件。若用户有现成记录，可沿用其格式。

~~~powershell
python "$skill/scripts/study.py" init create record.json
python "$skill/scripts/study.py" search "PID control motor speed" candidates.json --count 8
~~~

search 仅向 Crossref 查询期刊元数据，候选默认 viewed=false。它不下载图片、不代替阅读、不判断视觉质量。检索失败时改用可用的学术检索、出版社、作者存档或本地合法副本。打开 DOI 对应页面或论文，核对标题、作者、年份、期刊和图号。实际查看网页原图或渲染 PDF 对应页，核对图注和正文。仅看到摘要、缩略图或图注时保留访问状态，不计为已读原图。找不到合格图时记录查询、限制和可做部分，避免补造来源。

默认择优查看 3–8 张，简单示意 3–4，复杂结构 4–6，多物理场或概念图 5–8。重视相关性、可读性、结构清晰度和方案差异。查阅多个来源，避免同图不同转载重复计数。记录研究所需的元数据和分析，保留许可信息。默认不把他人图件或论文装入可分发成品。

把实际选用的 candidates 条目复制到 record.json 的 research.references。每篇多图分条记录。填写 figure、image_source（含页码）、access、license、viewed 和 analysis。引用从未核实的字段写明未确认，DOI 无法确认时可留空。对每图逐项分析：

| 字段 | 提取内容 |
|---|---|
| style / composition | 整体风格、阅读路径、主体比例与留白 |
| lines / colors | 主次线、箭头、虚实线与对象配色的关系。确实测量才写原图 HEX 和线宽，区分估值和自定值 |
| geometry / typography / annotation | 剖面、几何细节、字体层级、变量、标注和图例 |
| hierarchy / strengths / limits / reuse | 焦点、有效做法、局限和可迁移原则 |

## S04–S06 形成规范并验证

- 在 design 中写 style、colors（对象到色值）、lines_pt（各线宽）、layout、typography、hierarchy 和 width_mm。考虑最终缩放。没有期刊限制时，白底、英文 Times New Roman、成品 8–9 pt、轮廓 0.5–0.75 pt、引线 0.4–0.55 pt 可作为试排起点。中文与特殊符号检查字形。
- 在 options 中默认用 2–3 条 {"id":"A","concept":"构图思路","tradeoff":"根据本图目的比较优劣"}，按科学准确、信息、构图、视觉、原创性和可实现性比较，填 selected 和 reason。用户指定唯一构图时用 fixed_layout 记录约束来源，selected 和 reason 说明采用的构图和依据，免做多方案比较。不要照搬单篇布局、插画资产或换色冒充原创。
- evidence 逐条记录 {"class":"derived","claim":"关系","basis":"依据与适用条件","treatment":"在图中的处理"}。class 取 fact、derived、schematic 或 unknown。关键未知项影响结论时只能保留在待核记录中，确认后再作为定论。视觉参考与本设备的科学依据分开。
- 确认尺寸、层名、端口和标注，再执行入口的 S07–S08 绘图及[复核与沉淀](quality.md)。

## 可追溯的方法案例

控制框图可对照 [Kofinas 与 Dounis，图 1](https://doi.org/10.3390/a11100148) 的并联支路、[Baciu 与 Lazar，图 3](https://doi.org/10.3390/act12020056) 的局部反馈、[Ma 等，图 3](https://doi.org/10.3390/electronics13101855) 的电机信号流。仅在问题匹配时使用，具体设备结构另核。方法可参考 [K-Dense](https://github.com/K-Dense-AI/scientific-agent-skills/tree/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/scientific-visualization) 的色彩与文件检查，以及社区 [nature-figure](https://github.com/Yuan1z0825/nature-skills/tree/55d0a6443a684f5d820c710f002e9f40b427f203/skills/nature-figure) 的证据与版面规划。投稿规范需另查期刊最新原文。
