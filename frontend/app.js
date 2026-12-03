'use strict';
let tasks = [];
const byId = id => document.getElementById(id);
async function api(path, options = {}) {
  const response = await fetch('/api' + path, { ...options, headers: { 'Content-Type': 'application/json' } });
  if (response.status === 204) return null;
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Request failed.');
  return data;
}
function render() {
  byId('total').textContent = tasks.length;
  byId('completed').textContent = tasks.filter(t => t.done).length;
  byId('pending').textContent = tasks.filter(t => !t.done).length;
  const filter = byId('filter').value;
  const visible = tasks.filter(t => filter === 'all' || (filter === 'done' ? t.done : !t.done));
  byId('tasks').replaceChildren();
  if (!visible.length) {
    const empty = document.createElement('p'); empty.className = 'empty';
    empty.textContent = 'A clear list, a clear mind. Add your next task to begin.';
    byId('tasks').append(empty);
  }
  for (const task of visible) {
    const row = document.createElement('article'); row.className = 'task' + (task.done ? ' done' : '');
    const toggle = document.createElement('button'); toggle.className = 'toggle'; toggle.textContent = task.done ? '✓' : '';
    toggle.setAttribute('aria-label', (task.done ? 'Reopen ' : 'Complete ') + task.title);
    toggle.setAttribute('aria-pressed', String(task.done));
    const content = document.createElement('div'); content.className = 'task-content';
    const title = document.createElement('div'); title.className = 'task-title'; title.textContent = task.title;
    const meta = document.createElement('div'); meta.className = 'meta';
    const course = document.createElement('span'); course.className = 'course'; course.textContent = task.course;
    const due = document.createElement('span'); due.className = 'due'; due.textContent = task.due ? 'Due ' + task.due : 'No deadline';
    meta.append(course, due); content.append(title, meta);
    const remove = document.createElement('button'); remove.className = 'delete'; remove.textContent = '×'; remove.setAttribute('aria-label', 'Delete ' + task.title);
    toggle.onclick = () => mutate(toggle, () => api('/tasks/' + task.id, {method:'PATCH', body:JSON.stringify({done:!task.done})}));
    remove.onclick = () => { if (confirm('Delete this task?')) mutate(remove, () => api('/tasks/' + task.id, {method:'DELETE'})); };
    row.append(toggle, content, remove); byId('tasks').append(row);
  }
}
async function load() { tasks = await api('/tasks'); render(); }
async function mutate(button, action) {
  button.disabled = true; byId('message').textContent = '';
  try { await action(); await load(); } catch (error) { byId('message').textContent = error.message; }
  finally { button.disabled = false; }
}
byId('task-form').onsubmit = async event => {
  event.preventDefault();
  const form = event.target;
  await mutate(form.querySelector('button'), async () => {
    await api('/tasks', {method:'POST', body:JSON.stringify({title:byId('title').value, course:byId('course').value, due:byId('due').value})});
    byId('title').value = ''; byId('title').focus();
  });
};
byId('filter').onchange = render;
load().catch(error => { byId('message').textContent = 'Cannot connect to the API. ' + error.message; });
