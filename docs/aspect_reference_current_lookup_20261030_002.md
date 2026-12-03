# 全书当前查询004：明确关系投影宽度

在查询003的所有文字、可见范围、局部语境和原件验证上，新增所存来源关系的范围说明。15条关系实际为5条整组投影、10条子片段投影，三层逐一重放；这描述的是关系投影的几何宽度，不是证据质量高低或已确认的逐句原作范围。旧003、旧采样表、旧包和原输入不回写。

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_research_lookup_v4.py stats
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_research_lookup_v4.py show --id aspect.ch02.s04.03.example.009.01 --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_research_lookup_v4.py stats --only-with-provenance --include-candidates
```

source_provenance.records[].stored_projection_scope_by_layer逐层给出整组与投影起讫、长度和whole_group_record／subgroup_record。输出另列所选层标签及“范围不是引句作品归属”提示。默认可见4关系均子片段；显式候选11关系＝10子片段＋1整组；另外4整组关系仍隔离，不能据范围标记放行。

需要特别保留的是aspect.ch02.s04.03.example.009.01：a项署报刊，b项有普拉东诺夫引句，但历史定位记录的投影覆盖整个含汉译教材组。整组相交不能认证a项也出自《Фро》，更不认证整组语言学判断。其余整组记录同样可能包含编号、署名和汉译；“来源关系有记录”不是“所投影每个字符都是原作”。

511默认、2061显式含默认、117隔离保持；局部语境筛选63／196及原字符串搜索保持，来源说明不参与文字命中。没有关系提示不证明无外证；较窄子片段也不因此认证语义、完整原句或传播方向。独立包已给同类宽度提示，可用[标准库快照](aspect_reference_portable_research_snapshot_20261030.md)。

[范围矩阵](../data/processed/aspect_reference/reviews/provenance_projection_scope_audit_20261030_001.json)、[配置](../data/processed/aspect_reference/research_query_profile_20261030_002.json)及[验收](../data/processed/aspect_reference/reviews/research_query_scope_verification_20261030_001.json)固定15条45层范围，12次目录外CLI、重签伪范围拒绝及旧三层引用字段保持。新增原页/文本修改/专家/来源放行0，不重标模型或学生数据。
