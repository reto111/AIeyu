# 四种检索范围的独立目录复现

这里的“独立目录”指运行时脱离项目历史目录，不是独立问题或独立专家评测。当前175/224/253/302四范围，采用原封存150旧题、82同助手开发题、16负例及127目录问题，算法与问题未改。

已在项目外临时目录、Python隔离模式实测1500次词面搜索：928个旧题/开发题命中表、64个负例命中表、508个目录查询。与既有冻结结果的代码、八位分数、名次及目录纳入/命中标志一致。原运行复验992命中表之外的508目录项先前仅检查成员，本补充实际逐一搜索；两份报告按各自范围保留，不回写旧实验。

审计钩子记录网络、数据库及子进程尝试均0；这不是操作系统安全沙箱或全面文件访问禁止证明。运行前后13个输入文件字节保持；ZIP单根14文件，SHA/CRC及逐文件内容核验通过，无PDF、页图、音频或数据库。

[下载本地复现ZIP](../data/processed/tonglun_reference/research_exports/portable_study302_archive_20261101_001/tonglun_reproducible302_study.zip)，[目录说明](../data/processed/tonglun_reference/research_exports/reproducible302_study_20261101_002/README.md)，[完整实际结果](../data/processed/tonglun_reference/reviews/reproducible302_study_replay_20261101_001.json)，[验收](../data/processed/tonglun_reference/reviews/reproducible302_study_verification_20261101_001.json)。

解压并进入目录后运行（本次实测Python 3.14.5）：

```powershell
python -I run_study.py --output ../tonglun-study-result.json
```

输出须使用新文件名；加 --arm combined302 可只重跑375次。此包只复现当前四范围，不含全部历史140组迭代。001首个目录的生成脚本语法预检失败，未运行；修正002通过完整实测，旧失败标记保留，不计作额外实验。

研究正文仍是175原ready＋127未批准研究层，原139问题和语义引用缺口保持。独立专家、独立验收题及新增外部生成均0。论文初稿、书目执笔范围和剩余2–4小时作者核对计划见[当前研究入口](tonglun_reference_research_entry_20261101.md)、[书目](tonglun_reference_bibliography_20261101.md)与[排期](tonglun_reference_completion_plan_20261101.md)。
