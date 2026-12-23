# 科研图配色

配色版本固定于 2026-12-10。按下述数值表选色，保留来源和版本。推荐方案与材料分配属于应用选择。

读取 [默认规则与精确色值](../assets/palette.json) 和按需读取 [色板与场景](../assets/配色_assets/palette_catalog.json)。文件名相对各自 JSON。采用 sRGB，转 CMYK 时按目标色彩配置打样。按用户指定、已有论文和图例映射、新图默认的顺序选择。跨图复用同一个类别到 HEX、线型、标记的对应表，随项目保存；局部修改只改变请求范围。方案名不认识时查目录，禁止静默回退。

- 无序类别和曲线用 Tol Bright 前七色，按 2022.10 调用顺序。黑色用于标注、坐标和有语义的基准。相同工况的实验点和仿真线用同色，前者优先离散标记，后者用线。有连接意义时配线型和稀疏标记。多于七类可用 Muted 九色或分面，少量类别可用 High-contrast。若颜色代表实际转速大小，按数值从顺序色表取色并标单位。
- 大块背景、表格、分区用 2021 版 Pale 六色，加黑字、轮廓和名称。直接读 HEX，避免用透明 Bright 或 tol_cset('pale')。结构剖面按材料用 Light 或 Muted，环形模板默认 Light 浅青磁体、橙红导体、浅灰背铁，Dark 深青箭头，黑色文字与轮廓。计划中的 parameters.colors 可按 magnet、conductor、back_iron、arrow、outline 单独指定 #RRGGBB。重新生成时将 colors 放入参数 JSON 顶层。方向保留箭头。检查最终尺寸、灰度和曲线重叠。
- 低到高的温度、损耗、磁密模值、绝对误差用 batlow。摄氏温度跨零也可用顺序色。围绕有意义参考值的有符号分量和残差用 roma。优先令范围以参考值为中心。若范围不对称，分别将下限到参考值映射到 0–0.5、参考值到上限映射到 0.5–1，色条刻度按原单位逆变换。角度本身编码才用 romaO，将角度对整周取模。
- 原始数据生成场图时读取完整 256 行色表。记录单位、色限、中心、归一化与反转，比较同一物理量的面板共用尺度。缺失值单设掩膜和图例，区分背景、零值与缺失值。已有云图保留原色条和像素，调色应回到数据端重绘，不在 Illustrator 直接替换场图颜色。
- S1 为 Paul Tol Colour Schemes issue 3.2 第 6 页，S2 为 Tol 2022.10，S3 为作者网站。S4 为 Fabio Crameri Scientific colour maps，S5 为笔记归档的 cmcrameri 2.0.2，随附元数据和 MIT 许可。Tol 连续色表的 anchors 仅是插值锚点。

## MATLAB 新图

将 skillDir 设置为本技能目录。在创建数据对象前配置新坐标轴 ax，已有图只在要求重新配色时改动。按项目映射显式指定 LineStyle、Marker 和 Color，避免绘制顺序改变类别颜色。导出脚本保持传入图形的样式。

~~~matlab
a = fullfile(skillDir,'assets');
cfg = jsondecode(fileread(fullfile(a,'palette.json')));
rgb = @(h) reshape(sscanf(strrep(strjoin(string(h),''),'#',''),'%2x'),3,[]).' / 255;
bright = rgb(cfg.qualitative.hex);
pale = rgb(cfg.background.hex);
colororder(ax,bright);
% 对场图单独选用相应文件
lut = readmatrix(fullfile(a,'配色_assets','batlow.txt'),'FileType','text');
% colormap(ax,lut)
% colorbar(ax)
~~~
