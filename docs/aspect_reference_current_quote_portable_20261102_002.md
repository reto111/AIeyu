# 当前理论知识库与页级引文定位离线包002

2026-11-02完成项目外验证。[下载ZIP](../data/processed/aspect_reference/research_exports/aspect_current_theory_research_20261101_002.zip)，27文件、9,084,683字节；[使用说明](../data/processed/aspect_reference/research_exports/aspect_current_theory_research_20261101_002/README.md)。文件名保留开始打包时的11月1日，验收日期为11月2日。

SHA256：`337ede17c8a4e24c6af6dd50951f0c4309a7e791aea89837c7a1b54bf231f432`。旧[20文件包001](aspect_reference_current_theory_portable_20261101.md)不覆盖。

本版在原准备与引用校验能力上增加按单元查引句、93单元来源重放，以及50处真实模型引用的预期定位记录和12个实际来源记录。默认40、显式候选93含默认、7隔离不变；全部模型引用和字符来源结果均能在解压后的包内重放。

## 实际验证

[项目外验收](../data/processed/aspect_reference/reviews/current_quote_portable_verification_20261101_002.json)使用Python隔离启动、临时解压目录和项目外工作目录，并注册禁止原项目读取及网络访问的Python审计钩子。93单元的完整重放结果及50处定位逐项等于冻结预期；定位命令行入口实际运行；默认候选拒绝、隔离拒绝和来源指纹改动拒绝通过。119次SQLite连接均为包内只读URI。此项是运行时约束测试，不称操作系统权限隔离。

测试先发现两项重放夹具问题，均已纠正，ZIP字节没有改变：

1. 重建来源时把source_id放在JSON末尾，会改变元数据引文的序列化字符位置。正文和元数据内容并未变化；按原请求字段顺序重建后，50处记录完全一致。元数据位置因此只对保存的那份JSON序列化成立，不是教材页码或与字段顺序无关的坐标。
2. 单独在配置文件末尾加空白会被包清单字节指纹发现，但不改变来源语义，来源读取器不会仅因空白拒绝。测试现分别检查字节变化被清单发现、实际来源指纹改动被读取器拒绝，避免把格式变化冒称来源篡改防护失败。

包内成员检查、临时改动后的恢复检查均通过。没有修改原项目冻结包、数据版本、模型响应或评分。检查程序见[独立验收入口](../scripts/verify_aspect_current_quote_package.py)，新查询入口见[按单元定位](../scripts/locate_aspect_research_quote.py)。

## 可以支持的论文说明

研究材料的页转录、编校候选及当前纠偏层可以在项目外重放；其可复核性不依赖原工作目录。93单元的343,709个当前字符有来源记录，281个字符属于编辑派生。50处真实引用中41处为连续归档转录、1处涉及当前署名纠偏、8处只在研究元数据中。位置一致不表示语言学判断正确或论证充分，专家评分仍为0。

本包不含教材完整PDF、25页教材图或原始完整模型响应。页图在[35文件阅读附件](aspect_reference_pilot_quote_pages_20261101_001.md)，原始响应在[评阅包003](aspect_reference_fidelity_review_package_20261101_003.md)。中性独立评阅另用[中性包002](aspect_reference_neutral_review_20261101_002.md)，本包用于来源重放，不替代评分材料。

研究SQLite仍保存隔离及其他用途归档，不是文件级保密或学生发布边界；包无学生库、密钥或外部模型调用能力。没有部署、上传或发给评阅者。真实评阅人员与开始日尚未落实，剩余时间见[安排005](aspect_reference_work_schedule_20261102_005.md)。
