# 当前版体学研究查询

新增[当前研究查询脚本](../scripts/aspect_research_lookup.py)，默认在冻结旧候选002上追加两处已经原作核实的普拉东诺夫署名修正，同时保留原转录与旧候选。旧档案和旧ZIP不覆盖。Стрехнин两项仍处于正文版本待核阶段，不在当前查询层中自动改名或解除隔离。

在项目目录运行：

```powershell
python -B -X utf8 scripts/aspect_research_lookup.py stats
python -B -X utf8 scripts/aspect_research_lookup.py stats --include-candidates
python -B -X utf8 scripts/aspect_research_lookup.py search --term Платонов --term прочитывала --include-candidates
python -B -X utf8 scripts/aspect_research_lookup.py show --id aspect.ch02.s04.03.example.009.01 --include-candidates
```

默认511组，显式候选2061组，117组隔离继续排除；来源归档2178组不增加。上面的双词检索在当前层返回第二章1组，附署名纠偏及来源说明；第五章同句仍隔离。`show`并列显示三层文本、各自单元坐标与指纹、教材页证据。同行的其他例组只挂版本关联提示，不把两处署名错误传播给整节。

可选文本层：

| `--layer` | 使用范围 |
|---|---|
| `source_text` | 冻结的教材转录，包括原印署名及已有疑点 |
| `frozen_candidate_text` | 旧候选002，保留当时AS-TI-038的错误姓名建议 |
| `current_corrected_candidate_text` | 默认；在旧候选上叠加已确认两处署名修正，其他文字不变 |

例如给上面的双词检索增加`--layer source_text`会返回0组，因为可用第二章原转录署名是波列沃依，原本署普拉东诺夫的第五章仍隔离。这里的0不表示教材或俄语中没有该引句。检索范围为整教材例组，包括汉译、署名和比较材料；字面AND不做词形还原。`--match cyrillic_form`仅给单个俄文字形加字母边界，不折叠ё或重音。`--offset`及`--limit`用于分页，limit为1—100。

局部判断及重复材料作为提示挂接：

```powershell
python -B -X utf8 scripts/aspect_research_lookup.py show --id aspect.ch01.s02.02.unnumbered.002
python -B -X utf8 scripts/aspect_research_lookup.py show --id aspect.ch04.s01.unnumbered.001
```

第一条显示同段背景关联及原段，不继承整组正负判断；第二条显示举重句在另一组扩展成对话的字面重现。无局部说明不表示正例，重复字串不表示语义相同，也不能据此推算独立自然样本数。新入口未合并所有标记侧表；星号/前置问号、14个无星句段及350主张仍用[研究资料入口](aspect_reference_research_entry_20261027.md)列出的专用产物。

输入由[固定查询配置](../data/processed/aspect_reference/research_query_profile_20261028_001.json)绑定10个文件/清单，再重放父包来源、两处纠偏及8卡/59组引用关联。它是项目内工具，可从项目外工作目录用脚本绝对路径调用，仍依赖项目数据；不是独立离线ZIP。`--profile`可显式选择配置，输入必须留在配置根目录，哈希及来源约束继续执行。

[验收记录](../data/processed/aspect_reference/reviews/current_research_lookup_verification_20261028_001.json)覆盖14次CLI与7种错误配置/重签名内容拒绝，核对三层检索差异、署名改动带来的坐标变化、其他组未误标、同段背景判断不传播、隔离过滤及项目外工作目录。独立专家0、自然频率未测；查询通过不认证全部体学解释或论文结论。
