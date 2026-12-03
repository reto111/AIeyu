"""Explicitly authorized, bounded Tonglun generation pilot. No implicit approval."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STUDY = ROOT / 'data/processed/tonglun_reference/rag/fidelity_pilot10_20261101_001'
PROVIDER = 'https://api.deepseek.com'
CAP = 20


def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def write_new(path, data):
    with Path(path).open('x', encoding='utf8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())


def verify_inputs(study):
    study = Path(study).resolve()
    manifest = read(study / 'freeze_manifest.json')
    for rel, sha in manifest['files'].items():
        path = (study / rel).resolve()
        if not path.is_relative_to(study) or digest(path) != sha:
            raise ValueError('Frozen input changed: ' + rel)
    protocol = read(study / 'protocol.json')
    if protocol['provider_base_url'] != PROVIDER or protocol['planned_maximum_attempts'] != CAP:
        raise ValueError('Provider or maximum differs')
    order = protocol['request_order']
    if len(order) != CAP or len({x['request_id'] for x in order}) != CAP:
        raise ValueError('Expected twenty distinct frozen requests')
    for item in order:
        path = study / item['request_file']
        if digest(path) != item['request_sha256']:
            raise ValueError('Request digest differs')
        body = read(path)
        if body['messages'][0]['content'] != protocol['system_prompt']:
            raise ValueError('Common system prompt differs')
        if not any('json' in str(x['content']).casefold() for x in body['messages']):
            raise ValueError('Missing explicit JSON instruction')
        if {k: body[k] for k in protocol['config']} != protocol['config']:
            raise ValueError('Generation parameters differ')
    return protocol


def verify_authorization(study, protocol, approval):
    if not isinstance(approval, dict) or approval.get('confirmed_by_user') is not True:
        raise PermissionError('New explicit user authorization has not been recorded')
    if (approval.get('maximum_attempts') != CAP or
            approval.get('provider_base_url') != PROVIDER or
            approval.get('allow_textbook_excerpt_transmission') is not True or
            approval.get('freeze_manifest_sha256') != digest(Path(study) / 'freeze_manifest.json') or
            approval.get('model') != protocol['config']['model'] or
            not isinstance(approval.get('user_authorization_text'), str) or
            not approval['user_authorization_text'].strip()):
        raise PermissionError('Authorization does not cover these exact frozen inputs')


def execute(study, approval, send, *, max_new=CAP, acknowledge_failures=()):
    """send receives frozen bytes. Tests inject a transport without accessing a provider."""
    if type(max_new) is not int or not 1 <= max_new <= CAP:
        raise ValueError('max_new must be 1–20')
    study = Path(study).resolve()
    protocol = verify_inputs(study)
    verify_authorization(study, protocol, approval)
    attempts = study / 'attempts'
    responses = study / 'responses'
    attempts.mkdir(exist_ok=True)
    responses.mkdir(exist_ok=True)
    order = protocol['request_order']
    allowed = {x['request_id']: x for x in order}
    for path in attempts.iterdir():
        row = read(path)
        rid = path.stem
        if (rid not in allowed or row.get('request_id') != rid or
                row.get('request_sha256') != allowed[rid]['request_sha256'] or
                row.get('counts_toward_authorized_cap') is not True):
            raise ValueError('Invalid consumption marker')
    if len(list(attempts.iterdir())) > CAP:
        raise ValueError('Consumption exceeds cap')
    failures = set()
    for path in responses.iterdir():
        if not (attempts / path.name).exists():
            raise ValueError('Response without consumed attempt')
        result = read(path)
        if result.get('error') or result.get('parse_error') or result.get('finish_reason') != 'stop':
            failures.add(path.stem)
    if failures - set(acknowledge_failures):
        raise ValueError('Inspect and acknowledge prior failed attempts before continuing')
    lock = study / 'execution.lock'
    with lock.open('x', encoding='utf8') as f:
        f.write(str(os.getpid()))
        f.flush()
    completed = []
    try:
        for item in order:
            marker = attempts / (item['request_id'] + '.json')
            if marker.exists():
                continue
            if len(list(attempts.iterdir())) >= CAP or len(completed) >= max_new:
                break
            path = study / item['request_file']
            if digest(path) != item['request_sha256']:
                raise ValueError('Frozen request changed before sending')
            write_new(marker, dict(started_at=now(), request_id=item['request_id'],
                                   request_sha256=item['request_sha256'],
                                   question_id=item['question_id'], arm=item['arm'],
                                   counts_toward_authorized_cap=True))
            started = time.monotonic()
            result = dict(request_id=item['request_id'], question_id=item['question_id'],
                          arm=item['arm'], request_sha256=item['request_sha256'])
            try:
                raw = send(path.read_bytes())
                result['raw_response'] = raw
                choice = raw['choices'][0]
                result['finish_reason'] = choice.get('finish_reason')
                content = choice['message']['content']
                try:
                    if not isinstance(content, str) or not content.strip():
                        raise ValueError('Blank JSON content')
                    result['parsed'] = json.loads(content)
                except (ValueError, TypeError) as exc:
                    result['parse_error'] = str(exc)
            except Exception as exc:
                result['error'] = dict(type=type(exc).__name__, message=str(exc))
            result.update(elapsed_seconds=round(time.monotonic() - started, 3), finished_at=now())
            write_new(responses / (item['request_id'] + '.json'), result)
            completed.append(item['request_id'])
            print(json.dumps(dict(request_id=item['request_id'],
                                  seconds=result['elapsed_seconds'],
                                  finish_reason=result.get('finish_reason'),
                                  model=result.get('raw_response', {}).get('model'),
                                  usage=result.get('raw_response', {}).get('usage'),
                                  error=result.get('error'), parse_error=result.get('parse_error')),
                             ensure_ascii=False), flush=True)
            if result.get('error') or result.get('parse_error') or result.get('finish_reason') != 'stop':
                break
    finally:
        lock.unlink()
    consumed = len(list(attempts.iterdir()))
    return dict(new_attempts=len(completed), consumed_attempts=consumed,
                maximum_attempts=CAP, remaining_attempts=CAP - consumed, automatic_retries=0)


def _credential():
    key = os.getenv('DEEPSEEK_API_KEY')
    if not key:
        for line in (ROOT / '.env').read_text(encoding='utf8').splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                name, value = line.split('=', 1)
                if name.strip() == 'DEEPSEEK_API_KEY':
                    key = value.strip().strip('"').strip("'")
                    break
    if not key or key == 'your_deepseek_api_key_here':
        raise ValueError('Credential missing')
    return key


def _transport(key):
    def send(body):
        request = urllib.request.Request(PROVIDER + '/chat/completions', data=body,
                                         headers={'Authorization': 'Bearer ' + key,
                                                  'Content-Type': 'application/json'}, method='POST')
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return json.loads(response.read().decode('utf8'))
        except urllib.error.HTTPError as exc:
            safe = exc.read().decode('utf8', errors='replace')[:1500].replace(key, '[REDACTED]')
            raise RuntimeError(f'HTTP {exc.code}: {safe}') from None
        except Exception as exc:
            raise RuntimeError(str(exc).replace(key, '[REDACTED]')) from None
    return send


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action', choices=['status', 'run'])
    ap.add_argument('--study', type=Path, default=DEFAULT_STUDY)
    ap.add_argument('--authorization', type=Path)
    ap.add_argument('--max-new', type=int, default=CAP)
    ap.add_argument('--acknowledge-failure', action='append', default=[])
    args = ap.parse_args()
    protocol = verify_inputs(args.study)
    if args.action == 'status':
        consumed = len(list((args.study / 'attempts').glob('*.json')))
        print(json.dumps(dict(frozen_requests=len(protocol['request_order']),
                              consumed_attempts=consumed, maximum_attempts=CAP,
                              run_authorization_not_inferred=True, network_calls=0)))
        return
    approval = read(args.authorization) if args.authorization else None
    # Gate before reading credentials or constructing an HTTP transport.
    verify_authorization(args.study, protocol, approval)
    result = execute(args.study, approval, _transport(_credential()), max_new=args.max_new,
                     acknowledge_failures=args.acknowledge_failure)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
