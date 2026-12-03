"""Offline readiness check. Never logs credentials or performs API requests."""
import argparse,json
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

def check(path):
    config={}
    for line in Path(path).read_text('utf-8-sig').splitlines():
        line=line.strip()
        if not line or line.startswith('#'):continue
        if '='not in line:raise ValueError('配置行缺少等号')
        key,value=line.split('=',1);key=key.strip();value=value.strip()
        if key in config:raise ValueError('配置项重复：'+key)
        if len(value)>=2 and value[0]==value[-1]and value[0]in "\"'":value=value[1:-1]
        config[key]=value
    missing=[]
    for key in ['QWEN_API_KEY','KIMI_API_KEY','QWEN_MODEL','KIMI_MODEL']:
        if not config.get(key)or config[key].lower().startswith(('your_','replace_','填写')):missing.append(key)
    for name,host in [('QWEN','dashscope.aliyuncs.com'),('KIMI','api.moonshot.cn')]:
        url=urlsplit(config.get(name+'_BASE_URL',''))
        if url.scheme!='https'or url.hostname!=host or url.username or url.password:raise ValueError(name+'地址与当前预定官方端点不一致，请核对区域配置')
    if not(1<=int(config['REVIEW_SAMPLE_SIZE'])<=20 and 1<=int(config['REVIEW_MAX_CALLS'])<=40 and Decimal('0')<Decimal(config['REVIEW_MAX_COST_CNY'])<=Decimal('20')and int(config['REVIEW_AUTOMATIC_RETRIES'])==0):raise ValueError('调用范围超过当前授权或启用了重试')
    if config.get('REVIEW_EXECUTION_ENABLED')not in {'false','true'}:raise ValueError('执行开关须为true或false')
    return dict(configuration_fields_complete=not missing,missing_fields=missing,credentials_displayed=False,network_requests=0,paid_calls=0,sample_size=int(config['REVIEW_SAMPLE_SIZE']),maximum_calls=int(config['REVIEW_MAX_CALLS']),maximum_cost_cny=str(Decimal(config['REVIEW_MAX_COST_CNY'])),automatic_retries=0,execution_enabled=config['REVIEW_EXECUTION_ENABLED']=='true',account_access_or_model_availability_tested=False)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--file',type=Path,default=Path(__file__).resolve().parents[1]/'.env.review');a=p.parse_args()
    try:
        result=check(a.file);print(json.dumps(result,ensure_ascii=False,indent=2));raise SystemExit(0 if result['configuration_fields_complete']else 2)
    except(OSError,ValueError,KeyError,ArithmeticError):p.exit(2,'配置未通过检查；请核对文件格式、官方端点与调用上限。未输出任何密钥。\n')
