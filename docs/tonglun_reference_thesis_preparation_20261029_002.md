# 论文准备：266单元、语段辨义及ИК-1/2规则

接续[263阶段](tonglun_reference_thesis_preparation_20261029_001.md)。当前研究快照及离线运行包266＝175原ready＋49编校未批准＋42规范化未批准，484385个Python len码位、68既有派生编辑，36仅排除元数据；显式开关175/224/217/266。原801总页、730正文页/302单元、127隔离/139待核和候选93建议保持，原库应用0、独立复核0，整体未完成。

[42阅读](../data/processed/tonglun_reference/unit_readings/normalized_fortytwo_units_20261029_001/README.md)上36下6，86530原转录码位/361教学组。新增上065语段辨义537码位/5块、056调型-1规则1707/12块、057调型-2规则981/8块，合3225码位/25块、正文编辑0。原11/7用途与28/31印刷例示边界分别保留，既有3组语段对比也保留完整标点、插入语/报道关系及追问。

语段辨义有条件；ИК-1不只陈述，ИК-2不只疑问。节目预报、问答和选择问句的混合调型编号保持，不按章节标题强制全部改为1或2。主语字形待核占位不补Он，独立教材例示不强制跨例人物指代；没有全量斜体/核位或录音认证。[结构检查](../data/processed/tonglun_reference/reviews/normalized42_structure_verification_20261029_001.json)拒绝5种范围扩张或删除变异，[全42来源重放](../data/processed/tonglun_reference/reviews/all42_reading_trails_verification_20261029_001.json)覆盖112来源页/1054嵌套绑定和6处规范化旧派生编辑。程序重放不是本轮所有旧页人工复读或语义正确率。

[266冻结检索](../data/processed/tonglun_reference/rag/normalized266_evaluation_20261029_001.json)84组16464名次＝474新算＋15990沿用。旧150目标combined仍93/117/125，normalized仍98/118/124；新三开发题combined为3/4/2、normalized为2/4/2。46开发题同助手读后编写非独立。[共享开发题变化](../data/processed/tonglun_reference/reviews/development_rank_changes_20261029_002.json)显示上052从263第5→264未入top5，265/266保持未入；没有重写问题或调整算法。普通负例8/8空、重叠负例3/8空、未纳入目标泄漏0；combined91目录目标89进top5，normalized42/42，均非自然查询效果。

[数据卡002](../data/processed/tonglun_reference/research_exports/dataset_card_20261029_002/README.md)/[论文表002](../data/processed/tonglun_reference/research_exports/thesis_tables_20261029_002/README.md)45版本/84组/原6需求行/3CSV重放通过；原302元数据/139队列逐字保持。旧150全ready只测排序竞争，6需求行仍225实验。数据卡创建时运行指纹固定263，本页补充266验收，不回写历史。

[266离线包](../data/processed/tonglun_reference/research_exports/traceable266_local_20261029_001/README.md)继承263映射，新三节重新读取原转录，266定位/68派生拒绝/509跨页短引句通过，五核心函数AST与263相同。[冻结运行验证](../data/processed/tonglun_reference/reviews/traceable266_validation_20261029_001.json)四组合各196目标（150旧＋46开发）及16负例，共784＋64＝848命中表逐项一致；508项仅查目录成员。已知60规则分类/理由与225v2相同，20已见压力题仍漏6/10、误拦2/10，不新增独立性。

[移目录CLI](../data/processed/tonglun_reference/reviews/traceable266_isolated_cli_verification_20261029_001.json)36次Python -I通过，包指纹保持；实际网络、数据库、原PDF及其他项目文件读取0，控制性禁读夹具逐次拒绝，审计钩子非OS沙箱。字面响应检查仍可放过误导的规范读法解释；原转录中的待核占位被引用，不意味着原印字形已复原。[ZIP](../data/processed/tonglun_reference/research_exports/portable266_archive_20261029_001/tonglun_traceable266_research.zip)701050字节、单根9文件SHA/CRC一致，无PDF/页图/录音/数据库，没有外发或部署。

[后续队列266](../data/processed/tonglun_reference/research_exports/next_scope266_20261029_001/README.md)保留127单元/139原注，91研究成员非批准；续ИК-3/4/5规则，其中两处既有派生编辑须与原文分记。55待证/73局部组件（重叠）、独立评分0、原PDF及学生库不改。旧上下文包诊断仍属原版本，不移算为266效果。未新增收费OCR/生成、部署、提交或推送。
