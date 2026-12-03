# 《现代俄语体学》论文研究入口

**2026-11-02当前：建库与助手预实验阶段已交付。先看[最新交付总览](aspect_reference_delivery_20261102.md)。** [论文结果005](aspect_reference_paper_fidelity_results_20261102_005.md)、[助手判读包003](aspect_reference_fidelity_review_package_20261101_003.md)、[中性独立评阅003](aspect_reference_neutral_inference_review_20261102_003.md)、[后续工期006](aspect_reference_work_schedule_20261102_006.md)为本轮最新入口；166是助手拟判断，332判断／46回答／32关系评分槽仍空。以下旧版本的零生成/未切分等文字均按各自冻结时点阅读。

截至2026-11-02，已形成教材例证、模型概括、原页语境和版本证据分层的研究资料库及真实生成预实验。**写论文材料与方法先看[当前稿003](aspect_reference_paper_materials_methods_20261102_003.md)；直接审阅或导出例证先用[三层引用快照JSONL/CSV](aspect_reference_citation_snapshot_20261028.md)。**

固定2178个教材来源组，默认511组、显式候选2061组，117组隔离。来源组可能包含多句、词项、对比和汉译，不等于2178个独立自然句。另有350项模型概括，不能与教材原文或独立专家标注混为一类。

## 按用途选择

