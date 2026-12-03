# 350项主张范围桥接的独立论文附录

[下载独立离线附录](../data/processed/aspect_reference/research_exports/aspect_claim_scope_appendix_20261028_001.zip)。41个文件包含350项原主张及引句、92段联合查询的原文件、46条坐标关联、36项回读笔记和新增1项论文限定草稿。旧22项草稿另存，原卡不覆盖。

解压到空目录后可直接运行，无项目目录或第三方库依赖：

```powershell
python -B -X utf8 aspect_claim_scope_appendix.py stats --include-candidates
python -B -X utf8 aspect_claim_scope_appendix.py show --id aspect.ch14.s02.01:2 --include-candidates
python -B -X utf8 aspect_claim_scope_appendix.py show --only-linked --include-candidates --limit 10
```

`show`直接附本批范围笔记；只有目标主张可见时才附“脱了”不可省略的未应用论文草稿。默认119主张中9项有11条关联，显式候选320主张中26项有35条关联，30项隔离主张及其笔记不返回。包内仍归档隔离内容，过滤不是学生权限控制。

完整归档的36项关联主张涉及33段15135字符，包含8条引句内提示词关联和38条同段引句外提示词关联。38条不是38项错误，314项无交集也不是314项通过。笔记来自助手阅读，独立专家评价仍0；本批未新核PDF页，没有改写旧350卡、旧22项或旧方法事实包。

附录保留项目原桥接表；离线表仅重算搬移后的配置指纹，350项内容和46关联相同。卡片部分只携带来源清单、卡片和展开主张，不宣称复算旧卡片包全部历史依赖。候选仍为冻结002，普拉东诺夫纠偏继续另查[当前版例组查询](aspect_reference_current_lookup_20261028.md)。

[构建记录](../data/processed/aspect_reference/reviews/claim_scope_appendix_build_verification_20261028_001.json)核对原文件及搬移后的等价性；[验收记录](../data/processed/aspect_reference/reviews/claim_scope_appendix_verification_20261028_001.json)覆盖6次隔离CLI、7种重签改写拒绝和3种外部来源覆盖拒绝。包括同时伪造两份桥接表的情形：不能只因两表相等就跳过350项原引句重放。验证范围是数据和查询约束，不是语言学正确率。

同批原作核查见[获取边界记录](../data/processed/aspect_reference/reviews/strekhnin_print_acquisition_probe_20261028_001.json)：大学书目搜索摘要提供新线索，但PDF连接失败，未取得原印正文新页；小说目录可见下载为FB2、HTML、RTF，没有据此宣布获得扫描版。两项姓名建议仍保留正文版本待核，7节隔离不解除。
