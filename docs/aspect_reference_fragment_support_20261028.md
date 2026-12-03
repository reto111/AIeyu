# 无星句段精确回查的离线包

[6文件ZIP](../data/processed/aspect_reference/research_exports/aspect_unstarred_fragment_support_20261028_001.zip)为926172字节，SHA256为4fdb31ed2c5f96e5a1e19af0d2f5c99963c2e6cdbb4356d5d94ca0e2bf10259b。原样嵌入判断002 ZIP，再附14句段精确边界，不改父包、原2178来源组或86措辞计数。

默认可见2片段，显式候选12片段，2隔离仍不返回。14片段中7在现有6组内，7在现选组范围外；两个俄语时刻片段在同一来源组内，不计两组。完整来源段、支持措辞、候选投影和局部判断只附到精确片段，不传播给整组。

解压后运行：

```powershell
python -B -X utf8 aspect_unstarred_research.py stats
python -B -X utf8 aspect_unstarred_research.py stats --include-candidates
python -B -X utf8 aspect_unstarred_research.py show --id AS-UNSTARRED-FRAGMENT-001 --include-candidates
python -B -X utf8 aspect_unstarred_research.py lookup --example-id aspect.ch02.s04.01.unnumbered.005
```

第三条展示被教材拒绝的中文过程释读，明确区别于“中文句子本身不合语法”。2条肯定祈使保留“通常不说”程度。[句段审核说明](aspect_reference_unstarred_fragments_20261028.md)给出14项范围及5页新增核图，独立可接受性尚未评价。

[构建检查](../data/processed/aspect_reference/reviews/unstarred_fragment_support_build_verification_20261028_001.json)与[隔离验收](../data/processed/aspect_reference/reviews/unstarred_fragment_support_verification_20261028_001.json)通过8项CLI、7项重新签哈希来源约束变异和2项外部覆盖拒绝。移位片段、改候选、错支持措辞、隔离晋升、整组继承、伪造全局语法金标和重复ID均拒绝；项目读取/socket拒绝阳性控制和临时解压清理通过。旧判断002 ZIP逐字相同。

只需标准库Python，查询时临时解压后清理。lookup在14片段范围内字面匹配，不替代全部86事件或2178组检索。原PDF/页图不装包，完整研究文本含隔离历史，查询过滤不等于学生访问控制。14片段不是14独立负例；独立专家0、自然频率未测，不宣称全书判断穷尽。
