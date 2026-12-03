# 25处非绝对限制与推论范围

在冻结的1333个编号外余段中，按9个指定词串清点25段、25处位置，并逐段阅读原文10676字符。补读6个上下文窗口（8969字符，含重叠），核对PDF384、401、402、420共4页；没有本批全文复读100单元或重新评价全部体学理论。

| 词串 | 位置数 | 阅读时保留的区别 |
|---|---:|---|
| 并非 | 5 | 其中4处否定全称，1处拒绝从辞书参见方式机械推导的结论 |
| 并不都 | 4 | 不是所有，不等于所有都不 |
| 未必 | 3 | 保留不确定或非必然程度，不改成绝对否定 |
| 不完全 | 7 | 部分不重合，不等于毫无对应或完全不同 |
| 不意味着 | 5 | 4处不推出某结论，另1处是“如果不意味着蓄意行为”的语境条件 |
| 不总是 | 1 | 结果取消未必由该谓语自身包含反向行为，不等于没有反向事件 |
| 不一定、不见得、不能一概 | 0 | 仅本次余段和指定字串未命中，不证明全书无相应表达 |

25段中8原ready、10候选、7隔离。与旧70段侧表重合5段，新增20段；按来源段键合账90段、按精确提示词位置合账111处。这些是提示词和局部范围说明，不能称111个语言学反例。旧86位置离线包002与当前主查询配置001仍保留原范围，没有把新25处静默并入旧实验或旧包。

例如：

- 所有俄语动词都有体归属，不推出所有动词都有体偶；义项体系部分重合，不推出各义项都成对。
- 作者对Бондарко概括事实分析的保留，不是对其全部体论的否定；对部分拟定行为现在时的过程/重复分析，不是把全部将来指向现在时统一为中立用法。
- 汉语了₂与俄语结果存在只部分相交；“取得/争取”等不同词的对应不能一概压成同一词加了/着。
- “该类俄语动词”的过去时解释回指恒常属性/关系动词，不能从任意过去时推断主体死亡。脚注的无意闯祸问句保留语境条件与Маслов归属。

项目内可运行[限定语查询](../scripts/aspect_scope_qualifier_lookup.py)：

```powershell
python -B -X utf8 scripts/aspect_scope_qualifier_lookup.py stats
python -B -X utf8 scripts/aspect_scope_qualifier_lookup.py stats --include-candidates
python -B -X utf8 scripts/aspect_scope_qualifier_lookup.py show --id AS-SCOPE-QUALIFIER-003
python -B -X utf8 scripts/aspect_scope_qualifier_lookup.py show --id AS-SCOPE-QUALIFIER-013 --include-candidates
```

默认8段、显式18段，7个原隔离段不返回（这里的7段与全项目7个隔离单元不是同一分母）。查询返回局部范围说明、完整原段、冻结旧候选及已补读窗口；字面AND命中不是语法判据。原卡未覆盖，原候选及来源状态不升级。独立专家0、自然频率未测；全书其他措辞、未圈定例内文字、同义表达和不同作用域尚未穷尽。

可检查：[25原段与6窗口](../data/processed/aspect_reference/reviews/scope_qualifier_reading_packet_20261028_001.json)、[25项范围说明](../data/processed/aspect_reference/reviews/scope_qualifier_review_20261028_001.json)、[CSV](../data/processed/aspect_reference/reviews/scope_qualifier_review_20261028_001.csv)、[7次CLI与6种篡改拒绝](../data/processed/aspect_reference/reviews/scope_qualifier_verification_20261028_001.json)。四页核图不能代表25处全部重新核图，文本与既有来源绑定重放和语言学理论验证分别报告。

本轮另记录[TI027准确题名及获取边界](aspect_reference_ti027_acquisition_20261028.md)：仍未读到所引1980原页，不能以书内限定语清点代替独立原文核验。
