# 三层教材引用快照：JSONL、CSV与独立回查

[下载三层引用快照](../data/processed/aspect_reference/research_exports/aspect_citation_snapshot_20261028_001.zip)。58个文件保存2178个既有教材来源组的原转录、冻结候选002和追加两处普拉东诺夫署名纠偏的当前层，附各自字符坐标、原页、单元指纹及局部范围/标记/片段ID。本批是现有材料的导出，不新增2178个独立例句。

| 文件 | 来源范围 | 可见组数 |
|---|---|---:|
| original_ready.jsonl / .csv | 默认原ready | 511 |
| including_candidates.jsonl / .csv | 显式包括候选，包含上述511组 | 2061 |
| groups_archive.jsonl | 完整研究归档，含117隔离组 | 2178 |

两个可见范围不能相加。CSV用UTF-8 BOM，文本及坐标保持原值；字段可能含换行，不能用物理行数计算来源组数。JSONL含完整原页证据与三个文本层指纹；CSV便于直接审阅和筛选，原始母表仍以JSONL及来源固定文件为准。

解压到空目录后，Python 3.9以上，无第三方依赖：

```powershell
python -B -X utf8 aspect_citation_snapshot.py verify
python -B -X utf8 aspect_citation_snapshot.py stats --include-candidates
python -B -X utf8 aspect_citation_snapshot.py search --term Платонов --term прочитывала --include-candidates
python -B -X utf8 aspect_citation_snapshot.py show --id aspect.ch14.s02.01.example.001.01 --include-candidates
```

当前层改变作者名的只有2组，其中1组仍隔离，显式候选导出只能看到另一组。Стрехнин待核建议继续不生效。默认63组、显式196组挂至少一种局部材料；`show`附原说明，普通问号不自动升级为存疑，同段限制不传播为整组语法判断。

Рыбаков例(1)另外附[相对公开电子本为非连续节选的说明](aspect_reference_rybakov_excerpt_20261028.md)。其他组的not_assessed状态不表示已确认是完整自然句。快照只带该关系报告，未内嵌公开原作网页或原印PDF，不宣称离线重核小说正文。

固定原联合包和标记包文件均保留，脚本复算100个来源单元、2178组三层文本共6534个切片，以及3个JSONL范围和2个CSV范围。旧001/002查询配置作为来源指纹记录，不能直接当包内运行配置。快照不含重引细分表、350项主张桥接或完整项目历史依赖；这些仍按[研究总入口](aspect_reference_research_entry_20261027.md)分版回查。

[构建核对](../data/processed/aspect_reference/reviews/citation_snapshot_build_verification_20261028_001.json)将全部组三层正文和可见局部记录数量与当前查询002逐组比对；[离线验收](../data/processed/aspect_reference/reviews/citation_snapshot_verification_20261028_001.json)覆盖8次隔离CLI、6种重签篡改拒绝。独立专家评价0，7节来源隔离保留，未测自然频率；数据、坐标一致不等于理论正确率。包内完整归档仍有隔离全文，查询过滤不是学生权限边界。
