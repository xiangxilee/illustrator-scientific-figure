# 直流电机转速负反馈框图
模式 create

## 目标

- **object**　直流电机转速负反馈框图
- **purpose**　如何从目标转速、测速反馈与负载扰动读出闭环信号流？
- **kind**　控制系统示意
- **audience**　工科论文读者
- **constraints**　仅演示信号关系，不给出控制参数、稳定性或实测性能

## 调研

- **queries**　["feedback control PID motor / Crossref 10.3390", "Fuzzy PID Control Design of Mining Electric Locomotive"]

## 参考图 1

- **title**　Fuzzy Q-Learning Agent for Online Tuning of PID Controller for DC Motor Speed Control
- **authors**　Panagiotis Kofinas, Anastasios I. Dounis
- **journal**　Algorithms
- **year**　2018
- **figure**　Fig. 1
- **url**　https://doi.org/10.3390/a11100148
- **image_source**　https://mdpi-res.com/d_attachment/algorithms/algorithms-11-00148/article_deploy/algorithms-11-00148.pdf#page=3
- **access**　已查看出版社 PDF 对应页与图注
- **license**　文中 CC BY 4.0 声明，仅记录观察，未复制图件
- DOI　10.3390/a11100148

## 读图记录 1

- **style**　彩色并联结构
- **composition**　输入在左，三路并行后汇合
- **lines**　模块外框重于连线
- **colors**　橙、蓝绿、绿区分支路
- **geometry**　矩形与圆形区分运算
- **typography**　公式置于矩形内
- **annotation**　输入输出双标注
- **hierarchy**　中央三支路突出
- **strengths**　便于拆解 PID
- **limits**　内部细节会分散整机视线
- **reuse**　只借鉴运算节点与信号标签分工

## 参考图 2

- **title**　Iterative Feedback Tuning of Model-Free Intelligent PID Controllers
- **authors**　Andrei Baciu, Corneliu Lazar
- **journal**　Actuators
- **year**　2023
- **figure**　Fig. 3
- **url**　https://doi.org/10.3390/act12020056
- **image_source**　https://mdpi-res.com/d_attachment/actuators/actuators-12-00056/article_deploy/actuators-12-00056.pdf#page=12
- **access**　已查看出版社 PDF 对应页与图注
- **license**　文中 CC BY 4.0 声明，仅记录观察，未复制图件
- DOI　10.3390/act12020056

## 读图记录 2

- **style**　黑白控制图
- **composition**　两路局部环与外环并置
- **lines**　细折线围绕结构
- **colors**　靠黑白轮廓区分
- **geometry**　方框、开关、圆形求和点
- **typography**　变量与下标密集
- **annotation**　正负号靠近输入端
- **hierarchy**　局部环内收，外反馈置底
- **strengths**　回路层次明确
- **limits**　缩印后小符号拥挤
- **reuse**　将测速回传单独排于下行

## 参考图 3

- **title**　Fuzzy PID Control Design of Mining Electric Locomotive Based on Permanent Magnet Synchronous Motor
- **authors**　Chi Ma, Baosheng Huang, Md Khairul Basher, Md Abdur Rob, Yuqiang Jiang
- **journal**　Electronics
- **year**　2024
- **figure**　Fig. 3
- **url**　https://doi.org/10.3390/electronics13101855
- **image_source**　https://mdpi-res.com/d_attachment/electronics/electronics-13-01855/article_deploy/electronics-13-01855.pdf#page=7
- **access**　已查看出版社 PDF 对应页与图注
- **license**　文中 CC BY 4.0 声明，仅记录观察，未复制图件
- DOI　10.3390/electronics13101855

## 读图记录 3

- **style**　线性模块图
- **composition**　上行驱动、下行反馈
- **lines**　细正交线与端点箭头
- **colors**　以灰黑为主
- **geometry**　矩形模块串联与分支
- **typography**　小字号英文和变量
- **annotation**　标签紧随边
- **hierarchy**　驱动链靠上
- **strengths**　主路径易读
- **limits**　多支路交叉多
- **reuse**　保留输入输出方向，用独立上方支线表示扰动
已阅并去重 3 图。

## 依据

- **class**　fact
- **claim**　此处展示的是教学模型
- **basis**　feedback.example.json 的 source 与 example
- **treatment**　无需硬件参数

## 依据

- **class**　derived
- **claim**　e 为给定转速减测量转速
- **basis**　前提为负反馈、测量量与给定同单位
- **treatment**　左侧输入为正，下方回传为负

## 依据

- **class**　schematic
- **claim**　功率级输出电压 V，负载转矩作用于电机
- **basis**　示例的有向端口表，区别于文献中的实际硬件
- **treatment**　将负载标为外部输入，分支点取样

## 依据

- **class**　unknown
- **claim**　闭环性能与控制器参数
- **basis**　无求解结果或实验输入
- **treatment**　不展示数值

## 设计规范

- **style**　低饱和分区与有向信号
- **colors**　{"ink": "#182C40", "control": "#BBCCEE", "drive": "#CCEEFF", "plant": "#EEEEBB", "measurement": "#CCDDAA", "feedback": "#225555", "load": "#AA3377", "paper": "#FFFFFF"}
- **lines_pt**　{"outline": 0.75, "signals": 0.75, "head": 4.8}
- **layout**　164 × 51 mm，前向主链上行，测量回路下行，扰动从上方进入
- **typography**　Times New Roman 9.5 pt，变量斜体
- **hierarchy**　前向通道、测量路径、扰动输入
- **width_mm**　164

## 构图比较

- **id**　A
- **concept**　展开三个 PID 支路
- **tradeoff**　可解释内部算子，但设备级信号过密，缩印不易读，且未指定实现形式

## 构图比较

- **id**　B
- **concept**　突出给定、功率级、扰动与转速取样
- **tradeoff**　可用正交路径清晰呈现闭环，省略内部调节算法

## 选择

- **selected**　B
- **reason**　用独立的负载输入、测速回传和彩色模块组织示例，不移植参考设备或论文布局。

## 科学核对

- **science**　pass
- **basis**　只核对示例拓扑。已逐条检查 9 条边、比较点符号、取样点和回传方向。

## 视觉复核

- **whole**　Illustrator 预览上主通道、扰动和测量分层可辨
- **detail**　600 dpi PNG 局部确认正负号、比较点和端口箭头
- **print**　164 mm 对应 PDF 96 dpi 等比预览和灰度缩图可辨，未做实体印刷。

### 修订记录

- 反馈与扰动灰度明度差 8.7，已通过独立路径、标签和箭头复核，保留色值。

### 已知限制

- 仅为教学示意，不用于硬件接线
- 无目标期刊。缩至 89 mm 后须重排

## 内部评价

- science　28/30　信号关系完整，未对具体设备校验
- visual　22/25　主路径清楚，两类线灰度接近
- publication　16/20　已有成品尺寸检查，未核具体期刊
- completeness　14/15　四格式和来源齐全，未做纸质打样
- editable　9/10　实机读取 14 个文本框，未跨机验证字体

## 经验 · project

- **rule**　深青回路、紫红扰动通过路径和标注冗余编码。
- **scope**　本例
- 验证记录　../images/feedback-gray.png

## 经验 · verified

- **rule**　按成品物理宽度和 viewBox 将简单 px 字号换算为 pt，与 PDF 读数相符。
- **scope**　本机本次 AI 直接导出的两张等比例、无文字缩放 SVG
- 验证记录　audit.json、ring-audit.json

## 结果

内部自评 89/100，少量优化。仅核对记录完整性，期刊要求另核。
