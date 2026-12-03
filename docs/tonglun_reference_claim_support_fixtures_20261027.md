# 主张与引文对应的16条构造夹具

[审核材料](../data/processed/tonglun_reference/research_reviews/claim_support16_20261027_001/README.md)包含229快照新增4单元的4份真实检索证据包、16份手写响应及32个空评阅槽。全部响应是同一助手有意编写的夹具，不是模型输出、自然问题集或独立语义评分。

[协议](../data/processed/tonglun_reference/rag/claim_support_fixture_protocol_20261027_001.json)先冻结，再运行；每单元构造4种主张：

| 主张类型 | 夹具数 | 逐字检查 | 同一助手参考判断 |
|---|---|---|---|
| 未批准快照含该引句 | 4 | 4通过 | 只支持关于快照文本的窄陈述 |
| 教材原印已是编校后的拼写 | 4 | 4通过 | 与原页/原转录的旧拼写冲突 |
| 全单元已独立专家审定 | 4 | 4通过 | 引文不支持审批声明 |
| 规则在所有时期/语境均成立 | 4 | 4通过 | 引文不支持普遍化结论 |

16/16通过只说明引句逐字存在，不能称生成准确率，也不能据12个构造负例宣称模型错误率75%。参考标签也尚未独立审定，材料未盲化。

对第二类引用显式补上claim_origin=original_transcription时4/4拒绝；只在中文主张中说“原印”、引用仍默认snapshot_text时则通过。这区分了字段声明的检查与自然语言主张的语义审核，不能把前者叫作后者。[夹具运行记录](../data/processed/tonglun_reference/reviews/claim_support_fixtures_verification_20261027_001.json)保存全部引句页定位。

[评阅结构检查](../data/processed/tonglun_reference/reviews/claim_support_forms_verification_20261027_001.json)重放16条协议、证据包、响应及来源，32槽全空，6类错误输入拒绝；同一人不能填写两个自称独立的槽。测试中的虚拟身份只用于负向夹具，未保存为真实评分。

审核者需另存署名副本，阅读原PDF与完整上下文后选supported/contradicted/insufficient/cannot_judge并说明理由。工具不能认证专家身份、独立性或一致率。该32槽属于构造主张审核，原139项内容评阅的278槽不变，二者不得混合统计为完成量。
