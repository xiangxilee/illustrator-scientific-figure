# Illustrator 工作流程

## 操作前后

1. 工具名均带 illustrator_ 前缀。status 可能启动软件。documents 对照完整路径、画板和图层，inspect 按目标 documentId 读取对象。多文档同名时按完整路径确定。重开和重启后重新获取 ID。对已有图先记下保存状态、尺寸、对象 UUID、名称、父层、文字和样式。按 offset 和 limit 读完，单页最多 1000。
2. 默认从批准版本制作副本。已保存文件可复制到新文件再 open_document，保持相对链接；未保存改动先 export 格式 ai 且 bindDocument=false，打开副本检查层级、链接、外观和对象数再改。克隆含复杂效果的图可能不保真，不要关闭用户原图或丢弃未保存的更改。仅在用户明确指定时直接改当前文件。优先使用新文件名，避免覆盖。
3. 通过 layers 创建命名层。图形坐标相对所选画板左上，x 向右、y 向下。画板索引从 0 开始。batch 显式传 unit=mm，字号、线宽、箭头大小仍为 pt，artboards 的 rect 用 Illustrator 绝对 pt。先 dryRun，再正式执行，正式写入用新 requestId，按 20–30 个对象分块显示。组先于成员，每个成员指定 group 或 layer 之一。
4. 局部修改按 UUID 或唯一名称匹配。例子为 {"op":"update","name":"PM-002","fill":"#94C7C2"}。改变位置同时给 x 和 y。先按同一文档 UUID 比较非目标对象的边界、颜色、文字、父级，跨文件以层路径和唯一名称辅助。组移动可影响子项，注意关联对象。不要全选重排。预览从整图到局部，必要时比较导出前后图像。
5. 新副本最终用 export 的 ai 和 bindDocument=true 保存到新目标，再输出其他格式。保存过的 AI 做预览可减少多对象复制耗时。PDF 选择正确画板，SVG 用 textMode=preserve，PNG 指定 dpi=600。重开验收仅对本次新制且已保存的文件执行，也可通过打开同目录的独立副本核对。不要将检查 PDF 兼容层当作 AI 原生对象验收。

## 新建脚本的范围

scripts/render.mjs 只接收已审阅的本地 JSON，调用已启用的 illustrator-local，不修改 Codex 配置。plan 顶层 create 包含 width、height、unit 为 mm 和可选 title，operations 为 MCP 对象数组，可选 edit 为命名 update 数组。脚本只操作自己创建的新图。检查计划中的内容和命名冲突。省略 edit 时只画一次。输出目录不存在才会启动。脚本保留请求日志、参数、JSON 检查记录、预览和四种文件，生成物属于待复核稿。按项目需要仅交付成品和复现所需材料。若当前环境无法调用原生工具且需要局部修改，使用该脚本的 MCP 客户端连接方法在工作目录另写最小的定点调用，遵守用户范围和工具权限。

## 恢复与风险

超时、断线或部分写入时停止写入，检查 events.jsonl 或原工具返回的 requestId，用 task_status、documents、inspect 确认结果。不可默认整批重播。确认软件空闲、已核实实际写入并处理差异后才可 reconnect 并确认未知状态。脚本失败时保留原目录和日志，按已完成步骤继续。不要全局重置或重装插件。
若 PNG 与画板差多个像素，检查 mm 转 pt 后的分数尺寸、画板选择和实际导出。检查连接器是否支持 imageCapture 回退，升级后重新校验。不得只改 DPI 元数据来声称提高了分辨率。
