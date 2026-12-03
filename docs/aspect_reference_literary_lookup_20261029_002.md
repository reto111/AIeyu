# 已定位文学引例回查002：11组及实际对应片段

当前统一回查覆盖11个既有教材来源组、7部作品：默认2组，显式候选7组（含默认2组），另4组仍隔离。新增3个来源组进入回查，不新增自然句或训练材料。新增关系见[三条未完成体引例](aspect_reference_tolstoy_additional_20261029.md)；《霍尔斯托梅尔》的作品定位及AS-TI-055汉译修正是历史已有证据，本次只复核并补节选关系。

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup_v2.py stats --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup_v2.py search --term Крейцерова --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_literary_source_lookup_v2.py show --id aspect.ch02.s04.03.example.002.01 --include-candidates
```

查询作者、作品名和target_source_text，逐字不区分大小写AND匹配。**作品对应范围以target_source_start/target_source_end（原转录单元的Unicode码点半开区间）为准。** show同时给整组作为上下文；另一项文本不自动继承作者、作品或节选判断。教材第二章例2的a项是Т.Скворцова，b项才对应《安娜·卡列尼娜》；查询Скворцова或кофе不会因整组包含它们而返回这条托尔斯泰对应。主语代换、截句和标点变体仍是各条关系，不产生统一正负标签。

| 版本 | 归档来源组 | 默认可见 | 显式候选可见 | 另隔离 | 已选作品 |
|---|---:|---:|---:|---:|---:|
| [冻结001](aspect_reference_literary_lookup_20261029.md) | 8 | 2 | 4 | 4 | 5 |
| 当前002 | 11 | 2 | 7 | 4 | 7 |

001保持原行为；002继承其固定报告，并新增三条关系。002对三条新记录重新读取实际电子见证、复算指定规范化层及句子指纹，回放原句前缀、两个保留片段或b项标点/大小写关系；不是只相信手工结果表。它对全部11组共33个文本层切片及指定目标范围核对来源。小说排印与扫描、旧译文修正、教材理论分析仍分别解释，7部作品不是7次独立语言学验证。

新规范化工具仅跳过script/style及span.opnumber/span.npnumber，合并空白；不删正文数字、不改е/ё、大小写、连字符和标点。网页层偏移绑定该规则，不等于教材坐标、原始HTML字节或PDF印刷字形。原刊扫描或电子本的完整文件在本地留存不代表整部逐页语义审核。

[机器索引002](../data/processed/aspect_reference/reviews/literary_source_registry_20261029_002.json)保留11个来源组的稳定键、目标范围、版本指纹与原报告；[验收002](../data/processed/aspect_reference/reviews/literary_source_lookup_verification_20261029_002.json)完成9次真实CLI、外部工作目录、4种重签篡改拒绝及正文数字/页码标记小样核对。拒绝将b项扩成a/b整组、移动原作句子坐标、伪专家结果或越界输入。既有001的9次CLI和6种拒绝仍是其原范围验收，不能相加为语义样本。

该工具依赖项目内本地见证，不是独立离线ZIP；完整归档和报告仍含隔离资料，命令过滤不是学生授权机制。旧三层引用快照未回写这批关系；使用旧包时需要同时回查本侧表。独立专家评价0，未测自然频率，7个隔离单元保持不变。
