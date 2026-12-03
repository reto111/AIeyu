# 当前原作回查003：12组、教学平行与原印分页

当前入口覆盖12个既有教材来源组、8部作品，默认2组、显式候选8组（包含默认2组），另4组仍隔离。它继承[002的精确片段范围](aspect_reference_literary_lookup_20261029_002.md)，接入《俄罗斯性格》的教学平行以及《俄语语法》原印612页证据。来源组数不是原作自然句数、独立事件数或专家评阅数。

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup_v3.py stats --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup_v3.py show --id aspect.ch01.s04.12.example.001.01
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup_v3.py search --term "Русский характер" --include-candidates
```

show用source_report_snapshot保留原报告时点的完整说明，用current_pagination_evidence单列追加原印结论。原报告曾记分页未决，新字段明确给出“book_citation_confirmed_by_original_print_scan”：原印612页／DjVu第612页对应电子重排内标610／PDF613。旧字段不回写，不能再把旧未决值单独当作当前结论。详见[原印核图](aspect_reference_rusgram_original_pagination_20261029.md)。

《俄罗斯性格》一组保留“教材俄文与后出2005教学读本同句、与所查小说电子本不同”的关系；命令实际重读电子正文和教学PDF目标页，比对绑定及指纹。版权2005、教学批准2003和直接传承未明分别保留。它进入作品与版本关系回查，不被称为已确认未经改写的原作构式。四词短语Случай не замедлил представиться的对照仍不进入作品归属。详情见[剩余托尔斯泰审计](aspect_reference_tolstoy_remaining_20261029.md)。

search继续只匹配定位作者、作品名和target_source_text，区分多作者例组的对应片段，不检索所取原作全部正文。target_source_start/end仍使用教材原转录单元的Unicode码点半开区间；电子正文及教学页内范围另见证据记录。输入多个term为逐字不区分大小写AND，不测词频，不自动归并词形。

[机器索引003](../data/processed/aspect_reference/reviews/literary_source_registry_20261029_003.json)固定12组及其目标范围。全部12组三层切片共36个得到复核；3条既有新电子对齐继续重放，另重放教学平行和小说变体各1条，追加1项原印分页更新。9次实际CLI在项目外工作目录通过；[验收003](../data/processed/aspect_reference/reviews/literary_source_lookup_verification_20261029_003.json)另外拒绝目标移位、伪直接传承、伪独立语义等价及将原印612改为重排610的4种重签篡改。这是来源与查询约束，不是语言学正确率。

本工具依赖项目现有PyMuPDF和本地来源文件；不是无依赖离线包。旧001/002与旧引用快照保持各自冻结范围。完整研究归档及报告包含隔离原文，命令过滤不是学生权限控制。独立专家评价仍0，未测自然频率；本批只整合已核证据，没有新增原页目视阅读或来源放行。
