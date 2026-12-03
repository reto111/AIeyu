# 已定位文学引例统一回查：8组、5部作品

[统一索引](../data/processed/aspect_reference/reviews/literary_source_registry_20261029_001.json)把普拉东诺夫、Стрехнин、Рыбаков及两位托尔斯泰的已定位记录接到同一查询入口。它覆盖8个既有教材来源组、5部作品；默认可见2组，显式候选可见4组（含默认2组），另4组仍隔离。不是新增8个独立例句，也不是全书文学来源的完整审核。

| 作品与所选证据 | 教材来源组数 | 既有状态 | 回查边界 |
|---|---:|---|---|
| 普拉东诺夫《Фро》；1937扫描与2003排印页 | 2 | 1候选、1隔离 | 目标小句与署名纠偏；教材仍截取原作的一部分，不认证整句相同 |
| Стрехнин《Выходим на рассвете》；电子FB2正文及封面扉页图 | 3 | 3隔离 | 两个待核例及一个同节署名对照；没有小说原印正文页，姓名建议仍不套用 |
| Рыбаков《Страх》；一个公开电子本文段 | 1 | 候选 | 相对这个见证为两段非连续节选；没有小说原印正文页 |
| 阿·托尔斯泰《Хождение по мукам》；电子本及1927原刊 | 1 | 默认ready | 保留教材删词与末词差异，不排除其他印本或中间引文 |
| 列·托尔斯泰《Анна Каренина》；官方电子全集及语法转引链 | 1 | 默认ready | 连续小句、е/ё差异、对话前导省去；语法电子本内标610与教材引612的分页差异未决 |

在项目根目录运行，或用脚本绝对路径从其他工作目录运行：

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup.py stats
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup.py stats --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup.py search --term Толстой
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup.py search --term Рыбаков --term Страх --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup.py show --id aspect.ch02.s04.03.example.009.01 --include-candidates
```

search对“所定位作者＋作品名＋教材原转录”作不区分大小写的逐字AND检索，含元数据，不能把返回数当作原作或教材的词频。它不进行词形归并，也不检索原作全部正文。show返回该组的三个文本层、各自坐标及原有定位报告，局部署名、节选关系与理论判断分别保留。分页只截取已筛选结果，不扩大可见范围。

读取器固定8个输入指纹及22个见证文件引用，重放8组三层切片共24个；不会把其他报告中的隔离原文作为可见结果。所有来源状态来自冻结单元并逐项比较，改名或新增原作定位不会放开整节。数据与脚本留在本地研究环境，完整来源归档和部分报告含隔离正文；这不是学生权限边界，也没有接入训练。

这是项目内工具，依赖profile指定的本地来源与电子见证文件，不是独立离线ZIP。旧三层引用快照未加入这些后续托尔斯泰结果，不改变其not_assessed字段。需要取旧快照时同时引本批侧表，不能称旧ZIP已经包含最新全部原作关系。

[验收记录](../data/processed/aspect_reference/reviews/literary_source_lookup_verification_20261029_001.json)覆盖9次实际CLI、外部工作目录、复制依赖正向控制及6种重签篡改拒绝（坐标、当前文字、隔离状态、原印证据夸大、路径越界、伪专家结果）。这证明相应检索和来源约束，不是语义准确率。原作细节见[署名核对](aspect_reference_platonov_attribution_20261028.md)、[Стрехнин定位](aspect_reference_strekhnin_work_locator_20261028.md)、[Рыбаков节选](aspect_reference_rybakov_excerpt_20261028.md)、[两位托尔斯泰](aspect_reference_tolstoy_sources_20261029.md)。
