# 全覆盖主张语境回查包004

现有固定350张主张卡均有针对性复核记录，共352次记录、1055个补充范围；另外1条书内张力有3个独立范围。350次历史配对阅读与110条关键词筛查单独显示，不混作语境复核或正确率。独立专家评分0，22次审核保留助手推导限定。

[下载离线包004](../data/processed/aspect_reference/research_exports/aspect_claim_context_support_20261027_004.zip)，45文件、1098698字节，SHA-256：`e7b6dc250678f7dd6eeadd148968e2183930254a61397ff1909eb1081d6c8e13`。解压后用系统Python运行，不依赖项目源码、PDF、数据库或网络。

```powershell
python -B aspect_claim_context_lookup.py --collection . stats
python -B aspect_claim_context_lookup.py --collection . stats --include-candidates
python -B aspect_claim_context_lookup.py --collection . show --code aspect.ch14.s01 --claim 4 --include-candidates
```

项目内使用需要显式选择新版集合：

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_claim_context_lookup.py --collection data/processed/aspect_reference/research_exports/aspect_claim_context_support_20261027_004 stats
```

默认119条原ready卡、显式候选320条均有语境记录。30条隔离卡虽已阅读仍不由查询返回。文件为本地研究保留100单元完整原转录、候选和隔离历史，包文件本身不是学生权限边界，尚未接入学生界面。

`show`显示原引句、补充语境、各次判断、推导限定及关联的书内张力。`lookup`只对主张与原引句做字面AND，不查补段，不作词形还原或语料频率统计。语境齐全不表示主张蕴含已经独立认证，更不表示教材所引外部论著均已亲核。原页脚注在转录末尾的位置与原印页码分别保留。

[构建验证](../data/processed/aspect_reference/reviews/claim_context_support_build_verification_20261027_004.json)确认350引句、1055补段与另3处张力范围重放；[隔离验收](../data/processed/aspect_reference/reviews/claim_context_support_verification_20261027_004.json)为8项功能检查、11次CLI运行、5类修改数据并重签指纹后的篡改拒绝。测试实际禁止读取包外项目文件及创建网络套接字，检查解压内容与目录一致、运行前后不变。工程通过不等于语义正确率。

004与旧003的232条、002的174条、001的63条快照分别封存。项目脚本默认仍001，需显式指定集合；主语料包004、原卡、原教材及旧论文42项结果未回写。此处004是主张语境包版本，与主语料004为不同产物。

下一阶段将现有可重放材料整理为论文数据与方法补充，保持教材例句语料和独立自然语料的区别。自然语料采样、独立专家、体学生成对照及7节来源疑点仍未完成。
