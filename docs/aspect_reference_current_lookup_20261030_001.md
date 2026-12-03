# 全书当前查询003：精确片段来源提示

当前查询在原有署名纠偏、局部限制、原印标记和无星片段之外，接入已核的目标片段来源关系。教材文本、三层坐标和来源状态不变：2178组归档，默认511组，纳入候选2061组（含默认511），117组仍隔离。本工具检索教材组的文字，来源注释不参与字词命中或排序。

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_research_lookup_v3.py stats --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_research_lookup_v3.py stats --only-with-provenance --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_research_lookup_v3.py show --id aspect.ch01.s03.03.unnumbered.005
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_research_lookup_v3.py search --term "Поляна полого спускалась"
```

来源关系覆盖15个研究归档组，默认可见4、纳入候选可见11，另4组保持隔离。它们是现用14组文学作品回查加1组1990年教学概述平行；不是全部历史外证清单，也不能称15组未经改写原作引句。show/search结果的source_provenance给出每条关系的角色、目标范围、三层目标投影和原报告指纹。多作者组仅绑定已匹配片段，不把关系继承到整组。

兄弟寻找幸福一组明确标scholarly_plot_summary_parallel_not_direct_fiction_quote：教材相近措辞来自可回查的教学概述平行，而非已认证的托尔斯泰原句；直接传播未明，完整教学PDF未取，目标印刷页未冒充目视确认。《俄罗斯性格》另标小说构式与后出教学平行；其余文学对应仍保留版本限定。所有关系均不认证整组原作原句、可接受性或独立自然观察。

未被本侧表覆盖的组返回not_assessed_by_this_overlay，不能据此推断已有外证不存在或来源已核。--only-with-provenance只筛选这一已整合范围；--only-with-context继续指局部范围、标记和无星片段，默认63／显式196组，与新来源筛选分开。普通检索仍使用所选整组文本，多作者关系的target边界另看提示；如需按作品及实际目标检索，用[文学回查004](aspect_reference_literary_lookup_20261029_004.md)。

[配置](../data/processed/aspect_reference/research_query_profile_20261030_001.json)、[15组关系索引](../data/processed/aspect_reference/reviews/source_provenance_registry_20261030_001.json)及[验收](../data/processed/aspect_reference/reviews/research_query_provenance_verification_20261030_001.json)固定输入与运行行为。12次项目外CLI验证实际输出，6种重签数据变异被拒绝；15组三层共45个整组视图保持所选文字，目标另作精确投影。普拉东诺夫追加纠偏保留；伪直接传承、伪完整原件、假印刷页、错状态、错目标及路径越界均不接受。

新增原页阅读0、专家评价0、状态升级0，自然频率未测；旧查询002和引用快照保持旧字节和范围。此工具依赖项目现有本地资料和PyMuPDF，不外发教材，不导入学生库；命令筛选不是学生权限控制。
