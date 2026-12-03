# 候选92处、228研究快照与扩容退步

本轮已完成三处补证，当前[候选92处及来源](tonglun_reference_current92_20261027.md)为82提案/57待证。原139待核、127隔离和175 ready保持；独立复核0，整体审核仍未完成。

[228研究快照](../data/processed/tonglun_reference/research_exports/editorial228_preview_20261027_001/README.md)保留旧227全部记录，新增“词组的概念”单元原2405码位、4页完整纯文本与边界复读，只纳入列宾引文была→был一处建议。现为175原ready＋48编校未批准＋5规范化未批准，62快照编辑、397500个Python len码位；默认175、编校223、规范化180、两项228。74单元仅列排除元数据。223在此是编校层开启数，不是旧normalized223快照。

[快照检查](../data/processed/tonglun_reference/reviews/editorial228_snapshot_verification_20261027_001.json)重放来源、段落、页码及所有原待核；7次移目录CLI覆盖分层开关和正文门控。词组理论争议保留，页脚注归档插入及词内斜体不认证为原印连续字形。

[冻结协议](../data/processed/tonglun_reference/rag/editorial228_protocol_20261027_001.json)先于运行保存，[结果](../data/processed/tonglun_reference/rag/editorial228_evaluation_20261027_001.json)和[检查](../data/processed/tonglun_reference/reviews/editorial228_evaluation_verification_20261027_001.json)保留8组：原6组旧150题、16负例、127标题及7开发题沿用227，只补新1开发题；新223/228两组重新计算。1264名次记录中322新算、942沿用，不是独立题数。原始题及词面算法未改，搜索函数AST与原版保持。

| 对照 | 旧150题top1/3/5 | Q077规则题 | Q078主导词分类题 | 新词组题 |
|---|---|---|---|---|
| editorial222 | 98/121/126 | 1 | 2 | 无目标单元 |
| editorial223 | 97/121/126 | 2 | 3 | 2 |
| combined227 | 97/121/126 | 1 | 2 | 无目标单元 |
| combined228 | 96/121/126 | 2 | 3 | 2 |

新增单元提高可检索覆盖，同时造成旧目标排名退步。Q077中新增“词组概念”与规则单元的分值相同，按原有code次序排前；这条观察来自保存命中表，不推断所有退步均由同分造成。新题第1命中为原有分类单元，目标为第2。未按本轮结果调参或改题。

普通无关仍8/8空、重叠范围外仅3/8空；未纳入目标泄漏0。228纳入53个原隔离标题目标、其中51命中前5。上述是同一助手开发实验，不代表独立语义正确率；逐字引句仍不能证明主张得到充分支持。

[论文表002](../data/processed/tonglun_reference/research_exports/thesis_tables_20261027_002/README.md)提供7版本、8检索组及原6行需求规则的JSON和3份CSV，原需求规则仍针对225数据，不冒称228实验。[上一版方法底稿](tonglun_reference_thesis_preparation_20261027_001.md)冻结在候选89处/227快照，此文及新表提供接续结果，旧记录不追改。当前数据卡003及评阅空包003固定候选92处；其中快照列表到227属于创建时范围，新增228见本文。

独立专家评分、完整字形/斜体/调核、语义支持及正式生成实验仍未完成；新增收费OCR/生成0，未改学生库、其他书库或原PDF，未部署。
