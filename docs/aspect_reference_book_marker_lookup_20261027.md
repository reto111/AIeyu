# 教材标记的来源ID回查包

[独立标记侧表](../data/processed/aspect_reference/research_exports/aspect_book_marker_support_20261027_001.zip)为11文件、191686字节，SHA-256：`c2727bd290b097ef0ad640eb3a25d96a1283f584d9999c2e88177655bd28ef16`。含相关17完整单元及25个语境窗口，无PDF、图片、SQLite或网络依赖。

58条回查记录由40个含星号组和18个前置问号位置组成；标记位置共68个。这不是58个独立例句或68次事件。默认显示12条原ready星号组，显式候选可查54条记录，4条隔离问号任何查询模式都不返回。包内完整单元与隔离历史仅供本地研究，查询过滤不是学生端权限边界。

解压运行：

```powershell
python -B aspect_book_marker_lookup.py --collection . stats
python -B aspect_book_marker_lookup.py --collection . stats --include-candidates
python -B aspect_book_marker_lookup.py --collection . show --id AS-BOOK-STAR-033 --include-candidates
python -B aspect_book_marker_lookup.py --collection . show --id AS-QM-001 --include-candidates
python -B aspect_book_marker_lookup.py --collection . lookup --example-id aspect.ch14.s03.03.unnumbered.004 --include-candidates
```

最后一条返回同一电影愿望对比组的4个括号内标记，不应把返回行数当作4个独立来源组。`show`同时返回原/候选语境、教材分析和助手范围限定；`lookup --query`按文本、角色与说明作字面AND，不作词形分析或自然频数估计。

[星号范围审核](aspect_reference_star_scope_20261027.md)保留30标星例、8混合对比组、2句内替换；[问号角色审核](aspect_reference_question_markers_20261027.md)区分5处形式缺位与13处局部存疑。原检查分别核23页及7页，页集合有重叠，不相加称30个不同新页。其他773个问号位置本轮未逐项语义分类，同段90个无星号例项不自动赋值。

[构建报告](../data/processed/aspect_reference/reviews/book_marker_support_build_verification_20261027_001.json)与[隔离验收](../data/processed/aspect_reference/reviews/book_marker_support_verification_20261027_001.json)确认68标记及25范围重放、9次禁项目读取/禁网络CLI和5类重签篡改拒绝，运行前后目录不变。未独立认证全局可接受性、自然语料频率或教材理论；原主语料004与旧论文结果不变。
