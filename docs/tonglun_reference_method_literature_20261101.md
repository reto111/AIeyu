# 通论可溯源RAG研究：方法文献与本项目的对应

本轮针对方法缺口核查8项原论文及正式发表页，读取摘要和指定方法段，不声称通读8篇、复现论文或完成系统综述。原始出版方BibTeX保留，未复制摘要正文；没有安装新框架或调用生成服务。

## 方法依据与适用边界

| 文献 | 这里采用的概念 | 本项目的边界 |
|---|---|---|
| Lewis等，2020，NeurIPS33，9459–9474 | 检索资源与生成器是不同组成部分 | 原工作使用神经检索及端到端训练；本项目固定词面检索，不称复现该模型 |
| Petroni等，2021，KILT，2523–2544 | 固定知识快照，答案表现与来源追踪分别评价 | KILT设定证据在库内；本书书外请求单列，不能借其设定省略拒答评价 |
| Gao等，2023，ALCE，6465–6488 | 引文支持覆盖和引文相关性须评价 | 原文用NLI等判断支持，本项目的连续引句定位不能直接冒称其citation recall |
| Es等，2024，RAGAs，150–158 | 回答忠实性、回答相关性、上下文相关性分开 | 论文以模型辅助评价，并有人类比较；本项目未运行RAGAs，不把规则通过当其分数 |
| Niu等，2024，RAGTruth，10862–10878 | 在真实回答中定位冲突及无依据内容，并由人标注 | 本项目合成接线夹具不是自然生成语料，同助手初读也不是双人独立标注 |
| Bender与Friedman，2018，Data Statements，587–604 | 说明材料选择、语言变体和结果可泛化范围 | 教材教学例证不等于自然会话样本或2026年使用频率 |
| Fadeeva等，2026，FRANQ，6814–6836 | 对检索材料忠实与现实事实正确是不同维度 | 本项目据书一致性不认证当代规范；未实现其不确定性方法或复用其数值 |
| Vinayaka，2026，GroundLM工作坊，732–742 | 类型化来源状态及可重放诊断；契约符合性与泛化分开 | 属近作，不能宣称本项目首次提出证据链诊断，也不据其报告值认证本地规则 |

上表内容分别依据原论文的摘要及方法段：[RAG2020](https://proceedings.neurips.cc/paper/2020/file/6b493230205f780e1bc26945df7481e5-Paper.pdf)、[KILT](https://aclanthology.org/2021.naacl-main.200.pdf)、[ALCE](https://aclanthology.org/2023.emnlp-main.398.pdf)、[RAGAs](https://aclanthology.org/2024.eacl-demo.16.pdf)、[RAGTruth](https://aclanthology.org/2024.acl-long.585.pdf)、[Data Statements](https://aclanthology.org/Q18-1041.pdf)、[FRANQ](https://aclanthology.org/2026.findings-acl.338.pdf)、[ContextTrace](https://aclanthology.org/2026.groundlm-1.54.pdf)。

## 可用于论文的定位说明

检索增强方法引入显式外部资源，给知识来源提供可追查的对象；检索质量、回答质量和来源追踪仍应分别评价。Lewis等的RAG与KILT为这种分解提供方法背景，但本研究是俄中双语教材的固定词面检索及来源处理，不使用其神经检索训练流程。[Lewis等，2020](https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html)、[Petroni等，2021](https://aclanthology.org/2021.naacl-main.200/)

引文可定位只是可核验的前提。ALCE将引文支持质量作为独立评价对象，RAGAs区分多个质量维度，RAGTruth则用人工跨度标注检查来源与生成之间的不一致。因此，本研究保留机械字面/来源检查与人工主张支持判断的分界，不把书中字串出现当作推理成立。[Gao等，2023](https://aclanthology.org/2023.emnlp-main.398/)、[Es等，2024](https://aclanthology.org/2024.eacl-demo.16/)、[Niu等，2024](https://aclanthology.org/2024.acl-long.585/)

材料身份同样限定结论：Data Statements支持对选材和语言情境作明确说明；FRANQ明确区分忠实性与事实性，近期ContextTrace也分别处理主张支持、来源状态及诊断。由此，本项目适宜把贡献定位为教材版次、原转录/编辑快照、原页证据及未决问题的领域化整理和失败分析，不把这些基本区分本身宣称为首创。[Bender与Friedman，2018](https://aclanthology.org/Q18-1041/)、[Fadeeva等，2026](https://aclanthology.org/2026.findings-acl.338/)、[Vinayaka，2026](https://aclanthology.org/2026.groundlm-1.54/)

以上是结合文献对本研究的定位建议，不是文献作者对本项目的认可，也不证明本项目的总体正确率。教材片段、开发题、原139问题及独立评价仍须按实际范围报告。未来若使用自动语义评估，应先在本书俄中材料上验证，不直接搬用其他语种、任务或评阅设置的可靠性结论。

## 引用与阅读记录

[8条原始出版方BibTeX合并](../data/processed/tonglun_reference/research_reviews/rag_method_literature_20261101_001/publisher_metadata_8.bib)、[逐项阅读范围](../data/processed/tonglun_reference/research_reviews/rag_method_literature_20261101_001/reading_record.json)、[元数据核验](../data/processed/tonglun_reference/research_reviews/rag_method_literature_20261101_001/citation_metadata_verification.json)可供作者导入与核对。此文件没有按学校格式排版。

GroundLM条目的DOI按出版方原值保留，解析器本次不可访问，未擅自补上其他ACL条目常见的v1段；正式定稿前应核对，当前可使用已访问的ACL正式页面。引用文件是原始元数据，不等于所有DOI已验证解析。

[方法结果底稿002](tonglun_reference_methods_results_draft_20261101_002.md)、[方法增补](tonglun_reference_methods_addendum_20261101.md)、[问题复用台账](tonglun_reference_question_reuse_registry_20261101.md)分别记录本项目已经完成的工作与材料限制。
