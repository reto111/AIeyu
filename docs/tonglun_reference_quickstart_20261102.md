# 通论知识库：实际使用指南

可以先看下表与保存的示例，不必先阅读全部技术记录。知识库当前用于本地可溯源检索研究；找到材料、准备模型输入和已经得到回答是三件不同的事。本次只运行本地查询，真实生成仍为0。

|使用目的|本次实际结果|查看保存结果|
|---|---|---|
|默认查教材解释|问民族语、标准语与俗语，返回上册“俄罗斯民族语”和“地域方言词”两个原可用单元|[示例A](../data/processed/tonglun_reference/research_reviews/quickstart_20261102_002/A_packet.json)|
|显式查看研究候选|问词素类别与零位词缀，开放规范化研究层后返回三个单元，其中两个仍标规范化候选|[示例B](../data/processed/tonglun_reference/research_reviews/quickstart_20261102_002/B_packet.json)|
|识别资料不能提供的实测量|问近十年真实语料库中名词出现次数，虽然返回三个相关单元，但规则判定缺少外部统计证据，没有提供可发送提示包|[示例C](../data/processed/tonglun_reference/research_reviews/quickstart_20261102_002/C_packet.json)|
|查附录书目候选|不加研究标记返回空；明确选择研究后，找到Николаева同题书的上册2005、下册1985两条，年份未统一|[两条候选](../data/processed/tonglun_reference/research_reviews/quickstart_20261102_002/D_appendix_research.json)|
|追踪一段话的卷页|“民族语的典范形式是标准语”定位到上册PDF18、印刷2页；原印认证声明仍不获程序接受|[定位结果](../data/processed/tonglun_reference/research_reviews/quickstart_20261102_002/E_original_print_claim.json)、[对应归档页图](../data/processed/tonglun_reference/volume1/renders/p0018.png)|

默认范围为175；显式含编校为224，含规范化为253，两项均开为302。开关只是选择研究材料，不能使候选变成已批准内容。示例B的三个来源分别为“词素的概念”“词素的类别”“词素与形素”，并非三个单元均为默认层或均已独立复核。附录另用既有895行首轮研究查询工具，不会进入默认正文检索，也没有新增正式导入。

保存结果中的source_kind说明来源层，code是稳定单元编号，pdf_pages是PDF页，printed_pages是书页；二者不要混写。body是实际准备的材料，citation_warning保留使用限制。prompt_package不为空只表示拟输入已构造，不代表已经发送；为空也不一定是没检索到，例如示例C有相关材料但不具备统计依据。

## 需要自行查询时

以下命令在项目目录D:\AIeyu的PowerShell中运行。输出文件必须尚不存在，重跑时换一个文件名；原工具拒绝直接覆盖。`-X utf8`明确使用UTF-8，避免Windows默认编码影响俄文输出。

```powershell
.venv/Scripts/python.exe -I -X utf8 data/processed/tonglun_reference/research_exports/traceable302_local_20261101_001/rag302.py prepare --question "俄语词素有哪些类别，零位词缀如何区分？" --allow-normalized --output tmp/tonglun_my_packet.json
.venv/Scripts/python.exe -I -X utf8 data/processed/tonglun_reference/research_exports/traceable302_local_20261101_001/rag302.py validate --packet tmp/tonglun_my_packet.json
.venv/Scripts/python.exe -I -X utf8 data/processed/tonglun_reference/research_exports/traceable302_local_20261101_001/rag302.py locate --code v1.introduction.unit01 --quote "民族语的典范形式是标准语" --claim-origin original_print
.venv/Scripts/python.exe -I -X utf8 data/processed/tonglun_reference/research_exports/appendix895_preview_20261025_001/lookup.py --firstpass-research --query "Функции частиц"
```

validate核对问题、来源、范围、提示及指纹能否重放，不评判回答内容正确。locate返回所有匹配位置及来源层，original_print声明会保持不认证。要做独立语义评价，应使用预定方案与评阅材料，不能把这些命令通过当作专家评分。

本指南实际运行了九次CLI调用：三次正文准备、三次重放、两次附录查找及一次引句定位。[实测记录](../data/processed/tonglun_reference/research_reviews/quickstart_20261102_002/verification.json)及[实际参数列表](../data/processed/tonglun_reference/research_reviews/quickstart_20261102_002/commands.json)另存。这些为使用示范，包含已有开发问句和既有README示例，不增加独立实验题数。首轮001在读取附录俄文输出时发生Windows编码解码错误，未完成整批验证；002显式使用UTF-8后通过，旧工具与[失败记录](../data/processed/tonglun_reference/research_reviews/quickstart_20261102_001/failure_record.json)均保留。

若需要论文材料，优先[讨论稿003](tonglun_reference_paper_discussion_draft_20261102_003.md)与[导师包002](tonglun_reference_advisor_bundle_20261102_002.md)。新的页级窗口候选仅用于开发研究，已发现十处短锚点丢失，当前仍建议使用原整节入口。未发送教材片段、未调用收费模型、未写学生库或原转录库。
