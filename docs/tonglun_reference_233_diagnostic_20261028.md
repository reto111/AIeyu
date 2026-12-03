# 233研究快照与问题意图诊断

232之后新增073重音—节奏方面中国口音整单元，上册PDF325–328/印309–312，原2858个Python len码位，无正文编辑。当前233为175原ready＋49编校未批准＋9规范化未批准，412996码位/64快照编辑，69单元仅排除元数据；开关175/224/184/233。旧232全部来源对象保持。

九单元规范化阅读累计15196码位、138教学组。新073为4主编号组、15子组不重复计数、4词义/语法重音对比、10目标→错误箭头、7吞音括号。e项标题иᵉ与两行ыᵉ不一致原样保留，两箭头显式标为局部不一致未解决，不认证左端为已核规范。括号元音表示作者所述被吞掉的音，不表示可任选省略。4内爆弧、146混合记法保留归档编码，不认证精确字形、音频或理论。

冻结233有18组，2934条目标名次记录＝342新算＋2592沿用，不是2934道独立题。旧150的combined top1/3/5从232的95/120/126变为95/119/126：Q111“重音起哪些作用？”4→5，Q137“中国口音怎样克服？”3→4；规范化183→184也出现同两项退步。新073开发题第1，但同助手已读后编写，非独立样本。旧150全来自原ready，仅反映既有目标排序竞争。普通无关8/8空、重叠范围外3/8空、未纳入目标泄漏0；58已纳入目录目标56 top5。

对两项已知退步另做事后机制诊断，未改算法、词表、问题或快照。冻结8个受控措辞问题后，在232和233分别执行，共16条命中表；另精确重放4条已知退步命中表并拆解20个计分记录。这些是同助手构造的诊断，不能计为独立评测。

诊断结果：

- “重音是什么？”“重音起哪些作用？”“重音错误怎样纠正？”“重音有哪些位置？”都只提取“重音”，同快照中的完整top5相同。
- “中国口音是什么？”“中国口音怎样克服？”“中国口音有哪些表现？”“中国口音为什么形成？”都只提取“中国口音”，完整top5也相同。
- 原150题只有117种词项序列；13组发生重复，涉及46题。新13开发题的词项序列各不相同。这是词项层面的描述，不能据此断言所有重复组都语义不同，或据此计算语义错误率。
- 新073在Q111上匹配叶标题及正文，正文计数达到既有上限，计分高于功能单元；在Q137上也达到词频上限，插入到原目标之前。语料增加改变文档频率和竞争文档，而算法没有利用问句中“作用”“克服”等意图区别。

论文可将其报告为闭合目录词面基线的意图区分局限及扩充后的排序竞争，不能写成语义RAG准确率，更不能把新增单元数直接解释为性能提升。未针对这些题调参，旧退步继续保留。

证据入口：

- [九单元阅读](../data/processed/tonglun_reference/unit_readings/normalized_nine_units_20261028_001/README.md)、[阅读校验](../data/processed/tonglun_reference/reviews/nine_unit_readings_verification_20261028_001.json)
- [233研究快照](../data/processed/tonglun_reference/research_exports/normalized233_preview_20261028_001/README.md)、[快照校验](../data/processed/tonglun_reference/reviews/normalized233_snapshot_verification_20261028_001.json)
- [冻结检索](../data/processed/tonglun_reference/rag/normalized233_protocol_20261028_001.json)、[实际结果](../data/processed/tonglun_reference/rag/normalized233_evaluation_20261028_001.json)、[结果校验](../data/processed/tonglun_reference/reviews/normalized233_evaluation_verification_20261028_001.json)
- [诊断协议](../data/processed/tonglun_reference/rag/intent_diagnostic_protocol_20261028_001.json)、[完整计分与词项碰撞记录](../data/processed/tonglun_reference/rag/intent_diagnostic_20261028_001.json)、[诊断重放校验](../data/processed/tonglun_reference/reviews/intent_diagnostic_verification_20261028_001.json)

候选005仍139项/93建议、55待证/73局部组件重叠；应用0、原139待核/127隔离不解除，独立复核0。数据卡与论文表20261028_001仍固定232，方法底稿002仍固定230；本页追加233与诊断，不重写旧结果。229离线工具及16手写主张夹具仍固定229。新增收费OCR/生成0，未修改其他书库或学生库，整体内容审核未完成。
