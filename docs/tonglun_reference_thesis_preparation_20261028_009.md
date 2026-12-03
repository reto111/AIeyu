# 论文底稿009：254离线包与引文定位

本页接续[008的数据与检索结果](tonglun_reference_thesis_preparation_20261028_008.md)，将运行包单独更新到254。008中“当时已验运行包251”为历史状态，原文及所有旧包保持。数据卡006固定当时运行包251，本页是254运行验收的补充记录，不回写旧数据卡指纹。

[254本地包](../data/processed/tonglun_reference/research_exports/traceable254_local_20261028_001/README.md)含175原ready＋49编校未批准＋30规范化未批准，469996码位/64既有派生编辑；默认175，显式开关175/224/205/254。完整单元超预算即排除，不截断，不新增模型、数据库或网络依赖。

[来源验证](../data/processed/tonglun_reference/reviews/traceable254_bundle_verification_20261028_001.json)逐对象保留旧251映射，只重读新增上040、下041/042三个原单元。254单元引文定位、64派生内容冒充原转录的拒绝、494跨页原转录短引句定位通过。五个核心函数assess/search/validate_packet/validate_response/locate_quote与251的AST相同。两次重音未知位置、实际切分星号角色和表格层级警示保留。

[冻结重放](../data/processed/tonglun_reference/reviews/traceable254_validation_20261028_001.json)四组合各184目标题（150旧题＋34同助手开发题）及16负例，共736目标命中表＋64负例表＝800次检索结果逐项重放；508项只是127目录目标×四组合的成员关系检查，未重复标题查询。旧60条已知规则题分类和理由与225v2相同；20条已见压力题仍漏6/10范围外需求、误拦2/10说明题。没有新独立题或生成验收。

[移目录CLI](../data/processed/tonglun_reference/reviews/traceable254_isolated_cli_verification_20261028_001.json)24次Python -I运行，逐次审计钩子记录：实际网络/数据库调用0、原PDF/其他项目文件读取0，每次控制性禁读夹具被拒绝一次。新三节原文引句定位均成功且不宣称original_print。篡改提示词、改动包数据均被拒绝；原包和移目录包在运行后指纹保持。该审计不是操作系统沙箱，也不是任意恶意代码防护证明。

已知语义缺口仍复现：同一字面引句被描述为“教材推荐的标准读法”，即使实际引的是错误端，也可能通过字面响应校验。validate通过仅表示结构、来源、文字与声明的来源类别通过检查，不能替代语义支持和专家评阅。

[ZIP](../data/processed/tonglun_reference/research_exports/portable254_archive_20261028_001/tonglun_traceable254_research.zip)679178字节、单一根目录下9文件，与固定运行包逐字节SHA/CRC一致；不含PDF、页图或数据库。[归档校验](../data/processed/tonglun_reference/reviews/portable254_archive_verification_20261028_001.json)通过。打包没有外发、发布或部署，指纹不是数字签名。

最新开发题combined未进top5和Q111退步继续按008保留，未借运行一致性校验宣称检索质量达标。全书审核、127隔离/139待核、55待证/73局部组件、独立复核0和学生库状态不变。
