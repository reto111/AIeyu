# 当前理论准备包：署名纠偏与独立请求绑定

新增可选scripts/aspect_current_theory_rag.py，不替换旧aspect_candidate_rag.py或冻结候选002。旧入口仍按历史候选工作；新入口在只读重建候选来源后，按已核精确区间追加署名纠偏，检索也按当前层评分。默认40理论单元，显式候选93含默认，7隔离和书末非理论仍不可用。没有生成调用或新增外发预算。

旧引用校验的缺口已用本地合成响应复现：保持引句逐字存在时，改问题、系统提示词和用户载荷仍能通过。新验证必须另传调用方保管的expected_request，并从固定来源重新准备，逐字段比对完整请求、提示词、检索和来源；不把包内可改写的请求副本当独立信任来源。CLI的--request文件必须由调用方保管，不应与不可信包/响应一起改写；这不是加密签名或对整个工作区的安全隔离。

请求JSON示例：

```json
{"question":"教材如何说明这一重复性例句的来源？","evidence_goal":"book_reference","include_candidates":true,"code":"aspect.ch02.s04.03"}
```

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_current_theory_rag.py prepare --request tmp/request.json --output tmp/packet.json
.venv/Scripts/python.exe -B -X utf8 scripts/aspect_current_theory_rag.py validate --request tmp/request.json --packet tmp/packet.json --response tmp/response.json
```

evidence_goal必须明确选择book_reference、natural_corpus_statistics、independent_expert_result、original_fiction_verbatim。后三类本入口没有所需独立证据，直接不给生成提示包；不是靠教材内容补造结果。这个选择由调用方提供，程序没有识别自然语言意图；若把频率问题错标book_reference，仍可能得到主题相关教材。因此不宣称修复所有范围外问题或自动判断检索相关性。

当前署名纠偏只改已记录区间，不把其他Б. Полевой出现一律替换。来源同时保留冻结正文指纹、追加编辑、当前正文指纹和研究层说明；所在隔离单元不能因纠偏被取出。评分使用内存临时表，不写持久SQLite、原书或学生库。当前层可能与原印不同，模型必须明确称研究修正层，而不能冒称教材逐字原印。

响应仍只作结构与逐字引句核查，至少6个非空白字符、每主张有引文。实测一个无依据的合成断言配合法定逐字引句仍机械通过，结果明确semantic_correctness_assessed=false；这不是语义正确率、专家结果或引用充分性评分。

[配置](../data/processed/aspect_reference/current_theory_rag_profile_20261030_001.json)、[旧入口复现与当前边界](../data/processed/aspect_reference/reviews/current_theory_guard_baseline_20261030_001.json)、[验收](../data/processed/aspect_reference/reviews/current_theory_guard_verification_20261030_001.json)覆盖10种包篡改拒绝、旧错署名上下文拒绝、3种明确外部证据目标拒绝、全部7隔离及两类书末排除、当前姓名排序、项目外CLI及提示词改变拒绝；源文件指纹不变。正反响应全为本地合成测试，新增生成/专家/来源放行0，旧检索成绩仍仅属于其冻结版本。
