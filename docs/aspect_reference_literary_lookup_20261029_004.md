# 当前原作回查004：14组、10部作品

当前只读回查覆盖14个教材来源组、10部作品：默认3组，显式候选10组（包含默认3组），另4组继续隔离。旧003的12组冻结范围保留；新增《Насильники（Лентяй）》第一幕和《Аэлита》“На лестнице”，目标范围、候选身份和原印版本分别绑定。

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup_v4.py stats --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup_v4.py search --term "Аэлита"
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup_v4.py search --term "Насильники" --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup_v4.py show --id aspect.ch13.s02.03.example.007.01 --include-candidates
```

search对作者、作品与对应教材target片段作不区分大小写的逐字AND检索，不把邻近其他作者例句一起归属。show仍给整组上下文，target_source_start/end及哈希只指实际所取片段。它不是全作品搜索器或自然频率工具。分组总量也不是独立句、事件或专家样本量。

两项新证据每次加载实际重读并核验原印PDF和电子目标：戏剧台词跨原印9—10／PDF12—13，人物为Нил谈Клавдий；小说1958版原印595／PDF598写спускалась，与教材同词，较早电子转录опускалась另列，不能据此覆盖后期版。本次没有为回查整合新增原页阅读，原页核读归属[两作定位批](aspect_reference_tolstoy_further_20261029.md)。兄弟寻幸福的教学概述仍未确证，不进入作品清单。

继承原印612页追加结论与《俄罗斯性格》后出教学平行，source_report_snapshot保留原报告，current_pagination_evidence单列当前分页；教学平行不证明直接传承。原转录、冻结候选、当前纠偏共14×3＝42组文本切片重放。8次实际CLI从项目外工作目录通过，另拒绝目标移位、伪专家、错误小说页码、错误戏剧说话人和路径越界5种重签篡改；[验收004](../data/processed/aspect_reference/reviews/literary_source_lookup_verification_20261029_004.json)。这些检查验证查询和来源约束，不测语言学正确率。

[配置004](../data/processed/aspect_reference/literary_locator_profile_20261029_004.json)与[14组索引](../data/processed/aspect_reference/reviews/literary_source_registry_20261029_004.json)供回查。依赖项目现有PyMuPDF、本地资料和父版本校验器，不是独立无依赖发行包。独立专家评价0、来源升级0、自然频率未测。旧12组论文审阅ZIP仍保持旧范围；14组导出在另批完成前不得称已更新。研究归档含隔离材料，命令过滤不是学生权限控制。
