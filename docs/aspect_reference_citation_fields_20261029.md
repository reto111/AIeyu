# 论文附录用引用快照字段字典

本字典对应[三层引用快照](aspect_reference_citation_snapshot_20261028.md)的冻结001版；[机器可读字典](../data/processed/aspect_reference/reviews/citation_field_dictionary_20261029_001.json)绑定该包清单和读取器指纹。CSV共有23列，JSONL共有27个键，二者合计29种字段；字段数不是语料量或核验事件数。本次不改旧快照、不新增语言学标签。

三个文本层分别保存归档原转录、冻结候选002和追加已证实署名纠偏的当前候选。六个字符偏移从各自单元全文的0起始位置计数，范围为左闭右开[start,end)。按Python Unicode字符串计数，不是UTF-8字节、PDF字形、词序或Excel单元格内位置。组合重音等若占多个码点就分别计数；切片前不得归一化、去空白或替换换行。JavaScript字符串位置按UTF-16计数时不能直接当作该坐标。

| 字段 | 类型 | 含义与空值解释 |
|---|---|---|
| `example_id` | string | 教材来源组的稳定主键；同组可含多个句子、问答、词对或译文，不等于独立自然句。 |
| `source_unit` | string | 所属来源单元的稳定键；六个偏移量均以该单元各版本全文为坐标基底。 |
| `state` | enum | original_source_ready：按既有原转录条件默认查询；model_editorial_candidate：须显式包括候选；withheld：仅完整研究归档。不是语言正确性或专家通过标签。 |
| `collection_kind` | enum | numbered_group 为既有编号组；inline_supplement_group 为既有行内补充组。不是文体、时体或可接受性分类。 |
| `pdf_pages` | semicolon_integer_list | 仅CSV：page_evidence.pdf_page 去重后按数字升序串联，1起始PDF物理页序；不是书内页码。 |
| `printed_pages` | semicolon_string_list | 仅CSV：page_evidence.printed_page 按出现顺序去重串联，保留字符串。不能由PDF页序统一减常数推算。 |
| `source_text` | string | 归档原转录的本组切片；不是原PDF图像或本批重新核对后的全文。 |
| `frozen_candidate_text` | string | 冻结候选002单元的本组切片；保留当时编辑，后续撤回及纠偏另层表达。 |
| `current_corrected_candidate_text` | string | 冻结候选基础上追加两处已证实普拉东诺夫署名纠偏的本组切片；未套用待核Стрехнин建议，不表示候选整体审核通过。 |
| `source_start` | integer | 原转录单元全文中本组的起始偏移（含）；0起始Unicode码点计数，采用Python字符串[start:end]语义。 |
| `source_end` | integer | 原转录单元全文中本组的终止偏移（不含）；0起始Unicode码点计数，采用Python字符串[start:end]语义。 |
| `frozen_candidate_start` | integer | 冻结候选单元全文中本组的起始偏移（含）；0起始Unicode码点计数，采用Python字符串[start:end]语义。 |
| `frozen_candidate_end` | integer | 冻结候选单元全文中本组的终止偏移（不含）；0起始Unicode码点计数，采用Python字符串[start:end]语义。 |
| `current_corrected_candidate_start` | integer | 当前署名纠偏候选单元全文中本组的起始偏移（含）；0起始Unicode码点计数，采用Python字符串[start:end]语义。 |
| `current_corrected_candidate_end` | integer | 当前署名纠偏候选单元全文中本组的终止偏移（不含）；0起始Unicode码点计数，采用Python字符串[start:end]语义。 |
| `source_unit_sha256` | sha256_hex | 原转录单元全文的UTF-8字节SHA-256，不是本组切片哈希、PDF哈希或文件路径。 |
| `frozen_candidate_unit_sha256` | sha256_hex | 冻结候选单元全文的UTF-8字节SHA-256，不是本组切片哈希、PDF哈希或文件路径。 |
| `current_candidate_unit_sha256` | sha256_hex | 当前署名纠偏候选单元全文的UTF-8字节SHA-256，不是本组切片哈希、PDF哈希或文件路径。 |
| `author_correction_record_id` | nullable_string | 本组正文实际涉及署名纠偏时的记录ID；下游组仅坐标移位时仍可为空。 JSON null / CSV空字符串：本组没有直接署名纠偏记录，不能推断整个单元无改动。 |
| `scope_record_ids` | string_array / CSV_semicolon_list | 与本组来源范围相交的段落中出现的范围线索记录；只作回查，不能将局部判断传播到整组。 JSON [] / CSV空字符串：此快照没有挂接该类记录，不代表全组无问题。 |
| `unstarred_fragment_ids` | string_array / CSV_semicolon_list | 与既有组挂接的局部无星号片段；只作回查，不能将局部判断传播到整组。 JSON [] / CSV空字符串：此快照没有挂接该类记录，不代表全组无问题。 |
| `book_marker_record_ids` | string_array / CSV_semicolon_list | 挂接本组的教材星号或前缀问号记录；只作回查，不能将局部判断传播到整组。 JSON [] / CSV空字符串：此快照没有挂接该类记录，不代表全组无问题。 |
| `literary_excerpt_status` | enum | known_noncontiguous_relative_to_electronic_witness：已记录相对所选电子本为非连续节选；not_assessed_by_this_snapshot：此快照未作该项判断。后一项不能改作完整原作句。 |
| `page_evidence` | object_array | 仅JSONL：每项含pdf_page（1起始整数）、printed_page（字符串）、render_sha256和review_sha256（既有渲染与审核文件指纹）。指纹不等于本批看过原页；快照未嵌入这些图片或原PDF。 |
| `source_text_sha256` | sha256_hex | 仅JSONL：原转录本组文本UTF-8字节的SHA-256，区别于完整单元哈希。 |
| `frozen_candidate_text_sha256` | sha256_hex | 仅JSONL：冻结候选本组文本UTF-8字节的SHA-256，区别于完整单元哈希。 |
| `current_corrected_candidate_text_sha256` | sha256_hex | 仅JSONL：当前署名纠偏候选本组文本UTF-8字节的SHA-256，区别于完整单元哈希。 |
| `whole_group_acceptability_inferred` | boolean_false | 仅JSONL：固定false，导出不作整组可接受性推断。 |
| `independent_natural_observation_count_inferred` | boolean_false | 仅JSONL：固定false，导出不将来源组视作独立自然观察数。 |

