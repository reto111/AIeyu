# 论文书目与出处清单查询

新增本地入口scripts/aspect_bibliography_lookup.py，分别查询158条参考文献与23条“例句主要出处”。可按作者、题名或原著录字串找到教材页码、原段码点区间和原字指纹；返回类型catalog_kind避免把两类目录相加当作181部已读原著。它不检索理论正文或推断例句属于哪部小说。

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_bibliography_lookup.py stats
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_bibliography_lookup.py search --term "Сизов" --catalog example_sources
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_bibliography_lookup.py search --term "Семантические исследования"
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_bibliography_lookup.py show --id AS-REF-061
```

多个--term按AND匹配原著录，不区分大小写；保留е/ё区别，不做模糊拼写更正。--year只匹配原条目的四位年份字串，不认证出版年；例如AS-REF-061原缺年，显示时会另附1996年目录建议，但加--year 1996不会凭该建议命中。目录建议的ISBN也不参与搜索。--limit限制返回条数，同时报告实际命中总数；结果依原参考文献序列、再主要出处序列，不冒称相关度排序。

原书Синферополь与Авдеев В.等字串保留。后者与具体例句的А. Авдеев冲突仍未解决；Сизов书目跨PDF479—480，不能据作者相同认定это／эти原作拼写。参考文献中158条与主要出处中23条可有内容关联，本查询不去重并推算独立作品数量。

每次运行核[冻结配置](../data/processed/aspect_reference/bibliography_query_profile_20261030_001.json)的4项输入指纹，并以只读事务核181条正文切片、指纹与原段一致；两个书末单元继续unresolved用途隔离。查询结果不进入学生池，也不认证作品正文已读、语义支持、独立自然样本或正确率。

[验收](../data/processed/aspect_reference/reviews/bibliography_query_verification_20261030_001.json)覆盖9次项目目录外成功CLI、3次非法请求拒绝，以及改字节、重签错坐标、路径越界3种变异拒绝；原文件指纹未变。未新增原页阅读、专家评价或来源放行。此入口依赖本项目原转录SQLite及3份本地侧表，使用Python标准库，无网络调用。
