# 《新时代俄语通论》当前研究入口（2026-11-01）

上下册全302单元已经具备可选研究正文、来源页和版本记录，原139问题继续待核；这是论文前期的可溯源检索研究资料，独立专家0。默认175，其余49编校＋78规范化须显式开启，不能作为已审定教材输出。

- 运行：[本地可溯源包](../data/processed/tonglun_reference/research_exports/traceable302_local_20261101_001/README.md)；可迁移文件：[离线ZIP](../data/processed/tonglun_reference/research_exports/portable302_archive_20261101_001/tonglun_traceable302_research.zip)。
- 数据范围：[302研究快照](../data/processed/tonglun_reference/research_exports/normalized302_preview_20261101_001/README.md)、[数据卡](../data/processed/tonglun_reference/research_exports/dataset_card_20261101_004/README.md)、[139问题与研究层关系](../data/processed/tonglun_reference/research_exports/next_scope302_20261101_001/README.md)。
- 论文材料：[中文方法与结果初稿](tonglun_reference_methods_results_draft_20261101.md)、[论文CSV表](../data/processed/tonglun_reference/research_exports/thesis_tables_20261101_004/README.md)、[全范围检查点](tonglun_reference_thesis_preparation_20261101_004.md)。
- 失败证据：[冻结失败与覆盖表](../data/processed/tonglun_reference/research_exports/frozen_failure_register302_20261101_001/README.md)、[46处漏检分数分解](../data/processed/tonglun_reference/research_exports/frozen_miss_scores302_20261101_001/README.md)。46个联合top5漏检中22个没有抽出词，现版保留失败及旧算法。
- 排期：[剩余工作与工时](tonglun_reference_completion_plan_20261101.md)。建库工程11月1日完成；作者整理稿约再2–4小时，若11月2日安排4小时，预计当天形成导师讨论稿。独立评价和139条内容核定另计。

解压ZIP后在该文件夹运行以下命令（需要本机Python；不联网、不生成答案）：

```powershell
python -I rag302.py prepare --question "俄语词素有哪些类别，零位词缀如何区分？" --allow-editorial --allow-normalized --output packet.json
python -I rag302.py validate --packet packet.json
python -I rag302.py locate --code v1.wordformation.ch01.unit02 --quote "нес-∅-∅/нес-л-а"
```

prepare输出检索与提示材料，不能称作模型回答；validate检查来源与固定规则，不能证明答案语义正确。去掉两个allow选项即仅用175原ready；单独editorial为224，单独normalized为253。locate保留多处命中与派生替换标记；PDF页号与印刷页号须分列，研究快照不能冒称原印。

两PDF801总页、730正文页审核记录、602792研究正文码位是不同单位；885教学组也不是自然语料次数。未接学生端、未部署或外发教材，新增收费OCR/生成0。旧历史入口保留当时版本，不当作当前范围。
