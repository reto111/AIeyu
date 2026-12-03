# 《现代俄语体学》真实试验50处引文的页级回查001

2026-11-01，沿用语法知识库的页级引文流程，对既有真实模型响应的全部50处引用完成来源追踪和所引字词核图。没有新增模型调用，没有改写原始响应、教材转录、研究纠偏层或既有语义评分。

## 可交付材料

- [离线阅读附件ZIP](../data/processed/aspect_reference/research_exports/aspect_pilot_quote_pages_20261101_001.zip)：35文件、6,525,857字节；含50行中文CSV、逐条阅读索引、25页原图及1张放大图、追踪与核验记录。
- [展开后的阅读索引](../data/processed/aspect_reference/research_exports/aspect_pilot_quote_pages_20261101_001/README.md)、[CSV](../data/processed/aspect_reference/research_exports/aspect_pilot_quote_pages_20261101_001/quotes.csv)。
- [全部追踪记录](../data/processed/aspect_reference/rag/fidelity_pilot_20261101_001/page_quote_trace001/locations.jsonl)、[汇总](../data/processed/aspect_reference/rag/fidelity_pilot_20261101_001/page_quote_trace001/summary.json)。
- [13组来源与边界检查](../data/processed/aspect_reference/reviews/pilot_quote_trace_verification_20261101_001.json)、[同助手核图记录](../data/processed/aspect_reference/reviews/pilot_quote_visual_reading_20261101_001.json)、[附件检查](../data/processed/aspect_reference/reviews/pilot_quote_page_export_verification_20261101_001.json)。

附件SHA256：`a75835acaa45fdcc46f0f994b71e6cd369c8b5e38120d2812e9ba695c575a133`。附件供人工阅读，未附完整研究库及原始请求响应，不声称可以脱离项目重跑全部来源算法。完整实验材料仍用[评阅包003](aspect_reference_fidelity_review_package_20261101_003.md)；需要不含本轮助手评分的材料使用[中性评阅包002](aspect_reference_neutral_review_20261101_002.md)。

## 分母与结果

| 来源层次 | 引用次数 | 核对结果 |
|---|---:|---|
| 归档页转录连续字串 | 41 | 逐条对照所列原页，所引字词可见；排版、换行和Unicode字形坐标不据此认证 |
| 当前研究层纠偏 | 1 | 原署名Б. Полевой，当前层为А. Платонов，明确保留差异 |
| 研究元数据 | 8 | 来自来源记录的元数据字段，没有原印引文位置 |
| 合计 | 50 | 48个不同的单元—引句组合，来自12个单元；不是50个独立事实或判断 |

42次正文引用在各自单元中均有一个当前字串位置；范围是该次实际引用的单元，不据此断言整书只有一处。元数据8次不给原印引文页。PDF页码与可见印刷页码分别保留，字符区间采用零起点半开区间。

实际核看PDF页：51、56、73—75、92—95、98—100、103、113、145—147、240、243、256—257、319、321、323、429，共25页；147页另看4倍放大图确认“行为应该发生”，未新增转录修正。这里是本次教材回查范围，不与既有224页俄文理论正文、8页英文RAG方法阅读合并，也不推算为新增唯一历史阅读页数。

## 需要保留的两类区别

`08_AS-FID-04_rag.C07`第1引文横跨PDF94—95（印刷74—75），两页共同提供字串，不能只挂第一页。`20_AS-FID-10_rag.C01`第1引文含当前署名纠偏：PDF113／印刷93原印为Б. Полевой，当前层按既有原作见证改为А. Платонов。引文其余文字和署名版本必须分别说明；字符对齐产生的6个新字符不是6项内容错误。

41处在归档转录中连续出现，仅表示字符来源连续。本次另由同一助手查看所引字词，但未逐字认证整页、未提供PDF字形坐标，也未产生独立专家评分。引文可定位，不表示它充分支持模型主张；原[论文结果004](aspect_reference_paper_fidelity_results_20261101_004.md)中的166拟判断、推理关系问题和评分限制保持原样。

## 重放与验证范围

[定位入口](../scripts/aspect_current_quote_locations.py)先校验冻结来源、当前理论配置和署名纠偏，再逐字符重放编校与纠偏，保留单元中所有精确匹配位置。原转录与页片段拼接必须一致。源字段被改、重叠编辑、过短或不存在引句会拒绝；返回的嵌套结果不能污染后续查询。插入、删除间隙、跨页、替换中未改的子串和重复位置另用合成例检查，合成例不计作教材结论或模型答对数量。

实际50处记录逐项绑定既有原始模型引用、冻结请求及实际来源并重放通过。附件逐成员指纹、50行CSV和所有索引图片链接通过检查；这不是新增专家审查，也不是完整包外运行复现。

建库与本轮助手预实验材料已经交付。真实独立评阅仍需落实人员，预留3—7日，反馈整理约半天至一个有效工作日；若11月2日实际启动，规划窗口为11月5—10日。这个日期有启动条件，整篇论文截止日仍需作者和学校安排，详见[工期004](aspect_reference_work_schedule_20261101_004.md)。
