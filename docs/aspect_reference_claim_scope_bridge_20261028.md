# 350项主张与92段局部范围的坐标桥接

对固定350项模型主张的原引句逐一重放，36项引句与92段范围材料中的33段相交，共46条关联。8条关联的引句完整包含提示词，38条的提示词在引句以外的同一段，没有部分截取提示词的情况。

这不是38项摘要错误：有的原概括已经保留限定，有的同段提示词讨论另一个例子或另一种语义关系。314项没有段落交集，也不能因此判为安全或不受支持。这是回查导航，350项并未重新做全量语义评价。

| 范围 | 可见主张 | 有范围关联的主张 | 坐标关联 |
|---|---:|---:|---:|
| 默认原ready | 119 | 9 | 11 |
| 显式包含候选 | 320 | 26 | 35 |
| 隔离，不返回 | 30 | 10 | 11 |
| 完整归档 | 350 | 36 | 46 |

本批回读36项概括和引句、33个完整原段共15135字符，逐条形成[36项范围笔记](../data/processed/aspect_reference/reviews/claim_scope_reading_review_20261028_001.json)。没有新增PDF核图，没有独立专家评分，不把几何交集解释成语义蕴含。旧目标锚在引句内与否另列；本轮关联中，没有原手选目标文本与主张引句直接重叠的情况，同段关联不能升级为直接例证支持。

[350行审阅表](../data/processed/aspect_reference/reviews/claim_scope_bridge_20261028_001.csv)保留所有原概括、引句、范围记录ID和逐项回读说明；[完整来源坐标表](../data/processed/aspect_reference/reviews/claim_scope_bridge_20261028_001.json)支持重放。项目内从任何目录运行脚本绝对路径均可；在项目根目录可运行：

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_claim_scope_bridge.py stats --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_claim_scope_bridge.py show --id aspect.ch14.s02.01:2 --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_claim_scope_bridge.py show --only-linked --include-candidates --limit 10
```

新增[1项发表限定草稿](../data/processed/aspect_reference/reviews/claim_scope_publication_proposal_20261028_001.json)：第十四章§2.1第2项转述应明确俄语结论限教材例(1)，汉译连续小句中“脱了”的“了₁”不能和其他几处一样自由略去，并保留词汇、连续语境条件。本项是范围补足，不宣称原概括全错；与[旧22项草稿](aspect_reference_publication_qualifications_20261027.md)没有重复主张，旧卡和旧草稿均不覆盖。

候选文本仍为冻结002层，普拉东诺夫署名纠偏需另查[当前版例组查询](aspect_reference_current_lookup_20261028.md)。7节来源隔离保留，本批未测自然频率、未生成新题。此桥接依赖项目文件，独立离线查92段仍用[联合离线包](aspect_reference_scope_union_20261028.md)，不要把该包误称包含本批350项桥接。

[验收记录](../data/processed/aspect_reference/reviews/claim_scope_bridge_verification_20261028_001.json)覆盖350条原引句、350条候选投影、7次CLI及5种来源或关联表改写拒绝。它验证绑定和查询范围，不认证理论或概括正确率。
