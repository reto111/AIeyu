# 论文材料筛选框架：全书三层文本与来源角色

[下载筛选清单ZIP](../data/processed/aspect_reference/research_exports/aspect_sampling_frame_20261030_001.zip)，或读取[包内说明](../data/processed/aspect_reference/research_exports/aspect_sampling_frame_20261030_001/README.md)。本包把2178个教材来源组的三层文本、当前可用范围和目标来源关系放在同一张材料框架表中；它不是已经完成独立自然语料设计或专家标注的论文数据集。

| 文件范围 | 教材来源组 | 使用边界 |
|---|---:|---|
| original_ready | 511 | 默认可检索的教材转录范围，不认证全部原作措辞或语义 |
| including_candidates | 2061 | 包含默认511，候选身份继续保留 |
| archive_including_withheld | 2178 | 包含117隔离，仅供完整研究归档 |

三个范围重叠，4750条CSV／JSONL记录不是4750个独立样本。每表31列，以example_id连接其他教材资料。CSV为UTF-8 BOM；4列列表／对象按JSON保存，正文含引号或换行时按CSV解析器读取。独立自然事件数为空表示未评估，不表示事件数为0；认证字段false表示没有认证，不表示已经证明材料错误。

三层坐标分别绑定原转录、冻结候选和当前纠偏的单元全文，均为0起始Unicode码点半开区间。生成后实际重放2178×3＝6534个完整单元切片和指纹；[投影验收](../data/processed/aspect_reference/reviews/sampling_frame_projection_verification_20261030_001.json)。包内没有100单元全文，不能仅凭此包独立重做单元切片。

15组附精确来源关系，默认4、含候选11可见，另4隔离。范围是已整合的14组文学对应和1组1990教学概述平行，不代表全部历史外证覆盖。多作者例组只把出处绑定到target片段；没有侧表记录的组不作“已核”或“无出处”判断。《Аэлита》的早期／1958版异文、戏剧跨页节引、《俄罗斯性格》后出教学平行与兄弟寻幸福的教学概述均分列，不能统一称为未经改写小说原句。

19文件含6个CSV／JSONL、9份原报告同字节副本，以及README、schema、provenance和manifest。报告路径的包内映射见provenance；原作正文、原页图与完整PDF未内嵌，不能仅凭本包复核所有文学见证。[导出验收](../data/processed/aspect_reference/reviews/sampling_frame_export_verification_20261030_001.json)确认4750行格式往返、9报告副本和19个ZIP成员一致。

论文使用时先确定统计层：研究教材如何呈现例证，可使用教材组和片段；研究未经改写文学构式，需逐条结合实际版本与范围；研究自然频率，另需独立语料抽样与重复关系处理。准备训练或评估语义标签，仍需真实标注；[评阅流程](aspect_reference_semantic_review_copy_20261028.md)不能由工程核验代替。

新增原页阅读0、来源升级0、专家评价0；七个隔离单元不放行。此包可配合[全书查询003](aspect_reference_current_lookup_20261030_001.md)、[九组论文版本论证](aspect_reference_paper_quotation_versions_20261029_002.md)和[14组文学注释包](aspect_reference_literary_notes_export_20261029_002.md)。旧引用快照与旧包不回写；本归档不是学生发布包。
