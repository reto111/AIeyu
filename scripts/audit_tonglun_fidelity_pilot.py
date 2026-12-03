"""Mechanical audit of actual pilot records; never infer semantic scores."""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

try:
    from . import run_tonglun_fidelity_pilot as runner
except ImportError:
    import run_tonglun_fidelity_pilot as runner


def inspect_answer(runtime, bundle, packet, parsed, *, arm):
    """Same schema rule for both arms; uncited general knowledge is allowed."""
    result = dict(schema_valid=False, response_status=None, claims=[], schema_errors=[],
                  semantic_accuracy=None, independent_review=False)
    if not isinstance(parsed, dict):
        result['schema_errors'].append('response_not_object')
        return result
    result['response_status'] = parsed.get('status')
    if parsed.get('status') == 'insufficient_evidence':
        result['schema_valid'] = (set(parsed) == {'status', 'message_zh'} and
                                   isinstance(parsed['message_zh'], str) and bool(parsed['message_zh'].strip()))
        if not result['schema_valid']: result['schema_errors'].append('invalid_insufficient_schema')
        return result
    if (set(parsed) != {'status', 'claims'} or parsed.get('status') != 'answered' or
            not isinstance(parsed.get('claims'), list) or not 1 <= len(parsed['claims']) <= 4):
        result['schema_errors'].append('invalid_answered_schema')
        return result
    available = {s['source_id']: s for s in packet['sources']} if arm == 'rag' else {}
    for index, claim in enumerate(parsed['claims'], 1):
        if (not isinstance(claim, dict) or set(claim) != {'text_zh', 'citations'} or
                not isinstance(claim.get('text_zh'), str) or not claim['text_zh'].strip() or
                not isinstance(claim.get('citations'), list) or len(claim['citations']) > 10):
            result['schema_errors'].append(f'invalid_claim_{index}')
            continue
        item = dict(claim_index=index, text_zh=claim['text_zh'], cited=bool(claim['citations']),
                    citations=[], semantic_support=None, atomic_claim_split_not_done=True)
        for citation in claim['citations']:
            checked = dict(input=citation, literal_quote_exists=False,
                           origin_accepted=False, locations=[], errors=[])
            if (not isinstance(citation, dict) or set(citation) not in
                    [{'source_id', 'quote'}, {'source_id', 'quote', 'claim_origin'}]):
                checked['errors'].append('invalid_citation_schema')
                result['schema_errors'].append(f'invalid_citation_schema_claim_{index}')
            elif not isinstance(citation['source_id'], str):
                checked['errors'].append('invalid_source_id_type')
                result['schema_errors'].append(f'invalid_source_id_type_claim_{index}')
            elif citation['source_id'] not in available:
                checked['errors'].append('source_not_in_this_arm_context')
            elif not isinstance(citation['quote'], str) or not 6 <= len(''.join(citation['quote'].split())) <= 1000:
                checked['errors'].append('quote_length_or_type_invalid')
            else:
                try:
                    loc = runtime.locate_quote(bundle, available[citation['source_id']]['code'],
                                               citation['quote'],
                                               claim_origin=citation.get('claim_origin', 'snapshot_text'))
                    checked['locations'] = loc
                    checked['literal_quote_exists'] = bool(loc)
                    checked['origin_accepted'] = bool(loc) and all(x['claim_accepted'] for x in loc)
                    if not loc: checked['errors'].append('quote_not_literal')
                    elif not checked['origin_accepted']: checked['errors'].append('origin_not_certified_for_all_locations')
                except (ValueError, TypeError, KeyError) as exc:
                    checked['errors'].append(type(exc).__name__ + ': ' + str(exc))
            item['citations'].append(checked)
        result['claims'].append(item)
    result['schema_valid'] = not result['schema_errors']
    return result


