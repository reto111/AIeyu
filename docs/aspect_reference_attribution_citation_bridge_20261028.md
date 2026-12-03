# 署名修正后的旧主张与例组引用关联

[原作署名修正离线包](aspect_reference_attribution_support_20261028.md)只追加两处署名，不覆盖旧候选或350卡。为了引用新修正版本时保持坐标可核对，本关联表连接两节内的8条旧主张和59个现有例组。

| 检查对象 | 第二章§4.3 | 第五章§3.1 | 合计 |
|---|---:|---:|---:|
| 原有主张卡 | 4 | 4 | 8 |
| 直接引句改变 | 0 | 0 | 0 |
| 原有例组 | 40 | 19 | 59 |
| 例组正文署名改变 | 1 | 1 | 2 |
| 候选坐标改变 | 31 | 10 | 41 |

41组坐标变化包含2组署名变化，不能相加成43组；59组也不是59处署名错误。8条主张直接引句均不含目标信封地址引文，但其整节候选指纹改变，需要绑定新版本。旧主张文字、原文坐标、原始及旧候选指纹继续保留，新关联表另列修正候选坐标和指纹。不使用原卡的旧坐标直接切新文本。

从项目运行：

```powershell
python -B -X utf8 scripts/aspect_attribution_citation_bridge.py stats --include-candidates
python -B -X utf8 scripts/aspect_attribution_citation_bridge.py show --id aspect.ch02.s04.03:2 --include-candidates
python -B -X utf8 scripts/aspect_attribution_citation_bridge.py show --id aspect.ch02.s04.03.example.009.01 --include-candidates
```

此工具依赖项目中已封存的原卡、判断002和署名修正001，不是独立离线包。默认0主张/0组；显式候选4主张/40组；另4主张/19组原隔离不返回。输入路径可显式指定，每次重算后与保存的关联表逐字段比较。`show`只返回所选主张或例组，不把同节的署名纠偏传播到其他作者。

[JSON关联表](../data/processed/aspect_reference/reviews/attribution_citation_bridge_20261028_001.json)、[CSV坐标表](../data/processed/aspect_reference/reviews/attribution_citation_bridge_20261028_001.csv)、[构建核对](../data/processed/aspect_reference/reviews/attribution_citation_bridge_verification_20261028_001.json)、[验收记录](../data/processed/aspect_reference/reviews/attribution_citation_bridge_acceptance_20261028_001.json)可复查。验收含7次CLI（包括项目外工作目录默认路径）、201次三层文本切片、7种错误绑定拒绝。没有重新评价8条概括的语义支持关系，独立专家仍0，原7项隔离不解除，未增加来源组或自然语料频率。

论文使用时，可引用原教材观点并另附署名纠偏；不可把作家署名核实当成该理论主张获得独立验证。两处同一引句是教材重复引例，本次未据此增加独立自然观测数。
