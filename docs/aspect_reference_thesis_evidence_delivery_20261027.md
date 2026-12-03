# 当前论文支撑包交付

[论文补充包](../data/processed/aspect_reference/research_exports/aspect_thesis_support_20261027_001.zip)包含76个文件、50项可重算统计、25个来源JSON，以及全卡语境查询包004。压缩文件1238152字节，SHA-256：`ce216d06b766abf4ce6f759a55b519da29a44f9a33e8ea503c47c9b7c4e4f1cd`。

[方法与当前结果](aspect_reference_thesis_current_results_20261027.md)固定教材主语料2178来源组、默认511/显式2061、隔离117，以及350主张、352次复核、1055补段。来源组、对应范围、主张和事件分别计量。旧论文42项结果和旧包保持，不把当前扩容回填旧实验。

解压后运行：

```powershell
python -B -X utf8 aspect_thesis_evidence_verify.py --root .
python -B claim_context/aspect_claim_context_lookup.py --collection claim_context show --code aspect.ch14.s01 --claim 4 --include-candidates
```

facts.json列出来源指纹与推导表达式，facts.csv为同值可读表。METHODS_AND_RESULTS.md为方法底稿；主语料正文需另用[主语料004入口](aspect_reference_inline_extension_20261026_042.md)。本包包含语境研究全文及隔离历史，不应作为学生界面访问边界。

[构建记录](../data/processed/aspect_reference/reviews/thesis_evidence_build_verification_20261027_001.json)及[隔离验收](../data/processed/aspect_reference/reviews/thesis_evidence_verification_20261027_001.json)确认50项事实复算、CSV/JSON同值、目录/ZIP一致、运行不改文件；正向控制实际拒绝包外项目读取和网络套接字。4类修改并重签外层指纹的伪造统计、重复ID、虚构独立认证、越界来源被拒绝。包内全卡集合另有11次隔离CLI与5类篡改拒绝，二者不是独立实验样本数。

本交付是可追溯教材材料和方法证据，独立专家评价仍0，未测自然语料频率、未做体学生成对照，7节来源疑点保留；工程验收不等于语言学正确率。
