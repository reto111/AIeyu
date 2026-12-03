# 论文审阅用文学引例注释表：JSONL／CSV

[下载注释表包](../data/processed/aspect_reference/research_exports/aspect_literary_notes_20261029_001.zip)，也可直接看[中文定位表](../data/processed/aspect_reference/research_exports/aspect_literary_notes_20261029_001/notes_zh.md)。17个文件导出当前原作回查003的12个既有来源组、8部作品，附三层精确目标片段、原页、版本说明、原作见证URL和7份同字节原报告。可以直接筛选和用于论文审阅，无需运行查询命令。

| 表名 | 来源组数 | 用途 |
|---|---:|---|
| original_ready.jsonl／csv | 2 | 该注释子集的默认范围 |
| including_candidates.jsonl／csv | 8 | 显式候选，包含上述2组 |
| archive_including_withheld.jsonl／csv | 12 | 完整研究注释归档，另含4隔离组 |

这里的2／8只属于已定位文学注释子集；整库默认511／显式2061来源组保持。三个导出范围相互包含，不可相加；22行CSV解析记录来自同一12组，不是22个独立语料样本。

每条注释保留target_source_text、target_frozen_candidate_text、target_current_candidate_text，及各自start/end和SHA-256。坐标属于相应版本单元全文的0起始Unicode码点半开区间；不属于CSV单元格、原作HTML或PDF字形。target_scope限定作品对应的实际教材片段，多作者a/b例组只有被核项继承该对应。source_unit类指纹对应全文，target类指纹对应切片，两者不能直接比较。

JSONL的witnesses按角色保存网址；CSV的witness_urls只是分号连接，详细角色应读JSONL。CSV为UTF-8 BOM，逗号分隔并按规范引用逗号、双引号和换行；按CSV解析器读取，文本列按文本导入，不自动替换字符。current_pagination_status为空表示该条没有原印分页追加记录，不表示整句已经核原印；本批已确认的一条为原印612页与电子重排610页的精确映射。

scope_note_zh保留主要限制，包括《俄罗斯性格》的教学平行并非已证实传承、《霍尔斯托梅尔》旧AS-TI-055不计新错误、Стрехнин的原印地名与节选仍未决、普拉东诺夫另一组仍隔离等。独立专家评价0，整组归属推断及自然频率标志均为false；这些是材料边界，不是质量分数。

source_report_path是项目内原报告路径；provenance.embedded_report_paths给包内副本位置。7份报告保留各自历史时点，当前原印分页读取新列及追加报告。包内没有小说、教学读本、语法原印正文／图片，也没有完整100单元全文；可以审阅这些目标片段及注释，不能单凭本包离线重核全部原作或重渲染原页。来源原件仍按项目指纹回查。完整归档及报告含隔离内容，不是学生发布包或授权边界。

[导出核对](../data/processed/aspect_reference/reviews/literary_notes_export_verification_20261029_001.json)核对12组目标的三层投影共36个、三份CSV共22条解析记录、7份原报告和ZIP全部17成员字节一致。本批不新增原页目视核对、语义判断、原作独立事件或来源放行。

历史单位更正：007摘要中“36组三层切片”的说法应读作“12组三层文本，共36个切片”；007统计与验收实际均为12组，不是新增36来源组。本次目标片段三层投影也为36次，不能把两次工程核对相加为语言学样本。