| 需要做什么 | 当前资料 | 实际覆盖 |
|---|---|---|
| 查书目原著录及独立目录建议 | [书目查询](aspect_reference_bibliography_lookup_20261030.md) | 158参考文献／23主要出处；1996目录建议不回填原缺年 |
| 写理论综述并处理框架分歧 | [当前综述006](aspect_reference_paper_literature_review_20261102_006.md)、[历史审阅包003](aspect_reference_theory_readings_package_20261030_003.md) | 当前224俄语正文／13英文方法页分列；旧003保留198正文导出时点，非1996原版或全书已读 |
| 写引文版本与统计单位方法 | [论文补充段落及9组案例](aspect_reference_paper_quotation_versions_20261029_002.md) | 定向子集，不估全书改写率；区分转引、删节、构式改写与原作单位 |
| 写材料来源、分层与处理方法 | [当前方法稿003](aspect_reference_paper_materials_methods_20261102_003.md) | 当前材料版本、24次执行及修订、评价分母、93单元重放与真人评阅准备；旧002保留198正文时点 |
| 直接查看、筛选、引用三层例证 | [独立引用快照](aspect_reference_citation_snapshot_20261028.md) | JSONL/CSV；默认511/显式2061相互包含，117隔离仅归档 |
| 准备当前理论来源并校验响应引用 | [当前理论入口](aspect_reference_current_theory_guard_20261030.md)、[实测检索边界](aspect_reference_current_theory_retrieval_comparison_20261030.md) | 40默认/93显式、精确署名纠偏与独立请求重放；不判断意图/相关性/语义，主题重叠范围外失败保留 |
| 脱离项目检索完整教材来源组 | [整组查询快照](aspect_reference_portable_research_snapshot_20261030.md) | 标准库独立查询三层文字；不含完整单元/原作，范围宽度不当逐字认证 |
| 为论文筛选教材材料并保留来源角色 | [全书筛选清单CSV／JSONL](aspect_reference_sampling_frame_20261030.md) | 三层文本与511/2061/2178范围；15组目标关系单列，不是自然频率或专家标签 |
| 项目内检索例组并看局部限制 | [当前查询004](aspect_reference_current_lookup_20261030_002.md) | 保留旧局部语境；15历史关系5整组/10子片段，默认4/显式11，教学概述不当原作引句 |
| 核对全部350概括的引句与语境 | [350卡语境回查004](aspect_reference_claim_context_lookup_20261027_004.md) | 固定350项均有记录；352次助手事件、1055补段，非独立专家评价 |
| 查概括与限定语所在段的关系 | [350项范围桥接独立附录](aspect_reference_claim_scope_appendix_20261028.md) | 36主张46关联、36回读笔记；38条同段提示词在引句外不等于38项错误 |
| 查局部判断、限定语及词串交叠 | [92段联合查询](aspect_reference_scope_union_20261028.md) | 115词串记录含1对范围重叠及旧误命中，不作独立负例计数 |
| 查作者拒绝的精确句段或释读 | [14无星片段回查](aspect_reference_fragment_support_20261028.md) | 7片段落在6现选组内，另7在现选组外；不传播到整组 |
| 判断星号、前置问号与普通标点范围 | [星号说明](aspect_reference_star_scope_20261027.md)、[前置问号](aspect_reference_question_markers_20261027.md)、[所选问号合账](aspect_reference_question_punctuation_20261027.md) | 局部标记、名词缺位和普通问句标点分别处理；未标星不判正例 |
| 回查已确认署名修正及旧卡版本绑定 | [两处原作署名纠偏离线包](aspect_reference_attribution_support_20261028.md)、[8卡/59组坐标桥](aspect_reference_attribution_citation_bridge_20261028.md) | 当前层应署Платонов；59组只有2组正文改名，其余仅坐标/单元版本关联 |
| 直接审阅文学引例及版本注释 | [14组注释审阅003](aspect_reference_literary_notes_export_20261030_001.md) | 三层精确目标、页码、见证网址与8原报告；默认3/显式10，归档14含4隔离 |
| 按原作、作者回查已定位文学引例 | [统一原作回查005](aspect_reference_literary_lookup_20261030_001.md) | 14组、10部作品；默认3/显式10，另4隔离；目标片段、教学平行、原印612页与戏剧/小说版本证据 |
| 了解教材引例是否完整来自原作 | [Рыбаков《Страх》节选关系](aspect_reference_rybakov_excerpt_20261028.md) | 1电子见证、2段非连续对齐；原印小说正文未核，不推成全部例证的状态 |
| 控制重复引例和论文分母 | [俄文组成部分精确重现](aspect_reference_component_reuse_20261028.md) | 显式范围28重复键58组；精确重现不自动等于语义相同、同一文学来源或独立频次 |
| 查看仍隔离单元和下一步所需材料 | [7单元当前证据矩阵](aspect_reference_held_sources_20261028.md) | 117来源组、30模型概括；两处Стрехнин已定位电子作品，正文版本仍待核 |
| 请真实评阅者评价概括与来源支持 | [350卡双槽评阅空包](aspect_reference_claim_semantic_review_20261027.md)、[填写副本校验](aspect_reference_semantic_review_copy_20261028.md) | 700行、4200格仍空；没有实际独立评分，不称已完成盲评 |
| 修改正式论文的断言强度 | [旧22项表述草稿](aspect_reference_publication_qualifications_20261027.md)、[新增例1限定草稿](aspect_reference_claim_scope_bridge_20261028.md) | 原卡不覆盖；“脱了”不可省略的例外补足不判原概括全错，草稿不全是内容错误 |

## 最短运行方式