JSONL的列表与null按原类型读取。CSV用UTF-8 BOM，三个关联ID列表以分号连接，PDF页序升序去重，书内页码按原证据出现顺序去重；JSONL保留完整page_evidence，两个扁平页码列表不能替代页与证据指纹的对应关系。字段可能含逗号、双引号和换行，必须用CSV解析器，不能用split(',')、物理行数或Excel自动类型推断替代。CSV未给文本增加防公式前缀；需用明确的文本列导入方式，保持原字符和坐标。

三个关联字段分别回查联合范围读取器的records、fragments.json的fragments、markers/records.jsonl；对应路径见机器字典reference。范围线索可能位于同段、在例句引文之外；未挂接记录不等于语言正确。author_correction_record_id仅指本组直接署名纠偏，空值不意味着单元全文没有其他编辑，单元前部改字也可能只移动本组坐标。当前层两处署名改变中一处仍隔离；不因本字典开放。

实际可见候选例 `aspect.ch02.s04.03.example.009.01`（PDF113／书内93页）：原转录范围[3092,3394)，冻结候选[3094,3396)，当前候选[3094,3397)。三层分别取各自单元全文后再切片；不能拿原转录坐标截取当前候选，或把整个单元SHA与本组文字SHA比较。该例仅演示坐标，model_editorial_candidate仍须显式查询。

默认original_ready为511组，including_candidates为2061组且包含上述511组；完整groups_archive为2178组，另外117组withheld仅研究归档。不得将三个导出文件相加，也不能把组数当作独立自然句数、正负例数或测得频率。完整归档有隔离全文，文件过滤不是学生权限控制。

论文数据说明可写为：“引用导出以教材来源组为单位，保留原转录、冻结编辑候选与追加署名纠偏三个文本层，并分别记录来源单元内的Unicode码点半开区间。原页证据、单元及切片指纹和局部记录关联用于回查；该表示不推断整组可接受性或自然观察的独立性。候选与隔离状态按原有规则保留。”适用于材料表示说明，不能据此报告理论正确率或专家一致性。

[字段与数据核对记录](../data/processed/aspect_reference/reviews/citation_field_dictionary_verification_20261029_001.json)覆盖两份实际CSV的列序和2572条解析记录、2178组共6534个三层切片、包内关联ID与58个固定文件指纹；未新增原页目视核对、专家评价或自然语料频率测量。
