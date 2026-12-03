# 历史外证引用关系与当前使用边界

本表读取冻结方案的external_evidence字段：30条外证、119条历史建议，得到54条引用边，涉及28个外证ID和50条建议。缺失来源ID为0。边数不是独立证据数、原页阅读量或论文样本量；未列入该字段的隐含引用不在本表覆盖内。

[机器关系图](../data/processed/aspect_reference/reviews/legacy_source_reference_graph_20261029_001.json)与[CSV关系表](../data/processed/aspect_reference/reviews/legacy_source_reference_edges_20261029_001.csv)保留旧定位描述，未把历史finding复制为当前认可结论。所有边均不授予来源放行或专家标签。29日前已经定位的《Холстомер》AS-EXT-002属于既有证据，本批不计新发现。

AS-EXT-003是同作者2007年后出论文，不能视为独立小说原著。它同时用于AS-TI-018和AS-TI-038，只有后者的旧署名改动在追加原作证据中明确撤回；不能整条来源一概认可或一概否定。撤回关系从普拉东诺夫纠偏覆盖层读取，不改写旧119条建议。AS-EXT-030是规范词典，适用于规范拼写，不能凭此证明具体文学原作当时的写法。AS-EXT-020仍是历史引用记录；此图不重新批准旧人物评价或译法。

对清单中具有单文件cache及cache_sha256的29项重算指纹，不匹配0项。这里只核该缓存字段，未覆盖全部render、additional_renders、分拆附件或原网页现状；指纹一致不代表内容判断正确。本批新增原页目视阅读0、独立专家评价0、来源状态升级0。

论文现用目标片段与版本注释见[12组审阅导出](aspect_reference_literary_notes_export_20261029.md)；[当前原作回查003](aspect_reference_literary_lookup_20261029_003.md)保留候选与隔离范围。本关系图只解释历史引用，不替代两者的最新逐组证据。
