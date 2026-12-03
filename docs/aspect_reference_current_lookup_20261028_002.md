# 当前例组研究查询002：署名、范围、标记与精确片段

新版把已确认的两处普拉东诺夫署名纠偏、92段局部范围、原印星号/前置问号说明及无星精确片段接到同一例组回查。固定2178个教材来源组，默认511组、显式候选2061组，117组隔离。旧001脚本、配置和所有旧离线包继续冻结；新脚本单独命名，不回写旧候选。

| 挂接内容 | 默认原ready涉及组 | 显式包含候选涉及组 |
|---|---:|---:|
| 92段局部范围 | 59 | 182 |
| 精确无星片段 | 2 | 6 |
| 星号/前置问号侧表 | 12 | 45 |
| 至少含上述一种内容 | 63 | 196 |

各层可能指向同一组，表内不能相加成独立来源组数或独立判断数。14个已审核无星片段只有7个落在6个现选组中，另7个仍由[精确片段工具](aspect_reference_fragment_support_20261028.md)单独回查，不为挂接强行增加例组。115条范围词串记录含1对重叠及旧误命中，不算115个负例。

项目内可从任何目录调用脚本绝对路径，根目录示例：

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_research_lookup_v2.py stats --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_research_lookup_v2.py show --id aspect.ch14.s03.03.unnumbered.004 --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_research_lookup_v2.py show --id aspect.ch13.s04.unnumbered.003 --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_research_lookup_v2.py search --term Платонов --term прочитывала --include-candidates
```

默认返回当前署名修正层，同时保留原转录、冻结候选和各自字符坐标。`--layer source_text`或`--layer frozen_candidate_text`可回查旧层。局部范围段、标记及其上下文、精确片段也各附三层投影，避免因作者名长度变化误用旧坐标。范围解释本身仍来自各批冻结记录，不把同节署名纠偏视为整节语义已验证。

`--only-with-context`只筛到当前已挂接材料的组，不等于仅选反例；默认63组、显式196组。未标星片段可能只是作者拒绝某种释读，通常不说也不等于全语境不合法。前置问号中含名词缺位符，普通问句标点不会自动升级为存疑标记。全部所选787问号的历史合账仍见[问号合账说明](aspect_reference_question_punctuation_20261027.md)，此版不声称重新逐个核图。

检索继续只搜所选例组文本，保持字面AND、大小写不敏感和可选西里尔整词形匹配。不会因上下文笔记含某词就把不含该词的例组算作字面命中；返回命中范围绑定所选文本层。`show`附完整局部材料，原旧86处目标锚关系保留，新的限定语仅标同段背景，均不自动将判断传给整组。

[新版配置](../data/processed/aspect_reference/research_query_profile_20261028_002.json)绑定旧001配置及新增侧表指纹，[验收记录](../data/processed/aspect_reference/reviews/current_research_lookup_verification_20261028_002.json)记录12次CLI、6种改写拒绝及显式196组所有挂接内容的三层坐标重放。7节来源隔离继续保留，Стрехнин待核姓名建议不生效，独立专家评价0，未测自然频率，未执行新的体学生成实验。

本版依赖项目内固定文件。脱离项目使用[92段联合离线包](aspect_reference_scope_union_20261028.md)、[350项主张附录](aspect_reference_claim_scope_appendix_20261028.md)或[两处署名修正包](aspect_reference_attribution_support_20261028.md)时，各按其冻结范围运行，不能把它们误称为本版完整离线包。
