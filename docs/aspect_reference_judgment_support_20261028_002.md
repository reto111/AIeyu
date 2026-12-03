# 显式教材判断离线回查002

[当前ZIP](../data/processed/aspect_reference/research_exports/aspect_judgment_scope_support_20261028_002.zip)归并三批实际阅读的70个不同段、86处措辞位置：18文件、915854字节，SHA256为de79f077ba7a871a4f516f3010e0f550b0c1a9571eeb57701ceea1de53a42b07。原31事件001包和三批原审计保持；包内7份原始文件逐字保留，程序重新导出归并段与事件。

默认查询原ready的14条，显式候选76条；10条隔离事件不返回。来源组仍2178，默认511/显式2061，117隔离。全部221条链接涉及153个原来源组：22条选定目标锚重叠，199条同段背景，没有仅判断词锚恰落例组内的链接。前41事件有选定目标文字，后45事件只有判断词位置，程序明确区别，不把判断词位置冒称被拒绝例句边界。

解压后用系统Python运行，无需项目、教材、SQLite或网络：

```powershell
python -B -X utf8 aspect_judgment_scope_lookup.py stats
python -B -X utf8 aspect_judgment_scope_lookup.py stats --include-candidates
python -B -X utf8 aspect_judgment_scope_lookup.py lookup --query 不宜 --include-candidates
python -B -X utf8 aspect_judgment_scope_lookup.py show --id aspect.ch13.s03.03.residual.005.restriction_cue.01 --include-candidates
```

最后一条是“不是不允许实施的行为”的嵌入情态，不能当作作者拒绝例句。查询只在这批判断及原段范围内作字面AND匹配，不替代主语料检索，不作词形还原或词频估计。

三批说明分别为[25段31位置](aspect_reference_explicit_judgment_scope_20261028.md)、[补充9段10位置](aspect_reference_judgment_supplement_20261028.md)、[高频限制42段45位置](aspect_reference_usage_restrictions_20261028.md)。段落有重叠，合计70个不同段；86位置不是86个负例、独立判断或自然句。包括字面误命中、理论辨析、被反驳推论、事态描述和有条件替换限制；同一段或同一例的多种措辞也不增加独立证据。

[构建检查](../data/processed/aspect_reference/reviews/judgment_scope_support_build_verification_20261028_002.json)与[隔离验收](../data/processed/aspect_reference/reviews/judgment_scope_support_verification_20261028_002.json)记录8项CLI和8项重新签哈希变异拒绝，涵盖归并/原审计不一致、两层同时伪造负例、目标移位、专家评分、背景升格及来源阅读绑定变化。项目读取/socket拒绝阳性控制通过，审计钩子不称操作系统沙箱。旧001包实测前后不变。

包内100单元、原候选编辑和2178组偏移重放不证明语义解释正确。未装PDF/页图，不能独立重做视觉核验；含隔离研究全文，查询状态过滤不是学生访问控制。原星号/问号侧表、350卡语境与专家空表、50项论文事实仍分别交付。新增独立专家0，自然频率未测，体学生成对照未做；全书作者判断仍未穷尽。
