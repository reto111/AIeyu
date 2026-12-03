# 350张主张卡的来源知情评阅空包

[下载评阅空包](../data/processed/aspect_reference/research_exports/aspect_claim_semantic_review_20261027_001.zip)：11文件、810679字节，SHA-256为`b0b42ba4305c91f9c1ed66c5480b392971f636af2f617a4945729504e7f35cfc`。含350张原卡、100个完整原转录与候选单元、352组证据事件、1055补段，以及700行双评阅槽、4200个空格。实填与独立评价均为0。

本包面向原主张与来源支持关系的独立评阅，既有22目标语义试标及编号/行内译文评阅表分别保留，项目数不能加为独立样本数。A/B仅是两组预留槽，尚未实际指派评阅者。

1. 解压并读protocol.json，复制annotations.csv另存为新评阅文件。
2. 用单元代码及主张号在claims.jsonl定位原主张，再由items.jsonl的证据ID查evidence.jsonl；必要时读source_units.json全文。
3. 各自独立填写来源支持、语境充分性、范围与归属、发表处置、证据说明及把握程度；允许部分支持、证据不足、未定和暂缓。
4. 记录实际评阅者身份、资格和日期，再另建分歧裁决记录；当前不计算准确率或一致率。

原ready119、模型候选201、隔离30分层保留，隔离卡只用于研究审核。评阅不自动批准发布或改变查询权限。原转录一致不证明原印字形正确，需核图者仍应另取原PDF；主张受来源支持不等于所引理论已被独立证实。

包内不放助手先前的判分、理由、限定与作者措辞提案。证据由同一助手选取，原文、候选和来源状态仍可辨认，不能宣称为盲化实验。全卡查询包中的另3处书内张力补段不单列给评阅者，以免提前给出助手解释；完整单元仍保留供其自行判断。这里1055补段不含该另3处范围。

```powershell
python -B -X utf8 aspect_claim_review_packet_verify.py --root .
```

[构建报告](../data/processed/aspect_reference/reviews/claim_semantic_review_build_verification_20261027_001.json)与[隔离验收](../data/processed/aspect_reference/reviews/claim_semantic_review_verification_20261027_001.json)确认原卡字节不变、原候选编辑重放、1055补段、700行唯一键与4200格全部留空。实际禁读项目和禁网络运行通过，5类重签篡改中的虚构评分、重复评阅键、助手判分泄露、证据错绑和隔离状态升级被拒绝。工程通过不表示评阅已完成。
