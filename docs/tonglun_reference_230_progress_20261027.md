# 230快照、070纯文本阅读与检索分母

[六单元阅读](../data/processed/tonglun_reference/unit_readings/normalized_six_units_20261027_001/README.md)保留旧五条对象，新增070“重音—节奏、语调错误的分类和原因”：上册PDF316–318/印300–302，2033码位、3页完整纯文本和边界复读。新18教学组分9词重音/增减音和9语调对照，54个数字调型/星号/重音位置另列；不加到旧235记法或603语调记号中，避免异类及重叠计数。

六单元共7488个原转录Python len码位、110教学组。070限纯文本解释检索，星号不是已认证的完整原印斜体字母范围，无音频、声学数值或理论认证；原hold和独立复核0保持。[段落与裁图检查](../data/processed/tonglun_reference/reviews/six_unit_readings_verification_20261027_001.json)重放全部组及原页绑定。

[230研究快照](../data/processed/tonglun_reference/research_exports/normalized230_preview_20261027_001/README.md)保留旧229全部记录，新增070无正文编辑；固定175原ready＋49编校未批准＋6规范化未批准、405288个Python len码位、64快照编辑，72排除元数据。默认175、编校224、规范化181、两项230；新070只有规范化层可读。[7次CLI及结构检查](../data/processed/tonglun_reference/reviews/normalized230_snapshot_verification_20261027_001.json)通过，原139待核/127隔离不改变。

[冻结协议](../data/processed/tonglun_reference/rag/normalized230_protocol_20261027_001.json)先于运行，[结果](../data/processed/tonglun_reference/rag/normalized230_evaluation_20261027_001.json)和[检查](../data/processed/tonglun_reference/reviews/normalized230_evaluation_verification_20261027_001.json)保留12组：旧10组150/16/127及9开发题沿用229，只补新题；新181/230两组重算。1920名次记录＝330新算＋1590沿用，不是独立题数。

| 组合 | 旧150 top1/3/5 | Q111重音作用 | 新070题 |
|---|---|---|---|
| normalized180 | 100/121/125 | 3 | 无目标单元 |
| normalized181 | 100/120/125 | 4 | 1 |
| combined229 | 95/121/126 | 3 | 无目标单元 |
| combined230 | 95/120/126 | 4 | 1 |

Q111新增070挤入前3，旧“重音的作用”目标从3降4；不以覆盖增加掩盖排名退步，旧Q029/Q077/Q078退步保留。普通无关8/8空，重叠范围外3/8空；230纳入55个原隔离标题目标，53命中前5，未纳入目标泄漏0。

[分母核查](../data/processed/tonglun_reference/reviews/retrieval_denominator_audit_20261027_001.json)确认旧150题恰为150不同目标、全部属于原ready（上57/下93），原175有25单元未作为正例目标。因此旧指标测的是既有目标的排序竞争，不能说它度量新增单元覆盖。新10题目标为6规范化/4编校未批准单元，均同助手阅读后编写，另列非独立开发结果。127题是目录标题探针，不是自然用户问句。

[数据卡006](../data/processed/tonglun_reference/research_exports/dataset_card_20261027_006/README.md)保持302元数据/139队列；[论文表005](../data/processed/tonglun_reference/research_exports/thesis_tables_20261027_005/README.md)9版本/12检索组/原6行需求规则及3份CSV。候选005仍93建议、83提案/55待证/1保留、73局部组件重叠；原139评阅包004不变。229离线工具及16手写主张夹具仍固定229，不冒称230运行效果；本轮没有生成或独立专家实验。
