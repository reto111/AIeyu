# 主张支持评阅：去参考标签分发与空表统计

已把旧16个手写主张夹具整理为两份不同顺序的本地分发材料，每份16项，隐藏助手参考标签、旧A–D类型编号及构造分组；保留完整原转录、研究快照、引句、候选编辑和原PDF页。协调映射与统计脚本单独置于analyst目录。分发时只复制对应reviewer目录给一名评阅者，并另行提供原PDF；当前没有发送给任何人。

这仍是同一批16项/32填写槽的替代分发形式，不能再加到旧16项上，不能当新增32次评分，也不与原139内容项/278空槽合计。原夹具是同助手有意构造的正负例，不是模型输出或自然采样正确率数据。旧文件仍在项目内，移除分发包中的参考标签不能保证评阅者从未看过旧材料，所以实际盲化、身份、独立性和专家资格仍未认证。

当前两表全部空白：完成0、完整配对0，一致率和κ均为空，独立评分0。脚本只读取另存的填写副本，不改封存空表、原夹具或数据库。填写必须完整，缺省项全部null；身份、是否独立、是否读原图/上下文如实声明。四类supported/contradicted/insufficient/cannot_judge均为名义类别，cannot_judge不作空白。

统计区分完成表、配对和声明独立且均已读原图/上下文的子集。全部配对只给原始一致率，不假定其独立；仅固定两名不同评阅者的合格子集给未加权Cohen κ。空样本、预期一致率为1、多人混用或跨槽身份重叠均不输出有效κ。公式及边际分布定义核对[scikit-learn作者官方文档](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html)；本实现只用Python标准库Fraction，不新增依赖。该统计不证明主张正确，不自动作争议裁定。

检查已覆盖原案例内容/指纹和映射保持、两份次序不同、参考标签缺席、全部空表、隔离CLI；另用内存合成数据核对文档例κ=0.6875、完全反向=-1、多类别完全一致=1、单一类别退化为空，以及未读原图/多人混用的排除逻辑。重复项、旧指纹、半填、无效时间/标签、字符串布尔和同身份独立双填均被拒绝。合成记录没有写入真实评阅表，不能当实际评分或正确率。

- [分发包003](../data/processed/tonglun_reference/research_reviews/support16_distribution_20261028_003/README.md)
- [评阅者A说明](../data/processed/tonglun_reference/research_reviews/support16_distribution_20261028_003/reviewerA/README.md)、[评阅者B说明](../data/processed/tonglun_reference/research_reviews/support16_distribution_20261028_003/reviewerB/README.md)
- [协调与命令](../data/processed/tonglun_reference/research_reviews/support16_distribution_20261028_003/analyst/README.md)
- [实际空表与合成逻辑校验](../data/processed/tonglun_reference/reviews/support16_distribution_verification_20261028_002.json)
- [方法来源记录](../data/processed/tonglun_reference/external_evidence/review_agreement_method_20261028_001/source.json)

本包不改变233快照、93候选或原175/127/139状态；零新增生成调用、零外发评阅，整体专家与语义审核仍未完成。
