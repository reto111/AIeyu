# 体学独立评阅中性准备包002

2026-11-01：[下载中性ZIP](../data/processed/aspect_reference/research_exports/aspect_neutral_review_20261101_002.zip)，74文件、644,142字节，SHA-256为`5db64f064049a663a4c4a0004a28d2cd0bcd740077c4127d360ff8f1c82660e8`。

包内[使用说明](../data/processed/aspect_reference/research_exports/aspect_neutral_review_20261101_002/README.md)和[评分说明](../data/processed/aspect_reference/research_exports/aspect_neutral_review_20261101_002/RUBRIC.md)使用中文。12个逐题资料页包含原问题、实际发给模型的来源、两臂共同冻结参考、原回答和拟边界；实际A编号与审阅R编号分开。166判断只保留原文和来源字段，没有本轮助手评分或判读理由。

每位评阅者各有166判断表和24响应记录表。A/B共332个判断空槽、46个可评分回答空槽；另2个HTTP失败行没有模型回答，不得打语义分。这里的332槽是旧助手包003所用166拟边界的中性新模板，不能与旧332或150模板相加称实际专家结果。当前真实独立评分仍0。

臂别、引文和来源已有候选/纠偏说明可辨认，原子边界也由助手提出，因此不能称完全盲评。中性只指没有把本轮助手的评分和理由预填给评阅者。边界可提出修改，但不得覆盖原文或直接混算新旧边界；分歧需要另存处理。

[项目外实测](../data/processed/aspect_reference/reviews/fidelity_neutral_review_export_verification_20261101_002.json)通过完整文件指纹、166字段白名单、全部空槽和12资料页的数据准备。11项格式检查包括改原证据、非法标签、重复/缺失ID、错误日期、边界修订不写理由、给HTTP失败评分与改原模板等。合成测试只在临时副本中进行，未进入包内评分表；格式有效不能证明真实身份、资质、独立性或评分正确。

评分请另存副本，原模板和教材证据由manifest约束。脚本仅标准库、无网络，无学生库、密钥、完整教材PDF或生成调用。实际ZIP已在禁止原项目读取/网络的Python审计钩子下解压验证；钩子不是操作系统隔离，manifest也不是安全签名，需结合交付指纹核对。

旧001模板版保持不变；002加强原证据绑定。当前安排见[工期004](aspect_reference_work_schedule_20261101_004.md)，原实验内容及新检索失败补充见[论文结果004](aspect_reference_paper_fidelity_results_20261101_004.md)。
