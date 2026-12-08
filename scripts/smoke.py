"""Exercise the actual frontend -> API -> database path using only stdlib."""
import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen


def request(base, path, method='GET', data=None):
    body = json.dumps(data).encode() if data is not None else None
    req = Request(base + path, data=body, method=method, headers={'Content-Type':'application/json'})
    with urlopen(req, timeout=15) as response:
        raw = response.read()
        return json.loads(raw) if raw else None


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default='http://localhost:8080')
    parser.add_argument('--phase', choices=['crud','seed','verify'], default='crud')
    parser.add_argument('--state', default='smoke-state.json')
    args = parser.parse_args()
    with urlopen(args.base, timeout=15) as response:
        assert b'StudyFlow' in response.read(), 'Frontend not served'
    assert request(args.base, '/api/health')['database'] == 'connected'
    if args.phase == 'verify':
        task_id = json.loads(Path(args.state).read_text())['id']
        assert any(t['id'] == task_id and t['title'] == 'Persistence smoke check' for t in request(args.base, '/api/tasks'))
        request(args.base, f'/api/tasks/{task_id}', 'DELETE')
        Path(args.state).unlink()
        print('PASS: task persisted across container recreation; test task removed')
    else:
        task = request(args.base, '/api/tasks', 'POST', {'title':'Persistence smoke check','course':'MIS2001','due':'2026-12-08'})
        task_id = task['id']
        if args.phase == 'seed':
            Path(args.state).write_text(json.dumps({'id':task_id}))
            print('PASS: created persistence check task')
        else:
            try:
                assert request(args.base, f'/api/tasks/{task_id}', 'PATCH', {'done':True})['done']
                assert any(t['id'] == task_id for t in request(args.base, '/api/tasks'))
            finally:
                request(args.base, f'/api/tasks/{task_id}', 'DELETE')
            assert not any(t['id'] == task_id for t in request(args.base, '/api/tasks'))
            print('PASS: frontend, database health, create, update, list and delete')
