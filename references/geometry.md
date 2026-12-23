# 几何、分层和物理约定

## 生成环形截面

从仓库根目录运行以下 PowerShell 命令。输出目录应可写且不含同名结果。

~~~powershell
$skill = (Get-Location).Path
New-Item -ItemType Directory -Path work -Force | Out-Null
python "$skill\scripts\ring.py" "$skill\assets\ring.example.json" work\plan.json
# 检查参数、角度和图层后才绘制。目标目录必须不存在。
node "$skill\scripts\render.mjs" work\plan.json work\proof-v01
~~~

复制 [示例参数](../assets/ring.example.json) 到项目后按资料修改。source 记录实际来源，example 表明是否为示例。默认拓扑由外向内依次为背铁、分段磁体、径向气隙、导体和内孔。各层同心。magnet_inner_radius_mm 与 magnet_outer_radius_mm 是磁体半径，back_iron_mm、air_gap_mm、conductor_mm 是径向厚度。scale 只影响图上几何比例。segment_gap_deg 是两块磁体间的总角缝，区别于径向气隙。不得将外转子模板直接套入内外顺序相反的设备。

- 角度均在图面直角坐标系中从 +x 向右起算，逆时针为正。first_center_deg 指第 1 块中心，从此逆时针递增编号。先确认观察端、旋转轴与导出视图。M 箭头从尾到头表示磁化矢量，不代表 B 场线。
- magnetization 为 null 时只画几何。已知每块的全局角时用 {"global_deg":[...]}，顺序与 PM-001 起的编号一致，个数严格等于 segments。局部径向角需加中心角再输入；源为顺时针坐标时先换算。
- 仅在来源采用圆柱 Halbach 约定时使用 {"signed_order":2,"phase_deg":0}。定义局部分量 (M_r,M_θ) 与 (cos(pθ+δ),sin(pθ+δ)) 成比例，因此全局 α=(1+p)θ+δ。δ 是 θ=0 时的相位，p 是带符号的阶次。不可从磁块数推定 p、δ 或强场侧。分段近似取各块中心。角度表 angles_ccw_deg 可核对首块、相邻增量和一圈闭合。脚本限制分段数大于 2|p|，更稀疏的已知结构请逐块给角度。理论约定可参照 Bjørk 等，arXiv 1409.1712，式 (1)。
- MCP 美工坐标 y 向下。端点增量为 (L cos α, −L sin α)。扇形以三次贝塞尔弧近似，控制柄长度为 4r tan(弧角/4)/3。仅用于插图。图中白色内孔是实心白色路径，有透明背景或叠加内容需求时改为复合路径或按扇区构造。样例标注为英语固定布局，检查细层、角缝、旋转和缩放后的拥挤，必要时在计划中移动标注。
- 修改几何参数后重新生成新版本；只改某个磁块时用唯一对象名或 UUID 定点更新。不要丢失已认可的人工调整。

## 其他组件按需组装

使用已有 CAD、剖面或点表建立局部坐标基准。以操作者视角注明轴向和旋向。轴或轴套用 ellipse 或闭合阶梯 path，滚动轴承用内外圈与节圆等分的滚动体表示，勿由外观猜型号。剖面线可用平行 line 组成一组再用矩形 clip 裁剪；异形截面先算直线与轮廓交点，交点排序后分段，跳过孔。尺寸线用双端 arrow 和独立界线，数值来自模型，尺寸过窄改外置。局部放大需注明比例或标为示意。

方向图先定观察端和 +z，出纸面用圆中点，入纸面用圆中叉。旋转箭头用弧采样点组成 arrow，箭头末端留足长度。磁通线、涡流和运动箭头分别命名。已知电流密度和磁感应强度可按 J × B 核对局部力密度，避免把导体受力与转子反力混淆。未提供场解时只画有依据的定性示意，不伪造磁力线密度、闭合涡流分布或云图刻度。
