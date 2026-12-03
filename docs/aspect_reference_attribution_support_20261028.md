# 两处署名修正的离线回查包

两处信封地址引句应署普拉东诺夫《弗罗》。本包把[原作核验与撤回说明](aspect_reference_platonov_attribution_20261028.md)做成单独可运行的修正层；旧AS-TI-038建议撤回，旧候选002及旧主张卡保留历史原值。第二章是教材署名错误，第五章是旧候选误改，不能合并描述为教材两处都错。

[下载离线包](../data/processed/aspect_reference/research_exports/aspect_primary_attribution_support_20261028_001.zip)，7文件、933401字节，SHA256 `a01c599f2c70162791c1fbab0106c2f1c8d5ff56dbbb2adb5f5b224d75f4f76f`。解压后使用系统Python：

```powershell
python -B -X utf8 aspect_attribution_research.py stats --include-candidates
python -B -X utf8 aspect_attribution_research.py show --id AS-PRIMARY-ATTRIBUTION-001 --include-candidates
python -B -X utf8 aspect_attribution_research.py lookup --query Платонов --include-candidates
```

默认0条，显式候选1条；第五章的另1条原隔离记录不返回。JSON保留两条修正审核历史，查询过滤不构成学生权限控制。每条可返回原转录、旧候选、新修正、教材页码及两份原作的版本/网址/页码/指纹。引句只截取原作长句前部，不当完整自然句计数。原作PDF未嵌入，本包离线可重放修正来源关系，不能替代原图重查。

[验收记录](../data/processed/aspect_reference/reviews/primary_attribution_support_verification_20261028_001.json)完成6次隔离CLI，禁止项目读取及网络的正控制通过，临时解压结束清理；11种重签名后的内容篡改被来源约束拒绝，另拒绝2种外部路径覆盖。审计钩子是本次验证手段，不声称操作系统级沙箱。内嵌判断002 ZIP字节保持原样，两份目录与ZIP一致。

7个原隔离问题仍待解决，新增来源组0、专家评价0、自然语料频率未测。旧350卡及8条相关单元引用未自动回写；署名证据不认证整单元理论或概括正确。[研究使用入口](aspect_reference_research_entry_20261027.md)列出本层与原主语料、主张、标记及论文统计包的关系。
