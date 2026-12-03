# 文学回查005：所检索俄文片段与历史整组范围分开

沿用14个教材组、10部作品的原作回查，默认3组、显式候选10组、另4组仍隔离。对5条历史整组范围，采用已核的[俄文核心侧表](aspect_reference_russian_excerpt_scopes_20261030.md)作为当前检索目标；原整组范围另存historical_target_source_span，不回写旧记录。其他9目标及全部教材组三层文字、署名状态均不变。

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup_v5.py stats --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup_v5.py search --term Платонов --term Фро --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup_v5.py show --id aspect.ch02.s04.03.example.009.01 --include-candidates
```

本查询按已定位作者、作品及当前目标俄文片段作AND字串匹配。普拉东诺夫混合a/b组的报刊a项“После прочитывания”在旧004会因整组投影命中，在005为0；b项“Она прочитывала адреса”仍可命中该组。此变化只收窄“哪些文字参与文学片段检索”，不是从整个教材组删字。全文组仍可用[全书查询004](aspect_reference_current_lookup_20261030_002.md)检索。

effective_book_excerpt_projection列所选俄文核心三层坐标，excerpt_alignment_kind及book_russian_tail_not_covered_by_excerpt保留初字大小写归一、母亲补词、地名异文和原句续文；所选文字不是完整原作句，也不一定逐字等同指定见证。尤其Томск／Ломск成因仍未定，4隔离组不会因此可见或放行。兄弟教学概述不是这14组文学回查的一员，仍在全书15角色提示中单列。

[配置](../data/processed/aspect_reference/literary_locator_profile_20261030_001.json)、[14组注册表](../data/processed/aspect_reference/reviews/literary_source_registry_20261030_001.json)及[验收](../data/processed/aspect_reference/reviews/literary_source_lookup_verification_20261030_001.json)核8次目录外CLI与3种重签变异拒绝：错配a项、伪放行、伪状态均不能采用。42个整组层文字保持，15个细化目标投影重放；旧004和旧ZIP不改。新增原页、专家、自然频率及来源放行均0。
