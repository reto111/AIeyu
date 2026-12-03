# 独立评阅回收后的覆盖与分歧对照

2026-11-02。为[中性评阅003](aspect_reference_neutral_inference_review_20261102_003.md)补充本地对照入口。它读取两位评阅者分别保存的副本，先核验固定证据和表格格式，再报告完整度、分歧和逐字段名义一致性，不自动选“正确答案”或覆盖个人意见。

## 当前实际状态

已分别实跑原166判断表、24响应记录表和16关系表。两位完整行数及双人完整行数均为0，所有字段的一致率和Cohen's κ均为null，不是0分或100%一致；失败响应不是可评分回答。真实独立评阅结果仍0。原始空表对照输出：

- [判断表](../data/processed/aspect_reference/reviews/neutral_blank_comparison_claims_20261102_001.json)
- [回答表](../data/processed/aspect_reference/reviews/neutral_blank_comparison_answers_20261102_001.json)
- [推理关系表](../data/processed/aspect_reference/reviews/neutral_blank_comparison_inferences_20261102_001.json)

## 填表后如何解释输出

仅当某行两位均完成所需字段，才进入该行的字段对照；逐字段还要求双方都有标签。未填的可选字段单列缺填差异，不作为双方已有标签的不一致。保留只完成A、只完成B的ID列表，避免只展示可比子集却遗漏覆盖不足。

每个字段单独给出配对数量、相同数量、观察一致率、按边际分布计算的期望一致率及Cohen's κ。没有配对时全部比例为空；边际退化使κ分母为0时κ为空，即使观察标签完全相同也不伪造κ＝1。此处为描述统计，不给显著性、置信区间或总体准确率；标签含“不适用”“不能判断”等类别，不悄悄删掉以提高数值。

输出逐项保留双方标签及理由，共识值留空，由真人另行处理。单元、主张和关系存在聚类与依赖；这些行数不是独立问题样本量，不能从高一致率推断评阅正确、专家身份或模型总体可靠。相同的自报姓名会提示交叠，但不同姓名也不认证独立性。相同输入文件路径直接拒绝，不能用同一文件冒充两份副本。

[13组检查](../data/processed/aspect_reference/reviews/neutral_review_comparison_checks_20261102_001.json)覆盖空输入、单类退化、平衡一致/独立/相反、非平凡边际、原三类空表、完整度不对称、同名、同路径及固定证据被改。所有带分输入均为临时合成夹具，不是收到专家表，也不写入交付包的原评分表。

## 本地使用

[小附件及说明](../data/processed/aspect_reference/research_exports/aspect_review_comparison_20261102_001/README.md)与[ZIP](../data/processed/aspect_reference/research_exports/aspect_review_comparison_20261102_001.zip)供放在中性包之外运行；[脚本](../scripts/compare_aspect_neutral_reviews.py)支持claims、answers、inferences三类。`--root`指向未修改的中性包003，`--a`和`--b`指向各自另存副本，`--output`必须在中性包外且不得覆盖已有文件。

它不会发消息、上传、调用模型、修改证据或学生库。当前工作只是准备评阅回收流程，没有替代真人评分；剩余工期仍按[安排005](aspect_reference_work_schedule_20261102_005.md)。
