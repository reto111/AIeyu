# 显式教材判断离线回查包

新增[独立离线ZIP](../data/processed/aspect_reference/research_exports/aspect_judgment_scope_support_20261028_001.zip)，11文件、654981字节；SHA256为50525d148b517cab0432f4169fc42ff3649f40d072ae18ff5e555b23806e4c14。固定25段、31处线索的助手范围阅读，与原2178来源组按偏移回查；没有新增例句组，也没有给整组赋正负标签。

默认可见8条判断、41个关联来源组；显式候选可见26条判断、110个关联组。完整研究材料保留31条，包括4个原隔离段的5次命中；显式候选仍不返回隔离事件。全部145条关联中22条是目标锚文字重叠，123条只是同段背景；关联次数不是样本数，锚只选取判断所谈论文字的一部分，不保证覆盖全部例项。

解压后在包内运行，无需项目、教材PDF、数据库、网络或额外依赖：

```powershell
python -B -X utf8 aspect_judgment_scope_lookup.py stats
python -B -X utf8 aspect_judgment_scope_lookup.py stats --include-candidates
python -B -X utf8 aspect_judgment_scope_lookup.py lookup --query 黑板 --include-candidates
python -B -X utf8 aspect_judgment_scope_lookup.py lookup --example-id aspect.ch04.s01.unnumbered.024
python -B -X utf8 aspect_judgment_scope_lookup.py show --id aspect.ch04.s01.residual.011.cue.01
```

最后一条返回知悉/意见段的第一个局部拒绝判断，来源组024与目标锚重叠，023只作为同段背景。二者均不自动继承判断。lookup按字面AND搜本批判断及原段，不是主语料全库检索，也不作词形还原或频率估计。

[逐处阅读说明](aspect_reference_explicit_judgment_scope_20261028.md)区分15处局部用法、2处反应关系、7处不等价、4处理论分析、1处被拒绝释读、1处随后被反驳的推论及1处字面误命中。不同关系不能合并当作31个语言负例；同一助手的两次阅读也不是独立复核。

[构建检查](../data/processed/aspect_reference/reviews/judgment_scope_support_build_verification_20261028_001.json)从当前固定目录复制原2178个ID/偏移/哈希/页，正文由100个原单元及候选编辑重建。[离线实测](../data/processed/aspect_reference/reviews/judgment_scope_support_verification_20261028_001.json)通过9项隔离CLI检查和9项重新签哈希的变异拒绝，包括伪造专家评分、移位线索/目标、重复事件、来源状态晋升、丢组、继承判断及背景升格。读取项目与建立socket的拒绝阳性控制通过；审计钩子不是操作系统安全边界。

旧主语料、标记001和联合包保持；新包是显式判断的独立回查层，不包含旧星号/问号侧表的全部功能。原PDF/核图不装包，包内只有本次12页核图记录及哈希，不能离线重做视觉判断。包内完整研究文本含隔离历史，查询过滤不是学生端访问控制。独立专家0、自然频率未测、体学生成对照未做；六类线索尚不穷尽全书作者判断。
