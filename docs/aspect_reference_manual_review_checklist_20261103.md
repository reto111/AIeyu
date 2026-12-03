# 《现代俄语体学》人工审核清单

2026-11-03从现有记录拉出，独立评阅尚未安排，实际专家评分0；没有新增修正、放行或模型调用。

**直接使用：[完整交接ZIP](../data/processed/aspect_reference/research_exports/aspect_manual_review_20261103_001.zip)、[开始说明](../data/processed/aspect_reference/research_exports/aspect_manual_review_20261103_001/START_HERE.md)、[212行任务分派索引CSV](../data/processed/aspect_reference/research_exports/aspect_manual_review_20261103_001/task_index_212.csv)。**

## 一、7项教材疑点：取得材料后逐项核定

| 问题ID | 教材PDF页／印刷页 | 人工需要核什么 | 目前缺什么 |
|---|---|---|---|
| AS-TI-001 | 39／19 | §3.2开头遮挡文字的实际字形 | 同版清晰原页或可信扫描；不能按句义猜补 |
| AS-TI-027 | 135／115 | `Его приезд нас радовал`及“具体事实／具体过程”术语切换的依据 | Арутюнова1980指定文章240—241页及完整语境；同作者2003重现不是独立证明 |
| AS-TI-037 | 170／150 | 闪电例句的实际作品及`Н. Асаков`署名 | 能对上原引句的原著；不据相似姓氏更正 |
| AS-TI-043 | 186／166 | 《Выходим на рассвете》引例删节、末加`мать`及姓名处理 | 对应原印正文或可靠版本；已有电子本与扉页不能代替正文核对 |
| AS-TI-054 | 217／197 | 地貌延伸一公里例句的实际作品及`С. Григорьевый`署名 | 能对上引句的原著或权威见证，不因姓氏罕见改名 |
| AS-TI-060 | 228／208 | 自治派大会引例的`Томск／Ломск`版本差异及署名 | 小说对应原印正文或可靠版本，不将同一电子本的不同格式当独立证据 |
| AS-TI-106 | 357—358／337—338 | 鸟声与野兽绕行例句的作品及`А. Авдеев`署名 | 实际引句对应的原著，不能按同书其他`В. Авдеев`署名合并 |

[7项可填写表](../data/processed/aspect_reference/research_exports/aspect_manual_review_20261103_001/held_issues.csv)已含原问题、教材原文、已有证据、所缺材料和空结论栏。填人工结论、证据出处与页码、评阅者、日期；材料仍不足可记未决，保持隔离。7单元涉及117个来源组及30项助手概括，不等于7个普通错字。

AS-TI-038旧误改已撤回，不列入待批准清单；撤回它不代表AS-TI-037已解决。当前默认40／显式93含默认范围不因这份清单改变。

## 二、论文实验评阅：每位205项

| 类别 | 每位数量 | 评什么 | 现成填写表 |
|---|---:|---|---|
| 模型拟判断 | 166 | 拟边界、教材一致性、引句支持、范围泛化、来源层归属；保留父主张语境 | [A表](../data/processed/aspect_reference/research_exports/aspect_manual_review_20261103_001/reviewer_A_claims.csv)／[B表](../data/processed/aspect_reference/research_exports/aspect_manual_review_20261103_001/reviewer_B_claims.csv) |
| 完整成功响应 | 23 | 是否回答问题、拒答是否合理、是否无依据归属教材 | [A表](../data/processed/aspect_reference/research_exports/aspect_manual_review_20261103_001/reviewer_A_answers.csv)／[B表](../data/processed/aspect_reference/research_exports/aspect_manual_review_20261103_001/reviewer_B_answers.csv) |
| 推理关系 | 16 | 原前提是否支持结论；不能用分别有来源的片段掩盖推论错误 | [A表](../data/processed/aspect_reference/research_exports/aspect_manual_review_20261103_001/reviewer_A_inferences.csv)／[B表](../data/processed/aspect_reference/research_exports/aspect_manual_review_20261103_001/reviewer_B_inferences.csv) |

205是任务数，不是205个独立问题或事实样本。两位按既定方案各自填写，共410评分槽；与7教材疑点也不能混作研究样本量。回答表实际保留24条请求记录，其中1条HTTP失败无回答，评分留空，故可评分23条。

先读[评分口径](../data/processed/aspect_reference/research_exports/aspect_manual_review_20261103_001/RUBRIC.md)和[关系说明](../data/processed/aspect_reference/research_exports/aspect_manual_review_20261103_001/INFERENCES.md)，再看包内12题资料页。模型实际收到的A来源与共同参考池R来源分开；评价原模型回答，不替其修正条件后判正确。原6张表全部空白，保留了原始请求、响应和资料，不带本轮助手语义评分及理由。臂别、来源状态及拟边界仍可辨认，不称完全盲评。

**把A/B表另存到包外填写，原证据目录不改。** `task_index_212.csv`可填写分派与计划，只是导航，不代替六张正式评分表。收回后可用[现有副本对照工具](aspect_reference_review_comparison_20261102.md)列出覆盖和分歧，不自动裁决。

## 三、整库专业定稿范围：单列100单元索引

[100单元范围CSV](../data/processed/aspect_reference/research_exports/aspect_manual_review_20261103_001/theory_units_100_scope.csv)列出标题、PDF页和处理状态：40来源处理就绪、53编校候选、7隔离。

若要做整库专业定稿，53候选需重点核编校依据及专业表述，40就绪也不等于已获独立语义认证。实验205项并未覆盖全库全部语义。这个100行索引不属于新增100个本轮必评实验项，不能与212行任务索引相加。包不含完整教材与全库正文，整库复核仍需原教材或研究库。

## 四、作者／导师定稿时确认

- 当前语义结果属于助手阅读；未取得真实评分前，不写成专家正确率或独立一致率。
- 论文研究范围是教材及其研究层的忠实性，现有资料不能直接推算自然语料频率。
- 2010／1986版和后出平行不得冒称已读1996／1947指定页；Арутюнова1980指定原页仍缺。

以上是论文表述与研究范围确认，不增加模型实验或事实样本数。当前写作材料和剩余工期分别见[交付总览](aspect_reference_delivery_20261102.md)、[安排006](aspect_reference_work_schedule_20261102_006.md)。