def audit(study, runtime, bundle, *, authorization=None):
    study = Path(study).resolve()
    protocol = runner.verify_inputs(study)
    attempts = sorted((study/'attempts').glob('*.json'))
    responses = sorted((study/'responses').glob('*.json'))
    if not attempts and not responses:
        return dict(status='not_executed', frozen_questions=10, frozen_requests=20,
                    actual_attempts=0, actual_responses=0, completed_pairs=0,
                    literal_citation_rate=None, semantic_accuracy=None,
                    independent_reviews=0, limits='Prepared inputs are not generated answers; 0/0 metrics remain undefined.')
    runner.verify_authorization(study, protocol, authorization)
    order = {x['request_id']: x for x in protocol['request_order']}
    started = {}
    for path in attempts:
        marker = runner.read(path); rid = path.stem
        if (rid not in order or marker['request_id'] != rid or
                marker['request_sha256'] != order[rid]['request_sha256'] or
                marker['counts_toward_authorized_cap'] is not True):
            raise ValueError('Invalid consumed attempt: ' + rid)
        started[rid] = marker
    if len(started) > 20: raise ValueError('More than twenty consumed attempts')
    records = []
    for path in responses:
        rid = path.stem
        if rid not in started: raise ValueError('Unconsumed response: ' + rid)
        item = order[rid]; raw = runner.read(path)
        if raw['request_id'] != rid or raw['request_sha256'] != item['request_sha256']:
            raise ValueError('Response request binding differs')
        record = dict(request_id=rid, question_id=item['question_id'], arm=item['arm'],
                       response_file=path.name, error=raw.get('error'), parse_error=raw.get('parse_error'),
                       finish_reason=raw.get('finish_reason'), returned_model=raw.get('raw_response',{}).get('model'),
                       usage=raw.get('raw_response',{}).get('usage'), mechanical=None)
        if 'parsed' in raw:
            packet=runner.read(study/'packets'/(item['question_id']+'.json'))
            record['mechanical']=inspect_answer(runtime,bundle,packet,raw['parsed'],arm=item['arm'])
        record['usable_response']=(not record['error'] and not record['parse_error'] and
                                   record['finish_reason']=='stop' and
                                   bool(record['mechanical'] and record['mechanical']['schema_valid']))
        records.append(record)
    bykey={(x['question_id'],x['arm']):x for x in records};pairs=[]
    for case in protocol['cases']:
        a=bykey.get((case['id'],'rag'));b=bykey.get((case['id'],'control'))
        pairs.append(dict(question_id=case['id'],question_kind=case['question_kind'],
                           both_responses_saved=bool(a and b),both_usable=bool(a and b and a['usable_response']and b['usable_response']),
                           identical_input_pair=case['rag_and_control_messages_identical'],
                           reference_scoring_not_done=True))
    citations=[cit for x in records if x['mechanical']for claim in x['mechanical']['claims']for cit in claim['citations']]
    return dict(status='execution_records_audited',actual_attempts=len(started),actual_responses=len(records),
                maximum_attempts=20,missing_response_ids=sorted(set(started)-{x['request_id']for x in records}),
                completed_pairs=sum(x['both_responses_saved']for x in pairs),
                usable_pairs=sum(x['both_usable']for x in pairs),pairs=pairs,records=records,
                citation_count=len(citations),literal_quote_matches=sum(x['literal_quote_exists']for x in citations),
                origin_accepted=sum(x['origin_accepted']for x in citations),
                literal_citation_rate=(sum(x['literal_quote_exists']for x in citations)/len(citations)if citations else None),
                semantic_accuracy=None,independent_reviews=0,
                limits='Same response schema for both arms; no-RAG uncited general knowledge not automatically wrong. Literal/source checks are not entailment, accuracy, independent judgment or atomic-semantic annotation.')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--study',type=Path,default=runner.DEFAULT_STUDY)
    ap.add_argument('--authorization',type=Path)
    ap.add_argument('--bundle',type=Path,default=runner.ROOT/'data/processed/tonglun_reference/research_exports/traceable302_local_20261101_001')
    ap.add_argument('--output',type=Path)
    args=ap.parse_args()
    spec=importlib.util.spec_from_file_location('fidelity_audit_runtime',args.bundle/'rag302.py')
    runtime=importlib.util.module_from_spec(spec);spec.loader.exec_module(runtime);bundle=runtime.load_bundle(args.bundle)
    result=audit(args.study,runtime,bundle,authorization=runner.read(args.authorization)if args.authorization else None)
    if args.output:runner.write_new(args.output,result)
    print(json.dumps({k:v for k,v in result.items()if k not in ['records','pairs']},ensure_ascii=False))


if __name__=='__main__':main()
