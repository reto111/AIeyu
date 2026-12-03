# 独立评阅填写副本的校验与记录

现有[350卡双槽评阅空包](aspect_reference_claim_semantic_review_20261027.md)继续冻结：700行、4200个评分格全部为空。A/B仍只是预留槽，不表示已指派或完成两位专家。新增工具用于检查未来另存填写副本，当前没有新增真实评分。

1. 解压旧空包，阅读protocol.json，复制annotations.csv到包外的新文件；不要覆盖冻结原表。
2. 实际评阅者分别填写各自槽位；先不交流标签，再另记分歧及裁决。记录真实身份或研究方可追溯编号、资格、日期及是否独立填写，这些不能由CSV格式检查代为认证。
3. 先定位原主张和原引句，再查items/evidence中的补段，必要时读完整单元或要求原PDF/外文文献。来源是否支持概括与教材理论本身是否正确分别判断。
4. 部分支持、语境不足、未定和待补证均保留原代码，不强制二分。evidence_note写具体原文、原页或偏移、问题和理由；填完六格才统计为一行完整，仍不等于专家认证。
5. 用新工具检查副本，再保存实际评阅过程记录；工具不会写回评分、改变隔离或自动计算准确率/一致率。

| 字段 | 允许代码 |
|---|---|
| source_entailment | supported / partial / unsupported / undetermined |
| context_sufficiency | sufficient / insufficient / undetermined |
| scope_and_attribution | adequate / needs_qualification / misattributed / undetermined |
| publication_disposition | retain / revise / exclude / defer |
| evidence_note | 具体证据和理由，自由文本 |
| confidence | high / medium / low |

在项目根目录检查冻结原表或包外填写副本：

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/validate_aspect_semantic_annotations.py --annotations data/processed/aspect_reference/research_exports/aspect_claim_semantic_review_20261027_001/annotations.csv
```

将`--annotations`后的路径换为实际副本。工具接受部分填写，但要求保留全部700个稳定键（单元、主张号、A/B槽）；不会把遗漏行或未知标签自动修复为有效评分。返回填写格数、完整/部分/未填行数、双槽完整主张数及完整行的来源状态，身份与独立性始终标为“文件校验无法认定”。30条隔离主张只供研究审核，填表不自动批准使用。

旧空包不含助手既有判分、理由和提案，但证据仍由同一助手定向选择、来源状态和候选文本可辨认，不能称盲化实验。[本次工具验收](../data/processed/aspect_reference/reviews/semantic_review_copy_verification_20261028_001.json)只用临时合成标签检查格式和拒绝规则，合成数据不是专家结果，未保存到旧评分表，也不纳入真实完成量。