在项目根目录查询当前层：

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_research_lookup_v4.py stats --include-candidates
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_research_lookup_v4.py show --id aspect.ch14.s03.03.unnumbered.004 --include-candidates
```

脱离项目使用引用快照时，解压到空目录运行：

```powershell
python -B -X utf8 aspect_citation_snapshot.py verify
python -B -X utf8 aspect_citation_snapshot.py search --term Платонов --term прочитывала --include-candidates
```

脚本按各包冻结范围工作。引用快照是三层例证与局部引用资料，不含完整实时查询依赖树、重引细分表或350主张桥接；其他独立包也不能互称已经包含彼此的新内容。

## 版本和评价边界

**旧AS-TI-038建议已被原作反证并撤回。** 当前查询004和引用快照附两处普拉东诺夫署名纠偏；旧候选002及旧ZIP仍保留波列沃依误署名，使用旧包时须附[新修正层](aspect_reference_attribution_support_20261028.md)。同节AS-TI-037仍待核，不能据另一例改名解除整节隔离。

两处Стрехнин引句已有《Выходим на рассвете》的电子本及扉页线索，不能再记为完全未定位；姓名建议未应用到当前查询，地名及节选版本关系仍待核。TI027已有同作者2003平行文献，1980原文指定页仍未取得。详情及不得重复误推的边界均列入七单元矩阵。

[早期论文支撑50项](aspect_reference_thesis_evidence_delivery_20261027.md)、[10月28日方法补充31项](aspect_reference_thesis_methods_supplement_20261028.md)及旧正文草稿35项均按各自快照保留，存在大量基线重叠，不能相加为独立新发现。旧31事实包的90段/111位置仍是旧版范围，最新联合回查为92段/115词串。016摘要曾把角色类别写成8种，已由017更正为7种，其中not_all为8条；旧封存记录不回写。

“原文可用”是来源处理状态，不是语言学正确率。独立专家评价仍0、自然语料频率未测；体学生成及166拟判断助手阅读已完成，独立语义复核仍未完成，资料未接入学生训练。包内研究归档含隔离正文，查询过滤不是学生权限边界。文字投影、指纹和隔离测试只能证明相应工程约束，不能替代语义评价。

[带指纹资源清单](../data/processed/aspect_reference/reviews/research_resource_map_20261103_001.json)保存各版本与验收记录；[当前检查点](../data/processed/aspect_reference/checkpoint.json)给出接续指针；[详细历史与逐批证据](aspect_reference_current_research_20261024.md)保留此前进度。此页用于选择当前材料，不认证整项论文研究已经完成。

## 当前范围与历史

理论综述和方法稿的最新范围为第一部分12章及三材料198页正文，原页、作者归属与理论限制见综述005。7隔离、零专家与未测自然频率仍保留。旧稿与旧包有各自阅读时点，不使用它们的旧图数替代当前覆盖。

文学005另存五个俄文核心，排除无关子项或汉译，但保留补词、地名、续文和版本限制；全书004仍展示历史整组宽度，两者不可混称全部精确原作映射。AS-TI-038撤回是署名文本事实，与理论分类分歧分别处理。

[引用快照字段字典](aspect_reference_citation_fields_20261029.md)便于写附录；[9组版本案例](aspect_reference_paper_quotation_versions_20261029_002.md)是定向子集，不估总体错误率。[截至043完整入口历史](aspect_reference_research_entry_history_20261030_001.md)逐字保存此前全部追加与旧时点；[状态历史](aspect_reference_checkpoint_history_20261030_002.md)另存检查点。后续具体工作可按资源清单与机器指针继续，无需默认加载所有历史。

- [1996原引版与第34辑前发表线索](aspect_reference_paducheva_original_edition_probe_20261030.md)：莫大目录已核文章及起页；当前两PDF链接404、旧链接502，浏览器导航前未启动。原刊/1996指定页未读，新增正文0，不补推出版年或跨版一致。

- [叙事引言与首章实读](aspect_reference_paducheva_narrative1_20261030.md)：新增26正文，作者/叙述者/人物视角与第二人称语义条件分开；当前224正文/4版本/2边界共230图。综述005/方法002/理论003包仍198页时点，不自动改已有标签。

- [三组语境记录草案](aspect_reference_selected_discourse_contexts_20261101.md)：对话/戏剧/景物叙述的作者、角色、指称与未决观察视角分开；3见证及精确窗口回放、旧3图重看，无新唯一页或体义金标。

- [224已读学术页检索目录](aspect_reference_theory_page_index_20261101.md)：4文件独立包，作者/版次/页码与未校净搜索层分开；1996过滤不取2010，locate不认证原印逐字，包不含PDF/图。

- [当前理论离线研究包](aspect_reference_current_theory_portable_20261101.md)：40/93单元准备与当前署名、独立请求引用校验可项目外运行；Python审计钩子禁原项目与网络测试通过。含研究SQLite及隔离归档，非学生发布，零生成。

- [来源忠实性12题配对材料](aspect_reference_fidelity_pilot_materials_20261101.md)：用户已选研究目标，24拟输入与48空评阅槽齐备，实际回答/生成/外部授权0；待提供方/模型/次数授权后才能运行，不把材料当实验结果。

- [忠实性配对材料002](aspect_reference_fidelity_pilot_materials_20261101_002.md)：生成前明确两臂同一预冻参考池，一般知识无引文不直接判错；24拟输入不变、响应0。[评阅手册](aspect_reference_fidelity_review_handbook_20261101.md)及[剩余工期](aspect_reference_work_schedule_20261101.md)另列，24次新增调用待授权。


- **当前[忠实性真实执行及初读001](aspect_reference_fidelity_pilot_results_20261101_001.md)**：24次已消费、23成功、1失败、0重试；11完整配对，50引句定位及75复合单元助手初读。原子主张与完整语义支持尚未完成，零独立专家；此前材料中的“0授权/0回答”是冻结时点。更新[工期002](aspect_reference_work_schedule_20261101_002.md)预计余下3—6个有效工时，条件满足争取11月1日晚至2日形成助手结果初稿。

- [真实回答离线评阅包002](aspect_reference_fidelity_review_package_20261101_002.md)：118文件、实际项目外运行及篡改拒绝通过；23响应、预冻来源、75复合单元初读、150空评分槽，非独立专家结果。001构建未通过不交付。

- [论文忠实性实验段落底稿001](aspect_reference_paper_fidelity_results_20261101_001.md)：真实执行与定性案例可供作者编辑，最终原子指标留空；两臂第02/12题请求相同，11配对中9组、内容9配对中8组有非空RAG上下文，不作有利删题或因果效果宣称。

- **最新[40有来源复合单元引文支持初读](aspect_reference_fidelity_citation_reading_20261101_001.md)**：8引句可覆盖、25需其他实际上下文、2冲突、3支持不足、2未定；非原子指标/专家。旧002包不含本增补；余下原子复核与定稿预计2—4有效工时，条件满足争取11月2日前后。

- [两处错误的原子切分试读](aspect_reference_fidelity_priority_atoms_20261101_001.md)：2/75父单元切为6判断并保留1条错误推理关系，完整重建原文和继承条件；非全量原子指标、零专家，不据定向子集算忠实率。

- [评价方法与来源范围补充](aspect_reference_rag_evaluation_methods_20261101.md)：3原始方法论文选读8页，与俄语理论224页分列；56条上下文判断另分51同被引记录/2需其他来源/3错误条件。更新[结果稿003](aspect_reference_paper_fidelity_results_20261101_003.md)，不改预设标签、不称ALCE/RAGAs实测，零新增生成/专家。

- [词表与整节预算候选比较](aspect_reference_retrieval_candidate_budget_20261101.md)：12题局部目标7→9，但旧24内容题含候选大预算20→18/19，有退步故均不默认；001/002缺陷保留，003/004隔离/篡改/重放通过，零新增模型调用。

- [空词面补查005及新增误触发](aspect_reference_empty_term_fallback_20261101.md)：旧50题四配置各新增1内容目标且原非空记录不变；新16词面压力中正例0→3/8，但干扰空返回8→3/8，故仍不默认。52文件研究ZIP项目外只读重放12结果通过，零新生成。

- **最新[中性独立评阅包002](aspect_reference_neutral_review_20261101_002.md)**：74文件、166拟判断、332空判断槽及46可评分回答槽，不含本轮助手评分；项目外验证/11格式检查通过，真实专家0。更新[论文004](aspect_reference_paper_fidelity_results_20261101_004.md)和[安排004](aspect_reference_work_schedule_20261101_004.md)：本轮资料已交付，真实评阅另预留3—7日加反馈整理半天至一天，未落实开始日。

- **[真实试验50处引文页级回查001](aspect_reference_pilot_quote_pages_20261101_001.md)**：41归档连续字串、1署名纠偏、8元数据；同助手核看25页原图及1放大图，35文件离线阅读附件可查。来源连续不表示语义充分，原评分与专家0保持。

- **[全部93可用单元页转录来源重放](aspect_reference_all_source_page_replay_20261101.md)**：343709当前字符均有来源或编辑记录；343428原位置保留、281派生，116编辑操作。7隔离拒绝，字符数不当错误数，程序来源核验不当语义认证。

- **[当前理论＋页级引文离线包002](aspect_reference_current_quote_portable_20261102_002.md)**：27文件，项目外Python隔离启动与禁原项目/网络下93单元、50引用完整重放；119包内只读SQLite连接。默认40、显式93、隔离7，未认证语义。按[11月2日安排005](aspect_reference_work_schedule_20261102_006.md)估后续，真实评阅仍待人员。

- **[中性评阅003新增推理关系](aspect_reference_neutral_inference_review_20261102_003.md)**：79文件，原332判断/46回答空槽不变，另16拟关系×两位＝32空关系槽，无助手评分，不作为新增样本；12格式项及项目外检查通过，专家0。[隔离例与1980原文有限公开补证](aspect_reference_unresolved_public_probe_20261102.md)未取得指定正文，不改状态。

- **[原子判断与语境方法补充](aspect_reference_atomic_context_methods_20261102.md)**：FActScore及Decontextualization官方原论文5页实际选读；英文方法选读共13页，与俄语理论224正文分开。只作生成后方法讨论，未运行自动评估或去语境化模型，不改原评分或专家0。

- **[真人评阅副本对照准备](aspect_reference_review_comparison_20261102.md)**：原三类空表均双人完整0，比例与κ为空；13组检查和项目外三类命令通过，6文件附件不自动裁决或认证身份。按[最新交付总览](aspect_reference_delivery_20261102.md)选择当前研究、页图、助手或中性材料。

- **[材料与方法当前稿003](aspect_reference_paper_materials_methods_20261102_003.md)**汇入版本、真实24次执行及格式修订、9内容配对/2压力配对、166拟判断/16关系、93单元与50引文来源追踪、13方法选读页和零真人评阅；实际数量及引用检查通过。旧002保留时点，不作为当前零生成状态。

- **[当前结果稿005](aspect_reference_paper_fidelity_results_20261102_005.md)**配[方法003](aspect_reference_paper_materials_methods_20261102_003.md)：9内容配对事后拆为6目标入上下文、2非空但缺目标、1相同空输入，原评分不变，不能作因果改善或相加样本；引文/关系/响应分母分别报告。原版新检索仍未获正文，隔离不升。

- **[当前主参考文献＋实读范围](aspect_reference_paper_reference_catalog_20261102.md)**：9条书目／5文件附件，俄语理论224与英文方法13页分开；3指定未读原版另列。9个PDF逐一对旧源记录，2010扉页/版权页重看，未新增正文阅读或软件复现。

- **[当前综述006](aspect_reference_paper_literature_review_20261102_006.md)**与[方法003](aspect_reference_paper_materials_methods_20261102_003.md)、[结果005](aspect_reference_paper_fidelity_results_20261102_005.md)及[9条主书目](aspect_reference_paper_reference_catalog_20261102.md)配套：224俄语正文、13英文方法选读的既有材料整合，新增正文阅读0。角色、语境、来源、引用与关系分开，独立专家0。

- **用户11月2日确认独立评阅未安排**；[当前安排006](aspect_reference_work_schedule_20261102_006.md)取消固定日历窗口，保留实际启动后3—7日＋半天至一天整理的条件预算。技术材料11月2日已交付，等待人员时间另计，专家0。

- **[11月3日人工审核清单](aspect_reference_manual_review_checklist_20261103.md)**：85文件交接包，212行分派索引＝7教材缺件＋166拟判断＋23回答＋16关系；两位实验评阅共410空槽，另100单元范围索引不相加。原空表/来源逐字保持，项目外验证通过，专家0、无放行。

- **11月5日用户决定7项教材疑点暂缓**，隔离保留；当前仅推进[205项实验人工评阅](aspect_reference_experiment_review_205_20261105.md)，含逐项全文、分派CSV及A/B原空表和资料，历史212项包不覆盖。

- **11月7日[两路API本机配置](aspect_reference_two_api_setup_20261107.md)**：用户授权20项×两家、最多40次及合计20元、无重试，随后要求先建模板。`.env.review`已忽略且待用户填两处密钥；离线检查通过，真实新调用0。私密文件不纳入封存或交接包，7项暂缓保持。

- **[11月7日两模型首轮独立评阅](aspect_reference_dual_model_pilot_20261109.md)**：实际40次、保守费用上界9.279184元；20样本、分歧与字串核查队列已保存。统一口径及来源字段有裁剪，需研究者校准，未写人工表或解除7项隔离。

- [11月9日15项校准任务](aspect_reference_calibration_tasks_20261109.md)：逐项原候选、父语境、双方意见、18条证据待核线索及可填写CSV。7判断/4回答/4关系，结论空白，无新调用或自动裁决。

- [15项助手裁定建议](aspect_reference_calibration_advice_20261109.md)：回读冻结教材，区分片段/回答、无引用/内容、参考不足/冲突、结论/推论；15条含定位锚点及待用户确认CSV。同一助手建议，未回填人工分或旧标签，无新调用。

- **[用户已接受15项校准裁定](aspect_reference_calibration_accepted_20261109.md)**：独立确认层及口径v2已保存；205项覆盖为15已确认校准、5一致待抽查、185未试跑。属于用户确认的助手辅助裁定，不充双人独立专家；原标签/空表保留，无新调用，7项暂缓。

- **[5项模型一致任务抽查](aspect_reference_consensus_spotcheck_20261109.md)**：全部5项回读教材研究层，1项保留核心判断、4项建议调整引用或论证；属于助手建议，用户确认仍15项，另5项待确认、185项未试跑。原材料保留，新调用0，7项暂缓。

- **[累计20项辅助裁定已获用户确认](aspect_reference_review_accepted20_20261109.md)**：用户“接受意见”接受5项抽查，加前15项首轮20项全部有确认；剩余185项未试跑。新汇总层与口径补充已存，原建议/意见/空表不改，无新调用，7项暂缓。

- **[剩余185项互审材料备齐](aspect_reference_remaining185_review_plan_20261109.md)**：154拟判断/19回答/12推理，完整来源元数据、分类型评分、370份待执行请求与本地引句定位核对；尚未新生成或语义裁定。拟370次/150元需新明确授权，当前确认20项，无新调用，7项暂缓。

- **[185项互审已授权并冻结输入](aspect_reference_remaining185_authorized_20261109.md)**：用户新授权370次/150元/无重试，002输入无损去重、元数据引文修正、5组离线保护通过；116正文/27元数据位置，不等于语义正确。冻结时尚未外调，确认仍20项，7项暂缓。

- **[剩余185项双模型互审结果](aspect_reference_remaining185_results_20261109.md)**：370次调用、182有效配对，费用保守上界80.028161元；优先162项、一致抽查23项，23项另有助手据源建议。用户确认仍20项，7项教材疑点暂缓；机器互审不充人工或准确率。

- **[剩余162项裁定建议完成](aspect_reference_remaining162_adjudication_20261109.md)**：139拟判断/12回答/11推理全部有据源建议，加前23项累计185项待用户接受；原20项确认不变。保留原模型与旧表，新调用0，7项暂缓。
