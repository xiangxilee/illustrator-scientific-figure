# S09–S11 成品核查、评价和经验

## 导出与复核

在 Illustrator 中读取目标原生对象及 preflight。核对预期图层、名称、活动文字、字体、路径、放置图、丢链、有效 PPI、细线和越界。按文档检查变更范围。AI 的 PDF 兼容层只能证明兼容视图。检查正式输出文件存在、非空、页码与画板正确。

~~~powershell
python "$skill/scripts/audit.py" proof-01 audit.json --width-mm 164 --min-pt 7 --colors '#182C40' '#225555' '#AA3377'
~~~

- 将 164 换成实际排版宽度，默认读同目录 figure.svg、figure.pdf、figure.png 和可选 plan.json。用 --stem 切换文件名前缀，--dpi 默认 600。PDF 需 PyMuPDF，PNG 需 Pillow。缺依赖、缺文件或无法解析写入 incomplete 并退出 2。仅交付部分格式时按范围解释。退出 0 仍须读取 findings 与 palette_hints。
- 比较成品宽度和画板宽度，等比缩放字号与线宽。PDF 按第一页提取文字、字体、图像实例和纸面尺寸。SVG 检查 viewBox、text、image 和简单文本的字号估算。对于 Illustrator 直接导出的无单位或 px 字号，按 字号 × 成品宽度(mm) × 72 / (25.4 × viewBox宽度)；CSS、嵌套或缩放时以渲染测量复核。不能由文字数量断言所有字形都可改。PNG 同时核对原图像素、DPI 和成品 PPI。只改元数据不会增加分辨率。
- --colors bright 检查内置七色，或传实际前景色和 --background。白底对比度 3、灰度 ΔL* 10 和 7 pt 均为筛查提示。结合填充面积、线型、轮廓和目标期刊要求判断。另查色觉差异，不把灰度检查当作色盲模拟。
- 必须查看最终文件。整图检查视觉焦点、留白、子图顺序、标注和图例。放大检查端口、箭头、正负号、路径、遮挡、文字缺字与引线。按成品尺寸查看缩图和灰度图，必要时打印打样。对照输入核对方向、数字、单位及色条。发现问题在参数或指定对象处修正，输出新版本并重查。保留未解决项。不能直接检查时写明未查。

## 记录和评分

完整设计沿用项目目录，保留可复现参数、图源记录、方案、脚本、母版、输出和复核材料。精确修改只需保存改动差异与相关检查，不必新建完整项目。使用 study.py 时填写 review.science 为 pass、pending 或 fail，basis 写适用范围和科学核对依据。views 的 whole、detail、print 记录实际观察，corrections 和 limits 记修订与限制。scores 和 reasons 按 science 30、visual 25、publication 20、completeness 15、editable 10 给分并逐项给出简短依据。未核验时留空，科学未通过不能靠其他维度补分。分数是主观内部复核，不能保证录用或宣称符合未查的规范。

rules 保存有适用范围和证据的经验。示例为 {"status":"project","scope":"本项目调速图","rule":"深青线表示测速回传","proof":"proof-01 灰度检查"}。仅限本项目用 project，待验证用 experimental。确有绘制、复核和可追溯验证材料才用 verified，保留边界条件。后续同项目按图种查阅已有记录，复核适用性后再复用。不要自动改全局技能或跨项目传播研究资料。

~~~powershell
python "$skill/scripts/study.py" report record.json review.md
~~~

该命令仅汇总填写的证据、检查项和内部自评。缺项或科学未通过返回 2 并保留待补报告。若最终自评分低于 70，重新审查设计，70–79 改进明显问题，80–89 优化细节，90 以上仍需核实期刊条件。
