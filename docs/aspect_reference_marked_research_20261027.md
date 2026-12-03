# 例句、来源页与教材标记联合离线查询

[下载联合回查包](../data/processed/aspect_reference/research_exports/aspect_marked_research_20261027_001.zip)：7文件、12401770字节，SHA-256为`30b5560668d0bf2f089c41e7c88d2d8645460c5dd870ba4bf31bbd9b28323177`。原样内嵌主语料004及标记侧表001两份ZIP，不覆盖旧包。系统Python即可运行，无需项目源码、PDF、SQLite、网络或API配置。

```powershell
python -B -X utf8 aspect_marked_research.py stats
python -B -X utf8 aspect_marked_research.py stats --include-candidates
python -B -X utf8 aspect_marked_research.py stats --only-marked --include-candidates
python -B -X utf8 aspect_marked_research.py show --id aspect.ch13.s04.unnumbered.007 --include-candidates
python -B -X utf8 aspect_marked_research.py show --id aspect.ch14.s03.03.unnumbered.004 --include-candidates
```

来源仍2178组，默认511、显式候选2061、隔离117。默认12组带侧表，显式45组挂52条记录；同一来源的多个标记不增加组数。侧表中另6个前置问号没有已选例组ID，其中4个隔离，不在主语料中制造新组。`--only-marked`仅过滤已覆盖的标记来源，不表示所有反例已穷尽。

`show`同时显示整例、原转录、编校候选、来源页、编号语言范围和教材标记的局部语境与限定；`search --term`沿用原整组文本字面AND，可选俄文字形匹配。标记说明不参与例文命中，没有侧表也不表示可接受。教材组数、存疑位置和自然语料发生次数分别计量。

程序向临时目录解压并在完成后清理，两份原ZIP不变。本封装固定集合，拒绝外部`--catalog`和`--markers`覆盖；需要项目内路径参数时使用独立新入口`scripts/aspect_corpus_marker_lookup.py`。旧默认入口不变。

[构建验证](../data/processed/aspect_reference/reviews/marked_research_build_verification_20261027_001.json)与[隔离验收](../data/processed/aspect_reference/reviews/marked_research_verification_20261027_001.json)覆盖16个标准库CLI场景、8次与旧检索命中ID及顺序的对照、7类异常拒绝，检查临时解压清理与原包字节一致。正向控制实际拒绝包外项目读取和网络套接字。首次本地联调发现行内组没有单元哈希字段，已改用冻结单元的完整原/候选片段重放；本报告对应修正后的实际结果。

本包侧重教材取例和标记回查；[350卡语境包](aspect_reference_claim_context_lookup_20261027_004.md)、[50项论文补充](aspect_reference_thesis_evidence_delivery_20261027.md)、[350卡独立评阅空包](aspect_reference_claim_semantic_review_20261027.md)分别交付，不声称已合入本包。独立专家0、自然语料频率及体学生成对照未完成，7节原隔离保持。
