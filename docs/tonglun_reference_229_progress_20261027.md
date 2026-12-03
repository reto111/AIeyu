# 229快照、重复观察更正与冻结检索

本轮确认TL-SUP-20261027-001与原TL-V1-006是同一处бегемонт→бегемот提案：[更正记录](tonglun_reference_duplicate_observation_correction_20261027.md)。唯一问题仍139项、建议92处、82提案/57待证；撤销上一阶段“新增1项”和140/93计数，旧封存保留。当前278个原评阅槽有效，临时补充包的2槽不算新观察或独立评阅。

[229研究快照](../data/processed/tonglun_reference/research_exports/editorial229_preview_20261027_001/README.md)保留旧228所有记录，增加原5756码位/6页的同义词单元，两处编辑直接取原006/007。固定175原ready＋49编校未批准＋5规范化未批准，403255个Python len码位、64快照编辑；默认175、编校224、规范化180、两项229，73单元仅列排除元数据。原139待核和127隔离不解除，不担保词义、理论或完整斜体字形。

[快照检查](../data/processed/tonglun_reference/reviews/editorial229_snapshot_verification_20261027_001.json)重放完整单元所有登记、段落与页码；7次移目录CLI验证层开关。增加[新观察入账检查](../data/processed/tonglun_reference/reviews/observation_intake_verification_20261027_001.json)：先读全单元登记，再按code、正文SHA、原范围及old/new查已有编辑，真实误记匹配回006，5类错误输入拒绝；未命中也不自动创建新问题。

[协议](../data/processed/tonglun_reference/rag/editorial229_protocol_20261027_001.json)先冻结后运行，[检索结果](../data/processed/tonglun_reference/rag/editorial229_evaluation_20261027_001.json)及[数值检查](../data/processed/tonglun_reference/reviews/editorial229_evaluation_verification_20261027_001.json)保留10组。旧8组150/16/127及8开发题沿用228、只补新1题，新224/229两组重算；1590目标名次记录＝326新算＋1264沿用，不是独立题数。词面算法及目录词表不变，搜索函数AST一致。

| 对照 | 旧150 top1/3/5 | Q029 | 新同义词题 |
|---|---|---|---|
| editorial223 | 97/121/126 | 1 | 无目标单元 |
| editorial224 | 96/121/126 | 2 | 1 |
| combined228 | 96/121/126 | 1 | 无目标单元 |
| combined229 | 95/121/126 | 2 | 1 |

扩容增加覆盖同时带来另一条排名退步。上一轮Q077 1→2、Q078 2→3仍保留；未根据结果改问题或调权重。普通无关8/8空、重叠范围外3/8空、未纳入目标泄漏0；229纳入54个原隔离标题目标，52命中前5。全部是同一助手开发实验，不能推断总体语义正确率。

[数据卡004](../data/processed/tonglun_reference/research_exports/dataset_card_20261027_004/README.md)保留302单元元数据和139原待核，无隔离正文；[论文表003](../data/processed/tonglun_reference/research_exports/thesis_tables_20261027_003/README.md)包含8版本、10检索组及原6行需求规则。需求规则与225离线工具仍针对225，不冒称229运行效果。

继续原57待证/72局部组件（重叠）、整单元阅读、完整字形/斜体/调核、独立专家与语义支持评价。新增收费OCR/生成0，未改学生库、其他书库、原PDF，未部署、提交或推送。
