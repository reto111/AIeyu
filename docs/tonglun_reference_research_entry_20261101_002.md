# 《新时代俄语通论》研究入口002：基线、候选及风险

302单元可选研究正文与原默认175保持。49编校＋78规范化研究层未批准，139条正文问题、附录5组待核及独立评阅继续保留。基线工程已完成，当前补充算法开发与来源核对，不把工程通过当语义正确率。

- [完整基线入口](tonglun_reference_research_entry_20261101.md)、[基线四范围复现](tonglun_reference_reproducible302_study_20261101.md)：原算法和全部旧结果不改。
- [论文方法/结果初稿002](tonglun_reference_methods_results_draft_20261101_002.md)、[字符回退对照](tonglun_reference_title_bigram_experiment_20261101.md)：同一302范围旧题top5为124→138，开发题62→65；参数先冻结、候选仅回退原空词查询，默认不推广。
- [20题压力检查](../data/processed/tonglun_reference/research_exports/title_bigram_stress_20261101_001/README.md)：10书外请求空返回10→1，新增9个非空检索，7个旧需求函数未阻断；没有生成答案，不能称已发生9个回答错误。候选未接prepare/validate。
- [候选便携ZIP](../data/processed/tonglun_reference/research_exports/portable_title_bigram302_archive_20261101_001/tonglun_title_bigram302_development.zip)、[候选说明](../data/processed/tonglun_reference/research_exports/title_bigram302_local_20261101_001/README.md)：项目外隔离Python重放1500候选查询和20组压力对照，20文件核验，输入覆盖及代码变动拒绝；网络/数据库/子进程尝试0，非OS沙箱。
- [17新增目标文本初读](tonglun_reference_bigram_gain_reading_20261101.md)：31885快照码位，逐条引句与页绑定；没有新原印核图或独立答案评分，不增加78规范化完整阅读。
- [因果从句位置补证](tonglun_reference_causal_conflict_20261101.md)：补既有TL-V2-050的外部参考冲突，保留原句和旧编辑，不反推作者本意。[附录2005年版次查证](../data/processed/tonglun_reference/reviews/appendix_2005_catalog_probe_20261101_001.json)未取得匹配权威卡，TLA-BIB-002继续保留；不再重复相同登录/抓取失败路线。
- [书目及前言执笔分工](tonglun_reference_bibliography_20261101.md)、[原剩余排期](tonglun_reference_completion_plan_20261101.md)。现有正文和补充段落均可交作者核对，导师讨论稿仍估2–4有效小时；139问题专业复核20–40人时为预算估计，资料等待另计。

新候选只作检索开发研究。所有150旧题、82开发题及追加20压力题均是同助手已见材料，不是独立盲测；开发题目标是否纳入分层为0/4/78/82，不能将原175层的0/82当已纳入目标召回率。

最新额度采样另读当前月份日志；旧97%是旧窗口时点，不当成本轮余额。未向OCR或生成服务发送教材正文，新增收费OCR/生成0；公共参考网页检索已单列来源。未改原PDF、原转录库、学生库、其他书库，未部署或推送。
