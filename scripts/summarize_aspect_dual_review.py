"""Summarize saved model opinions and literal evidence; no expert adjudication."""
import collections,csv,hashlib,json
from decimal import Decimal
from pathlib import Path
from run_aspect_dual_review_pilot_v2 import OUT
def read(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    protocol=read(OUT/'protocol.json');tasks={t['task_id']:t for t in read(OUT/'tasks.json')};opinions=[]
    for item in protocol['order']:
        path=OUT/'responses'/(item['id']+'.json')
        if not path.exists():continue
        r=read(path);t=tasks[item['task_id']];parsed=r.get('parsed',{});parsed=parsed if isinstance(parsed,dict)else{};checks=[]
        for evidence in parsed.get('evidence',[])if isinstance(parsed.get('evidence'),list)else[]:
            if not isinstance(evidence,dict):checks.append(dict(malformed_entry=True,literal_in_provided_body=False));continue
            code=evidence.get('code');quote=evidence.get('quote');pool=[s for s in t['reference_pool']+t['actual_sources']if s['code']==code];checks.append(dict(code=code,quote=quote,literal_in_provided_body=bool(isinstance(quote,str)and quote and any(quote in s['body']for s in pool))))
        enums={'boundary':{'接受','需修订','不能判断'},'content':{'一致','部分支持','冲突','参考不足','不适用'},'citation':{'引句充分','需其他上下文','与来源冲突','未支持','不能判断','不适用'}}
        valid=not r.get('error')and r.get('finish_reason')=='stop'and all(parsed.get(k)in values for k,values in enums.items())and isinstance(parsed.get('reason_zh'),str)and bool(parsed['reason_zh'].strip())and isinstance(parsed.get('evidence'),list)
        opinions.append(dict(id=item['id'],task_id=item['task_id'],kind=t['kind'],question_id=t['question_id'],provider=item['provider'],requested_model=read(OUT/'requests'/(item['id']+'.json'))['model'],returned_model=r.get('raw_response',{}).get('model'),parsed=parsed,format_valid=bool(valid),error=r.get('error'),literal_evidence_checks=checks,usage=r.get('raw_response',{}).get('usage'),charged_upper_bound_cny=r.get('charged_upper_bound_cny',item['reserve_cny']),response_sha256=sha(path)))
    grouped=collections.defaultdict(dict)
    for r in opinions:grouped[r['task_id']][r['provider']]=r
    comparisons=[]
    for tid,t in tasks.items():
        pair=grouped[tid];complete=all(p in pair and pair[p]['format_valid']for p in ['QWEN','KIMI']);diff=[]
        if complete:diff=[k for k in ['boundary','content','citation']if pair['QWEN']['parsed'][k]!=pair['KIMI']['parsed'][k]]
        invalid_quotes=[dict(provider=p,**e)for p,r in pair.items()for e in r['literal_evidence_checks']if not e['literal_in_provided_body']]
        comparisons.append(dict(task_id=tid,kind=t['kind'],question_id=t['question_id'],two_valid_opinions=complete,different_fields=diff,literal_evidence_flags=invalid_quotes,needs_human_priority=not complete or bool(diff or invalid_quotes),human_adjudication=None))
    cost=sum((Decimal(r['charged_upper_bound_cny'])for r in opinions),Decimal(0));summary=dict(attempts=len(list((OUT/'attempts').glob('*.json'))),responses=len(opinions),received_provider_responses=sum('raw_response'in read(OUT/'responses'/(r['id']+'.json'))for r in opinions),interrupted_unknown_outcomes=sum(r.get('error',{}).get('type')=='InterruptedOutcomeUnknown'for r in opinions if r.get('error')),successful_json_responses=sum(not r['error']for r in opinions),format_valid_responses=sum(r['format_valid']for r in opinions),complete_valid_pairs=sum(c['two_valid_opinions']for c in comparisons),pairs_with_different_labels=sum(bool(c['different_fields'])for c in comparisons),human_priority_tasks=sum(c['needs_human_priority']for c in comparisons),literal_evidence_flags=sum(len(c['literal_evidence_flags'])for c in comparisons),conservative_cost_upper_bound_cny=str(cost),cost_is_not_provider_invoice=True,maximum_calls=40,maximum_cost_cny=20,automatic_retries=0,independent_human_expert_results=0,model_consensus_is_not_correctness=True,unified_pilot_rubric_not_full_human_form=True)
    assert summary['attempts']<=40 and cost<=20
    result=OUT/'model_review_summary.json';assert not result.exists();result.write_text(json.dumps(dict(summary=summary,opinions=opinions,comparisons=comparisons),ensure_ascii=False,indent=2)+'\n','utf8')
    with(OUT/'comparison.csv').open('w',encoding='utf-8-sig',newline='')as f:
        names=['task_id','kind','question_id','QWEN_content','KIMI_content','different_fields','literal_evidence_flags','human_priority','human_decision'];writer=csv.DictWriter(f,fieldnames=names);writer.writeheader()
        for c in comparisons:
            pair=grouped[c['task_id']];writer.writerow(dict(task_id=c['task_id'],kind=c['kind'],question_id=c['question_id'],QWEN_content=pair.get('QWEN',{}).get('parsed',{}).get('content',''),KIMI_content=pair.get('KIMI',{}).get('parsed',{}).get('content',''),different_fields=';'.join(c['different_fields']),literal_evidence_flags=len(c['literal_evidence_flags']),human_priority='是'if c['needs_human_priority']else'抽查',human_decision=''))
    md=['# 两模型独立评阅首轮结果','','20个已冻结开发材料任务，12拟判断／4回答／4关系。两模型意见均为机器评阅，不填入人工A/B表，不认证专家正确率。','','本轮统一口径覆盖边界、内容、引用及自由说明，不等于原人工表全部字段；范围泛化、来源层、回答响应／拒答等仍需进一步细化及校准。字串检查只查提供文本中是否存在，不认证其足以支持结论。','','评阅包仅提供来源code/title/body/body_layer字段及A/R对应标识，未提供原来源的全部纠偏元数据与限制字段；版本／署名类判断需结合完整原记录人工核对，不能将本次机器意见当作已对完整来源记录评阅。没有修改原生成请求或共同参考池归档。','','预算采用逐请求预留和保守单价核算，下面不是服务商实际账单。','','```json',json.dumps(summary,ensure_ascii=False,indent=2),'```','']
    for c in comparisons:
        md.extend(['## '+c['task_id'],'',f"类型：{c['kind']}；题号：{c['question_id']}；优先人工核对：{'是'if c['needs_human_priority']else'一致项仍需抽查'}",''])
        for provider,r in grouped[c['task_id']].items():md.extend(['### '+provider,'','```json',json.dumps(r['parsed'],ensure_ascii=False,indent=2),'```',''])
        md.extend(['模型分歧字段：'+','.join(c['different_fields']),'','引文字串标记：'+json.dumps(c['literal_evidence_flags'],ensure_ascii=False),'','人工结论：待填写。',''])
    (OUT/'REVIEW_RESULTS.md').write_text('\n'.join(md),'utf8');print(json.dumps(summary,ensure_ascii=False))
if __name__=='__main__':main()
