# 229单元可溯源本地证据包

[本地包001](../data/processed/tonglun_reference/research_exports/traceable229_local_20261027_001/README.md)支持冻结229快照的检索、证据包重放、逐字引句页定位和响应结构检查。标准库运行，不连接网络、数据库或生成接口；默认175，编校层224、规范化180、两项229。包内含未批准正文，仅作本地研究审计，未接学生端。

数据固定候选003的229快照，64处快照编辑、403255个Python len码位，不随当前005的93建议自动更新。原225份映射保持，新增4个单元；原175 ready、127隔离、139待核不改。

在包目录运行：

```powershell
python -I rag229.py prepare --question "绝对同义词和相对同义词有哪些差别，同义词列的核心词有什么特点？" --allow-editorial --output packet.json
python -I rag229.py validate --packet packet.json
python -I rag229.py locate --code v1.lexicology.ch03.sec03.unit02 --quote "бегемот/гиппопотам"
```

这些命令只生成或检查本地证据，不向模型发送请求。页号基于归档转录片段；snapshot_text不代表original_print，派生范围不能宣称原转录。核图仍需原PDF，包不含页图。

[来源与引用检查](../data/processed/tonglun_reference/reviews/traceable229_bundle_verification_20261027_001.json)通过229来源、64处派生原转录声明拒绝、424条跨页引句和13类负向检查。所有同文位置保留，整节超预算便排除，不截断。仍能将有效引句配在无关主张下，结构和字面检查不等于蕴含判断。

[预先冻结的复验协议](../data/processed/tonglun_reference/rag/traceable229_validation_protocol_20261027_001.json)与[实际结果](../data/processed/tonglun_reference/reviews/traceable229_validation_20261027_001.json)：四层636份目标命中表＋64份负例命中表共700份逐项一致；127标题×4只检查层成员关系508次，没有重跑508次标题查询。旧60道规则题全部重放，判断相较225 v2无变化；原压力20仍漏6/误2。全部是已知题复验，新独立题0，不称新语义准确率。

[移目录进程检查](../data/processed/tonglun_reference/reviews/traceable229_isolated_cli_verification_20261027_001.json)：10次CLI在Python -I及审计钩子下运行，原包和副本指纹不变，网络/数据库/原PDF/其他项目文件访问0。审计钩子不是操作系统安全沙箱，不能据此担保任意恶意代码。

需求规则和词面排序的函数AST与225 v2相同，未根据本轮结果改规则；旧225包保持。完整字形/词内斜体/调核、独立专家、语义支持与正式生成实验仍未完成。独立评分0、收费OCR及生成外调0。
