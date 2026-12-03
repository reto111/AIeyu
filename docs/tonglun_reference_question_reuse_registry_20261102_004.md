# 问题复用台账004：窗口比较没有增加独立问题

本次在[台账003](tonglun_reference_question_reuse_registry_20261102_003.md)原十二组选定材料之外，只增加页级窗口比较这一组70条成员。新组逐条使用原默认25与编校45问题，问句没有改写。因此所盘点范围变为十三组、622条成员，仍为541个不同Unicode字符串；同文簇由7增为77，不同字符串数没有增加。

[注册表004](../data/processed/tonglun_reference/research_exports/question_reuse_registry_20261102_004/registry.json)、[分组汇总](../data/processed/tonglun_reference/research_exports/question_reuse_registry_20261102_004/group_summary.csv)、[两组重叠表](../data/processed/tonglun_reference/research_exports/question_reuse_registry_20261102_004/pair_overlap.csv)与[输入重放验证](../data/processed/tonglun_reference/research_exports/question_reuse_registry_20261102_004/verification.json)另存，不覆盖旧台账的范围和数字。

这里的成员是“指定组中的一次材料登记”，不是新的问题、模型回答或独立样本。窗口组与原默认缺口组共享25个相同问句、与原编校缺口组共享45个；其70条不是新测试集，也不与旧组相加宣称622道独立题。项目外重放同一70包只验证可复现，不再加70个问题。

比较仍用精确Unicode字符串相等，不做空白、大小写、NFC、е/ё、重音或标点归一，也不做语义去重。完全不同的字符串也可能问同一件事。程序记录十项边界检查、人工查看示例与临时开发查询没有被补成实验问题；本台账继续只盘点指定实验材料，不是所有历史工具调用的全集。

真实生成、独立问题和独立专家评价保持0，旧目录的122/127与事后按125不同问句重加权也保留各自含义。新增窗口实验支持的只是固定开发题上的对照，不据登记量扩大统计结论。
