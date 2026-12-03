# 92段局部判断与限定语联合回查

新增联合查询将旧70段86处、25段限定语和4段近邻量词按稳定来源键归并，累计92个不同段。115条记录对应115个不同起讫范围，其中“不都是”与“并不都”有1对部分重叠；114个重叠区间簇只是坐标归并结果，均不能当作独立判断或负例数。旧“不说”命中“并不说明”的误命中仍按原说明保留。

| 查询范围 | 不同段 | 词串记录 |
|---|---:|---:|
| 默认原ready | 19 | 24 |
| 显式包含候选 | 77 | 98 |
| 隔离，不由查询返回 | 15 | 17 |
| 完整归档 | 92 | 115 |

项目内可从任何工作目录运行脚本绝对路径；以下命令以项目根目录为例：

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_scope_union_lookup.py stats
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_scope_union_lookup.py show --id aspect.ch14.s02.04.residual.005
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_scope_union_lookup.py lookup --query 远非所有 --include-candidates
```

`show`同时接受旧事件ID、限定语记录ID、近邻量词ID或段落ID。同段可返回多个原记录，显示交叠提示，不默默合并解释。`--example-id`回查例组所在段的范围说明，限定语关系仅为同段背景，不传播到整个例组。原86处已有的目标锚关系原样保留；无记录不表示正例。`--limit`与`--offset`只分页返回项，统计按全部筛选结果计算。

文本层为归档转录与冻结候选002，尚未挂接两处普拉东诺夫署名纠偏；涉及署名时继续用[当前版例组查询](aspect_reference_current_lookup_20261028.md)或[原作署名修正包](aspect_reference_attribution_support_20261028.md)。范围说明是助手对教材局部立场的整理，来源状态未升级，7节仍隔离，独立专家评价仍0，不测自然频率。

[联合离线包](../data/processed/aspect_reference/research_exports/aspect_scope_union_support_20261028_001.zip)解压后可直接运行同名脚本，无第三方库和项目目录依赖。包含1333余段快照用于复算选词范围，不表示1333段都已语义审核。包内完整保存隔离材料，查询过滤不构成学生权限控制。旧70段、旧25限定语工具及31项方法事实包均继续冻结。

[构建核对](../data/processed/aspect_reference/reviews/scope_union_support_build_verification_20261028_001.json)记录归并口径、来源重放与原文件一致性；[隔离运行及篡改拒绝验收](../data/processed/aspect_reference/reviews/scope_union_support_verification_20261028_001.json)记录实际验证范围。这些是数据与查询约束验证，不是专家正确率。
