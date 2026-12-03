// Tasks: a tiny project and task tracker. No dependencies.
// Start: node server.js  (PORT and DATA_DIR are optional)
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const DATA_DIR = process.env.DATA_DIR || path.join(__dirname, 'data');
const DATA_FILE = path.join(DATA_DIR, 'data.json');

function seed() {
  return {
    nextId: 6,
    projects: [
      { id: 1, name: 'Website' },
      { id: 2, name: 'Garden' },
    ],
    tasks: [
      { id: 3, project: 'Website', title: 'Write copy', hours: 3, due: '2026-12-15', done: false },
      { id: 4, project: 'Website', title: 'Pick fonts', hours: 1, due: '', done: true },
      { id: 5, project: 'Garden', title: 'Plant tomatoes', hours: 2, due: '2027-04-01', done: false },
    ],
  };
}

function load() {
  try {
    return JSON.parse(fs.readFileSync(DATA_FILE, 'utf8'));
  } catch {
    const db = seed();
    save(db);
    return db;
  }
}

function save(db) {
  fs.mkdirSync(DATA_DIR, { recursive: true });
  fs.writeFileSync(DATA_FILE, JSON.stringify(db, null, 2));
}

function esc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function normaliseDate(value) {
  if (!value) return '';
  const [y, m, d] = value.split('-').map(Number);
  if (!y || !m || !d) return null;
  return new Date(Date.UTC(y, m - 1, d)).toISOString().slice(0, 10);
}

function page(title, body) {
  return `<!doctype html><html><head><meta charset="utf-8"><title>${esc(title)} · Tasks</title></head>
<body><nav><a href="/projects">Projects</a> | <a href="/tasks">All tasks</a></nav>
<h1>${esc(title)}</h1>${body}</body></html>`;
}

function alert(url) {
  const error = url.searchParams.get('error');
  return error ? `<p role="alert">${esc(error)}</p>` : '';
}

function taskRow(t) {
  return `<li data-task="${t.id}">${t.done ? '✔ ' : ''}${t.title} — ${t.hours}h${t.due ? ` — due ${t.due}` : ''}
<form method="post" action="/tasks/${t.id}/toggle" style="display:inline"><button>${t.done ? 'Reopen' : 'Done'}</button></form></li>`;
}

function readBody(req) {
  return new Promise((resolve) => {
    let data = '';
    req.on('data', (c) => (data += c));
    req.on('end', () => resolve(Object.fromEntries(new URLSearchParams(data))));
  });
}

function send(res, status, html) {
  res.writeHead(status, { 'content-type': 'text/html; charset=utf-8' });
  res.end(html);
}

function redirect(res, to) {
  res.writeHead(303, { location: to });
  res.end();
}

function withError(to, message) {
  return to + '?error=' + encodeURIComponent(message);
}

function health(ctx) {
  ctx.res.writeHead(200, { 'content-type': 'application/json' });
  ctx.res.end(JSON.stringify({ ok: true, app: 'tasks', dataDir: DATA_DIR }));
}

function listProjects({ res, db, url }) {
  const items = db.projects
    .map((p) => {
      const count = db.tasks.filter((t) => t.project === p.name).length;
      return `<li><a href="/projects/${p.id}">${esc(p.name)}</a> (${count} tasks)</li>`;
    })
    .join('');
  send(res, 200, page('Projects', `${alert(url)}
<ul id="projects">${items || '<li>No projects yet</li>'}</ul>
<form method="post" action="/projects"><label>Name <input name="name" maxlength="40"></label><button>Create project</button></form>`));
}

async function createProject({ req, res, db }) {
  const { name = '' } = await readBody(req);
  if (!name.trim()) return redirect(res, withError('/projects', 'Name is required'));
  const p = { id: db.nextId++, name: name.trim().slice(0, 40) };
  db.projects.push(p);
  save(db);
  redirect(res, `/projects/${p.id}`);
}

function showProject({ res, db, url, project: p }) {
  const tasks = db.tasks.filter((t) => t.project === p.name);
  const total = tasks.reduce((sum, t) => sum + t.hours, 0);
  send(res, 200, page(p.name, `${alert(url)}
<p id="total">Total: ${total}h</p>
<ul id="tasks">${tasks.map(taskRow).join('') || '<li>No tasks yet</li>'}</ul>
<h2>Add task</h2>
<form method="post" action="/projects/${p.id}/tasks">
<label>Title <input name="title"></label> <label>Hours <input name="hours" type="number"></label>
<label>Due <input name="due" type="date"></label><button>Add task</button></form>
<h2>Rename</h2>
<form method="post" action="/projects/${p.id}/rename"><label>New name <input name="name" value="${esc(p.name)}"></label><button>Rename</button></form>
<form method="post" action="/projects/${p.id}/delete"><button>Delete project</button></form>`));
}

