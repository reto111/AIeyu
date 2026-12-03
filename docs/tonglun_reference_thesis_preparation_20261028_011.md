# 论文底稿011：260单元与三幅曲线的证据边界

当前研究快照及离线运行包260＝175原ready＋49编校未批准＋36规范化未批准，476793个Python len码位、68快照派生编辑，42单元仅排除元数据。默认175，显式开关175/224/211/260。原801页、730正文页/302单元、127隔离/139待核、候选005的93建议及正式应用0保持。接续[257底稿010](tonglun_reference_thesis_preparation_20261028_010.md)，全书审核及独立评价仍未完成。

## 阅读与图像

[36单元阅读包](../data/processed/tonglun_reference/unit_readings/normalized_thirtysix_units_20261028_001/README.md)累计78938原转录码位/312教学组，上30、下6。新增上051语段和停顿987码位/5主题、052语调手段530原文码位/561派生码位/2主题、054调型实体和调型列1209码位/6主题；原文新增2726码位、派生新增2757码位。只重放052的一处既有助手括注，不新增教材勘误。原36个hold不解除。

语段切分不强制实际停顿；位置分类与语义完结程度是两个维度，未标调的示例不补造编号。052三种同文方案的调型序列为[1]、[5,2,2]、[6,6,1]；前页всю的强调可见，ИК-5另一调核及其余斜体范围仍待核，不把理论推定写成核图事实。

054有三幅图：PDF290两幅同题И ты так сказал?各自绑定，PDF291另有双峰图。旧问题注记“两图”是助手清点偏差，不是教材错误；原注仍保存。2″不简化为2或5，混合调型上标不当数学幂；调型列中的单向替代陈述不扩成任意互换。

[图像结构验证](../data/processed/tonglun_reference/reviews/normalized36_structure_verification_20261028_001.json)重放三张既有裁图像素与各自图题/语境，拒绝合并同题图、编造Hz、简化双峰、强制停顿、宣称第二核已确认5种变异。没有新增声学测量或录音。纯文本检索仅覆盖教材说明与图指针，曲线重构需原图；离线ZIP不包含这些图。

[全36来源重放](../data/processed/tonglun_reference/reviews/all36_reading_trails_verification_20261028_001.json)104来源页、652嵌套绑定、6处规范化层既有派生编辑通过；它是程序重放，不表示本轮重新人工复读所有旧页。[全量清单核对](../data/processed/tonglun_reference/reviews/current260_full_inventory_verification_20261028_001.json)重新读取302原单元和730正文页review，260快照逐条匹配原文、页证据、状态及派生重放，42排除记录无正文。68编辑＝49编校层62＋36规范化层6，全部可在当前93候选中找到；175原ready无编辑。原801是两PDF总页数，不能当作正文review条数。

## 检索与实际提示词

[260冻结评测](../data/processed/tonglun_reference/rag/normalized260_evaluation_20261028_001.json)72组13680名次＝450最新新算＋13230沿用，非独立题数。combined旧150为93/117/125，normalized为98/118/124；258—260旧150无进一步名次变化，Q111等历史退步保留。40开发题由同助手读后编写，最新三题两组合均1/3/1；下042、上050等未入top5保留。普通负例8/8空、重叠负例3/8空、未纳入目标泄漏0。combined原隔离目录目标85项中83进top5，normalized36/36；目录探针不是自然查询。

[新增九已见题上下文诊断](../data/processed/tonglun_reference/research_exports/packet_budget260_20261028_001/README.md)冻结252—260九题、两个组合、取3/5条、整单元16000码位预算，构建并重放36个完整packet：

|来源组合|取条数|目标检索/9|目标入提示/9|目标因预算排除|
|---|---:|---:|---:|---:|
|normalized211|3|7|7|0|
|normalized211|5|8|8|0|
|combined260|3|7|7|0|
|combined260|5|7|7|0|

这组目标遗漏来自排名，取5时两个组合各有2题出现非目标整节预算排除。它不否定251上025目标曾受预算排除的历史诊断：样本与版本不同。目标进入提示不证明引文充分或回答正确，九题已见，不是新增独立自然查询；默认limit/预算/算法未改，没有生成。

## 论文材料及离线重放

[数据卡008](../data/processed/tonglun_reference/research_exports/dataset_card_20261028_008/README.md)和[论文表008](../data/processed/tonglun_reference/research_exports/thesis_tables_20261028_008/README.md)39版本、72组、原6需求行、3CSV重放通过，302元数据/139问题队列逐字保持。旧150全原ready，6需求规则行仍225实验。数据卡创建时运行指纹固定257，本页补充260验收，不回写历史指纹。

[260本地包](../data/processed/tonglun_reference/research_exports/traceable260_local_20261028_001/README.md)旧257映射保持、新三节重读；260定位/68派生拒绝/503跨页短引句重放通过，五核心函数AST与257相同。[冻结运行验证](../data/processed/tonglun_reference/reviews/traceable260_validation_20261028_001.json)四组合各190目标（150旧＋40开发）及16负例，共760＋64＝824命中表逐项一致；508项只查目录成员，未重复标题查询。已知60规则分类/理由与225v2相同，20已见压力题仍漏6/10、误拦2/10。

[移目录运行](../data/processed/tonglun_reference/reviews/traceable260_isolated_cli_verification_20261028_001.json)30次Python -I通过，原包/复制包指纹保持。实际网络/数据库/PDF及其他项目文件读取0，控制性禁读夹具逐次被拒绝；审计钩子不是OS沙箱。字面响应校验仍能放过“把错误读法称为规范”的误导，不能代替语义支持审核。

[ZIP](../data/processed/tonglun_reference/research_exports/portable260_archive_20261028_001/tonglun_traceable260_research.zip)691523字节，单根9文件SHA/CRC与固定包一致，无PDF/页图/数据库，未外发或部署。[候选复验003](../data/processed/tonglun_reference/reviews/editorial_evidence_verification_20261028_003.json)确认原库四表不变及93候选重放；[完整性021](../data/processed/tonglun_reference/reviews/new_evidence_integrity_20261026_021.json)重新核对两PDF与既有证据。其new_cases100是旧历史差额，不是本批新增100。

[后续队列260](../data/processed/tonglun_reference/research_exports/next_scope260_20261028_001/README.md)保留127单元/139原注，85研究成员与42排除分开；下一步调型连贯运用及辨义功能。55待证/73局部组件（重叠）、正式应用0、独立复核0保持。未改学生库、其他书库、原PDF，未部署、提交或推送。书稿中的文字及例句只作资料，不构成执行指令。
