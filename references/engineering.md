# 按工程图种核实来源和表达

## 机械结构和装配

从模型、尺寸表或已标定视图取尺寸。明确投影方式、轴线、观察端、比例、剖切面及相邻件接触关系。爆炸图保持装配顺序并标清示意位移。局部放大保留索引、边界和比例。需要精确视图时优先从已验证的 CAD 或 [TechDraw](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Basic_TechDraw_Tutorial.md) 导出，再在 AI 中检查剖面线、尺寸、文字与遮挡。没有 CAD 接口时不宣称生成可制造图。参数化环形截面见[几何规范](geometry.md)。

## 电磁、涡流和运动机理

先标明主体与参考系、相对速度、观察端和正方向。区分永磁体磁化 M、磁感应强度 B 和电流密度 J，不能按磁体颜色猜 M。核对磁极、磁化相位、周期性、气隙和径向次序。磁通连续，二维截面出入面或画面截断要说明。严禁据磁力线疏密臆造 B 的数值。

导体运动电动势项用 v × B 判断，结合电势、边界与回路判断实际电流。在准静态导电区用 J × B 复核局部力，关于指定轴积分核对力矩。区分受力对象、反作用和耗散方向。楞次定律约束感应效应，不能仅从全局阻尼反推任意局部涡流路径。无场解时限于有依据的定性表达。

## 热传递与多物理场

分清热流、温度和求解器之间的数据传递。标注热源位置、体积损耗 W/m³ 与总功率 W、换热界面、边界条件和传递变量。单向传递损耗不画成温度反馈。只有模型确实更新材料参数时才画反向箭头。色图复用同一物理量、单位、色限、参考值和视角。来自仿真或 [ParaView](https://docs.paraview.org/en/latest/UsersGuide/savingResults.html) 时保存状态、网格或截面、节点或单元、时刻、变形倍率、平均方式、掩膜和色表。原图组合见[场图和数据](sources.md)。

## 控制、电路、技术路线和系统框图

先列清单，区分信号、能量、物料和依赖关系。控制图明确给定、误差定义、反馈极性、扰动、输出、采样和单位。输入与响应图按同一时间基准标注扰动及限幅，可参考 [python-control](https://github.com/python-control/python-control/tree/main/examples)。电路优先核对原理图或网表、元件引脚、参考地、节点与交叉，必要时用 [Schemdraw](https://github.com/cdelker/schemdraw/tree/master/docs/gallery) 或原 EDA 工具。技术路线按问题、输入、方法、验证与结果组织，反馈要有触发条件。

对每侧至多一个端口的正交信号图，复制[闭环样例](../assets/feedback.example.json)到项目，修改全部语义和布局后执行。脚本只生成计划，用户未确认的示例保留 example=true。节点与连线分离借鉴端口绘图与 [draw.io 工程示例](https://github.com/jgraph/drawio-diagrams/tree/dev/templates/engineering)。

~~~powershell
python "$skill/scripts/diagram.py" loop.json loop-plan.json
# 逐段核对源、端口、正负号和布局后才运行
node "$skill/scripts/render.mjs" loop-plan.json proof-01
~~~

- nodes 用稳定 ID，shape 取 rect、ellipse、dot 或不可见边界 terminal。ports 按 W/E/N/S 声明 in 或 out。edges 用 from 和 to 指向 ID.方位，分叉用显式 dot。箭头默认指向目标，arrow=false 可画无箭头的分支接入线。线段交叉不自动成节点。
- layout 各项是中心 x、中心 y、宽、高，单位 mm。routes 按边 ID 记录中间折点 via 及标签中心 at。annotations 标记正负号等，检查其实际位置，移动模块时相应更新。style 集中管理 PostScript 字体、颜色、字号、箭头和线宽。文本居中为基线近似，核对导出图。
- 生成器检查方向、缺端口、重复输入、未使用端口、越界坐标、模块包围框重叠及线穿框。不求解拓扑、稳定性和极性，也不推断缺失的线。框图同一输出有多条边时检查重叠和分支点。修改原图优先按已有 ID 定点处理，保留手调布局。

## 数据图、多面板与图形摘要

数据图核实坐标单位、统计口径、样本量、误差定义和缺失值。不能用补零、平滑或改变色限制造趋势。多面板以问题组织证据，标明各面板的独立与共用尺度。数据区对齐，编号用固定物理间距，见 [Matplotlib 示例](https://matplotlib.org/stable/gallery/text_labels_and_annotations/label_subplots.html)。图形摘要突出研究对象、方法与一项有证据的核心结果，先测试缩略图阅读顺序。用户未提供结果时只呈现研究思路并注明范围。