async function addTask({ req, res, db, project: p }) {
  const { title = '', hours = '0', due = '' } = await readBody(req);
  const back = `/projects/${p.id}`;
  if (!title.trim()) return redirect(res, withError(back, 'Title is required'));
  const h = Number(hours || 0);
  if (Number.isNaN(h)) return redirect(res, withError(back, 'Hours must be a number'));
  const d = normaliseDate(due);
  if (d === null) return redirect(res, withError(back, 'Due date is invalid'));
  db.tasks.push({ id: db.nextId++, project: p.name, title: title.trim(), hours: h, due: d, done: false });
  save(db);
  redirect(res, back);
}

async function renameProject({ req, res, db, project: p }) {
  const { name = '' } = await readBody(req);
  if (!name.trim()) return redirect(res, withError(`/projects/${p.id}`, 'Name is required'));
  const old = p.name;
  p.name = name.trim().slice(0, 40);
  for (const t of db.tasks) if (t.project === old) t.project = name.trim();
  save(db);
  redirect(res, `/projects/${p.id}`);
}

function deleteProject({ res, db, project: p }) {
  db.projects = db.projects.filter((x) => x.id !== p.id);
  save(db);
  redirect(res, '/projects');
}

function allTasks({ res, db, url }) {
  const q = url.searchParams.get('q') || '';
  const re = new RegExp(q, 'i');
  const rows = db.tasks
    .filter((t) => re.test(t.title))
    .map((t) => {
      const project = db.projects.find((p) => p.name === t.project);
      return `<tr><td>${t.title}</td><td><a href="/projects/${project.id}">${esc(project.name)}</a></td><td>${t.hours}h</td></tr>`;
    })
    .join('');
  send(res, 200, page('All tasks', `<form method="get" action="/tasks" role="search"><label>Search <input name="q" value="${esc(q)}"></label><button>Search</button></form>
<table id="all-tasks"><tr><th>Task</th><th>Project</th><th>Hours</th></tr>${rows}</table>
${rows ? '' : '<p>No matching tasks</p>'}`));
}

function toggleTask({ res, db, id }) {
  const t = db.tasks.find((x) => x.id === id);
  if (!t) return send(res, 404, page('Not found', '<p>No such task.</p>'));
  t.done = !t.done;
  save(db);
  const project = db.projects.find((p) => p.name === t.project);
  redirect(res, project ? `/projects/${project.id}` : '/tasks');
}

const projectRoutes = {
  'GET ': showProject,
  'POST tasks': addTask,
  'POST rename': renameProject,
  'POST delete': deleteProject,
};

function route(ctx) {
  const { req, url, db } = ctx;
  const parts = url.pathname.split('/').filter(Boolean);
  const key = `${req.method} ${url.pathname}`;
  if (key === 'GET /health') return health;
  if (key === 'GET /' || key === 'GET /projects') return listProjects;
  if (key === 'POST /projects') return createProject;
  if (key === 'GET /tasks') return allTasks;
  if (req.method === 'POST' && parts[0] === 'tasks' && parts[2] === 'toggle') {
    ctx.id = Number(parts[1]);
    return toggleTask;
  }
  if (parts[0] !== 'projects' || !parts[1]) return null;
  ctx.project = db.projects.find((x) => x.id === Number(parts[1]));
  if (!ctx.project) return () => send(ctx.res, 404, page('Not found', '<p>No such project.</p>'));
  return projectRoutes[`${req.method} ${parts[2] || ''}`] || null;
}

async function handle(req, res) {
  const ctx = { req, res, url: new URL(req.url, 'http://localhost'), db: load() };
  const handler = route(ctx);
  if (!handler) return send(res, 404, page('Not found', '<p>Page not found.</p>'));
  await handler(ctx);
}

const server = http.createServer((req, res) => {
  handle(req, res).catch((err) => {
    console.error(err.stack);
    send(res, 500, page('Error', '<p>Something went wrong.</p>'));
  });
});

server.listen(Number(process.env.PORT || 0), '127.0.0.1', () => {
  console.log(`tasks listening on http://127.0.0.1:${server.address().port}`);
});
