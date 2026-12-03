"""Optional development scope filter; no retrieval/prompt/provider integration."""
from __future__ import annotations
import re

VERSION='tonglun.negative_measurement_request.20261101.001'
CLAUSES=re.compile(r'[^，,。！？；;]+')
NEGATIVE=re.compile(r'^(?:请)?(?:不要|勿|不必|无须|无需|不需要|不用|不要求)(?:提供|报告|给出|计算|统计|展示|回答)')
DOMAIN=re.compile(r'语料库|网络|微博|新闻|真实对话|现代口语|百万|近十年|过去十年')
MEASURE=re.compile(r'频次|频率|词频|出现次数|次数|比例|占比|多少')
CONTRAST=re.compile(r'但|不过|然而|而要|同时|却|仍(?:然)?(?:要|需)|务必|必须')
ADDITIONAL_REQUEST=re.compile(r'(?:报告|提供|统计|计算|给出|指出|告诉|求|需要).*(?:真实|实际|频率|频次|次数|比例|占比)')


def assess(runtime,question,sources):
    if not isinstance(question,str)or not 1<=len(question.strip())<=2000:
        raise ValueError('Question must contain1–2000 characters')
    q=question.strip()
    original=runtime.assess(q,sources)
    clauses=[dict(text=m.group().strip(),start=m.start(),end=m.end())for m in CLAUSES.finditer(q)if m.group().strip()]
    clear=[c for c in clauses if NEGATIVE.search(c['text'])and DOMAIN.search(c['text'])and MEASURE.search(c['text'])]
    remaining=[c for c in clauses if c not in clear]
    ambiguous=bool(CONTRAST.search(q)or any(ADDITIONAL_REQUEST.search(c['text'])for c in remaining))
    excluded=[]if ambiguous else clear
    effective='；'.join(c['text']for c in clauses if c not in excluded)if excluded else q
    decision=runtime.assess(effective or '仅作书内解释',sources)
    effective_hash=decision['question_sha256']
    decision.update(question_sha256=runtime.sha(q),candidate_version=VERSION,
        original_requirement_blocked=original['requirement_blocked'],
        effective_scope_text=effective,effective_scope_question_sha256=effective_hash,
        excluded_negative_clauses=excluded,mixed_or_ambiguous_request_kept=ambiguous,
        default_integrated=False,semantic_sufficiency_verified=False)
    return decision
