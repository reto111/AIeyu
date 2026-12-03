# 体学忠实性预实验离线评阅包002

2026-11-01：[下载评阅ZIP](../data/processed/aspect_reference/research_exports/aspect_fidelity_review_20261101_002.zip)，589,779字节、118文件，SHA-256为`d29d5dcdbd666da48144122e4ee89bec3b75bef7af3ce6b89d6d0739f5d9f2db`。

包内[README](../data/processed/aspect_reference/research_exports/aspect_fidelity_review_20261101_002/README.md)、[23份原回答及失败](../data/processed/aspect_reference/research_exports/aspect_fidelity_review_20261101_002/RESPONSES.md)、[75复合单元助手初读](../data/processed/aspect_reference/research_exports/aspect_fidelity_review_20261101_002/ASSISTANT_READING.md)可直接阅读。原始请求、响应、消费标记、当前层来源与预冻参考池、150个空评阅槽均保留；没有完整教材PDF、学生库、密钥或外部调用入口。

实际24次消费=23成功+1拒绝、0重试，11完整配对=9内容+2压力；第01题另一臂未配对。50处引文能在实际发送来源连续定位，其中42正文、8修正元数据，不认证语义充分。75是模型复合单元，原子切分与主指标、完整实际引用支持仍待完成，独立专家0。

在任意解压目录用Python 3运行`python -I -B verify.py --root .`，只需标准库。[实测记录](../data/processed/aspect_reference/reviews/fidelity_review_export_verification_20261101_002.json)确认实际ZIP在项目外解压运行，通过118文件清单、24标记、23响应、引用及150空槽复查；修改响应后拒绝。Python审计钩子禁止读取原项目和网络，不是操作系统权限隔离，也不证明模型事实正确性。

原始冻结清单和provenance内项目报告按当时结构保存，外部依赖未带入；便携验证仅认证本包manifest范围，不宣称复查完整原项目。manifest不是安全签名，使用项目封存链或上述ZIP指纹核对版本。

001初次构建的清单过滤误把嵌套manifest排除，独立运行失败，未取得通过报告；保留为未验证构建，不用于交付。002区分根manifest与嵌套清单后重新构建并实测，未覆盖001或任何模型响应。

[实验结果001](aspect_reference_fidelity_pilot_results_20261101_001.md)及[剩余工期002](aspect_reference_work_schedule_20261101_002.md)说明评价边界。预计还有3—6有效工时完成助手可推进的原子评价和结果初稿；若持续投入，争取11月1日晚至2日。独立评阅者未落实，需另排3—7日，不能承诺正式论文完成日。
