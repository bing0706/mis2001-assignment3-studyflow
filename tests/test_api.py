import tempfile
import unittest
from pathlib import Path
from backend.app import create_app


class APITest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.url = 'sqlite:///' + (Path(self.temp.name) / 'test.db').as_posix()
        self.app = create_app(self.url)
        self.client = self.app.test_client()

    def tearDown(self):
        self.app.extensions['db_engine'].dispose()
        self.temp.cleanup()

    def test_crud_and_persistence(self):
        self.assertEqual(self.client.get('/api/health').status_code, 200)
        result = self.client.post('/api/tasks', json={'title':'Review SQL','course':'MIS2001','due':'2026-12-08'})
        self.assertEqual(result.status_code, 201)
        task_id = result.json['id']
        reopened = create_app(self.url)
        self.assertEqual(reopened.test_client().get('/api/tasks').json[0]['title'], 'Review SQL')
        reopened.extensions['db_engine'].dispose()
        self.assertTrue(self.client.patch(f'/api/tasks/{task_id}', json={'done': True}).json['done'])
        self.assertEqual(self.client.delete(f'/api/tasks/{task_id}').status_code, 204)
        self.assertEqual(self.client.get('/api/tasks').json, [])

    def test_invalid_inputs(self):
        for payload in ({}, [], {'title':''}, {'title':'x'*121}, {'title':'x','due':'2026-02-30'}, {'title':'x','done':'yes'}, {'title':'x','id':1}):
            with self.subTest(payload=payload):
                self.assertEqual(self.client.post('/api/tasks', json=payload).status_code, 400)
        self.assertEqual(self.client.patch('/api/tasks/999', json={'done':True}).status_code, 404)
        self.assertEqual(self.client.delete('/api/tasks/999').status_code, 404)
        self.assertEqual(self.client.post('/api/tasks', data='{', content_type='application/json').status_code, 400)


if __name__ == '__main__':
    unittest.main()
