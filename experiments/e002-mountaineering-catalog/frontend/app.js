const API_BASE = (window.MOUNTAIN_API_BASE || (new URLSearchParams(window.location.search).get('api')) || 'http://127.0.0.1:8000').replace(/\/$/, '');

const app = document.querySelector('#app');
app.innerHTML = `
  <section class="panel">
    <h2>路线目录</h2>
    <div class="filters">
      <input id="f-q" placeholder="关键词(名称)" />
      <input id="f-region" placeholder="地区" />
      <input id="f-difficulty" placeholder="难度" />
      <button id="f-search">筛选</button>
      <button id="f-reset">重置</button>
    </div>
    <div id="routes-status" class="status"></div>
    <table class="data-table">
      <thead><tr><th>ID</th><th>名称</th><th>地区</th><th>难度</th><th>海拔(m)</th><th>状态</th><th>操作</th></tr></thead>
      <tbody id="routes-body"></tbody>
    </table>
    <div class="pager">
      <button id="routes-prev" title="previous">上一页</button>
      <span id="routes-pageinfo"></span>
      <button id="routes-next">下一页</button>
    </div>
    <h3 id="route-form-title">新增路线</h3>
    <form id="route-form" class="editor">
      <input type="hidden" id="route-id" />
      <input id="route-name" placeholder="名称" required />
      <input id="route-region" placeholder="地区" required />
      <input id="route-difficulty" placeholder="难度" required />
      <input id="route-elevation" type="number" placeholder="海拔(m)" required />
      <input id="route-status" placeholder="状态" required />
      <button type="submit" id="route-submit">保存路线</button>
      <button type="button" id="route-cancel">取消编辑</button>
    </form>
  </section>

  <section class="panel">
    <h2>攀登记录</h2>
    <div class="filters">
      <input id="c-route-id" placeholder="按路线ID筛选" />
      <button id="c-search">筛选</button>
      <button id="c-reset">重置</button>
    </div>
    <div id="climbs-status" class="status"></div>
    <table class="data-table">
      <thead><tr><th>ID</th><th>路线ID</th><th>攀登者</th><th>日期</th><th>结果</th><th>备注</th><th>操作</th></tr></thead>
      <tbody id="climbs-body"></tbody>
    </table>
    <div class="pager">
      <button id="climbs-prev" title="previous">上一页</button>
      <span id="climbs-pageinfo"></span>
      <button id="climbs-next">下一页</button>
    </div>
    <h3 id="climb-form-title">新增攀登记录</h3>
    <form id="climb-form" class="editor">
      <input type="hidden" id="climb-id" />
      <input id="climb-route-id" type="number" placeholder="路线ID" required />
      <input id="climb-climber" placeholder="攀登者" required />
      <input id="climb-date" type="date" required />
      <input id="climb-result" placeholder="结果(成功/放弃)" required />
      <input id="climb-notes" placeholder="备注" />
      <button type="submit" id="climb-submit">保存记录</button>
      <button type="button" id="climb-cancel">取消编辑</button>
    </form>
  </section>
`;

const routesState = { page: 1, pageSize: 10, totalPages: 0, total: 0, q: '', region: '', difficulty: '' };
const climbsState = { page: 1, pageSize: 10, totalPages: 0, total: 0, routeId: '' };

const el = (id) => document.getElementById(id);

function showStatus(target, message, type) {
  const node = el(target);
  node.textContent = message || '';
  node.className = 'status' + (type ? ' ' + type : '');
}

async function api(path, options) {
  const res = await fetch(API_BASE + path, Object.assign({ headers: { 'Content-Type': 'application/json' } }, options || {}));
  if (res.status === 204) return null;
  let data = null;
  try { data = await res.json(); } catch (e) { data = null; }
  if (!res.ok) {
    const msg = data && data.error ? data.error.message : ('请求失败 (' + res.status + ')');
    throw new Error(msg);
  }
  return data;
}

function setBusy(buttonId, busy, idleText) {
  const btn = el(buttonId);
  btn.disabled = busy;
  btn.textContent = busy ? '提交中...' : idleText;
}

// ---------- Routes ----------
async function loadRoutes() {
  showStatus('routes-status', '加载中...', '');
  const params = new URLSearchParams({ page: routesState.page, page_size: routesState.pageSize });
  if (routesState.q) params.set('q', routesState.q);
  if (routesState.region) params.set('region', routesState.region);
  if (routesState.difficulty) params.set('difficulty', routesState.difficulty);
  try {
    const data = await api('/api/routes?' + params.toString());
    routesState.total = data.total;
    routesState.totalPages = data.total_pages;
    renderRoutes(data.items);
    showStatus('routes-status', data.total === 0 ? '没有符合条件的路线' : '', '');
  } catch (err) {
    showStatus('routes-status', '加载路线失败: ' + err.message, 'error');
    renderRoutes([]);
  }
  updateRoutePager();
}

function renderRoutes(items) {
  const body = el('routes-body');
  body.innerHTML = '';
  if (!items || items.length === 0) {
    body.innerHTML = '<tr><td colspan="7" class="empty">暂无数据</td></tr>';
    return;
  }
  items.forEach((r) => {
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${r.id}</td><td>${escapeHtml(r.name)}</td><td>${escapeHtml(r.region)}</td><td>${escapeHtml(r.difficulty)}</td><td>${r.elevation_m}</td><td>${escapeHtml(r.status)}</td>`;
    const actions = document.createElement('td');
    const editBtn = document.createElement('button');
    editBtn.textContent = '编辑';
    editBtn.onclick = () => startEditRoute(r);
    const delBtn = document.createElement('button');
    delBtn.textContent = '删除';
    delBtn.onclick = () => deleteRoute(r.id);
    actions.appendChild(editBtn);
    actions.appendChild(delBtn);
    tr.appendChild(actions);
    body.appendChild(tr);
  });
}

function updateRoutePager() {
  el('routes-pageinfo').textContent = `第 ${routesState.page} / ${Math.max(routesState.totalPages, 1)} 页 · 共 ${routesState.total} 条`;
  el('routes-prev').disabled = routesState.page <= 1;
  el('routes-next').disabled = routesState.page >= routesState.totalPages;
}

function resetRouteForm() {
  el('route-id').value = '';
  el('route-form').reset();
  el('route-form-title').textContent = '新增路线';
  el('route-submit').textContent = '保存路线';
}

function startEditRoute(r) {
  el('route-id').value = r.id;
  el('route-name').value = r.name;
  el('route-region').value = r.region;
  el('route-difficulty').value = r.difficulty;
  el('route-elevation').value = r.elevation_m;
  el('route-status').value = r.status;
  el('route-form-title').textContent = '编辑路线 #' + r.id;
  el('route-submit').textContent = '更新路线';
}

async function deleteRoute(id) {
  if (!window.confirm('确定删除路线 #' + id + ' 吗？相关攀登记录也会被删除。')) return;
  try {
    await api('/api/routes/' + id, { method: 'DELETE' });
    await loadRoutes();
    await loadClimbs();
  } catch (err) {
    showStatus('routes-status', '删除失败: ' + err.message, 'error');
  }
}

async function submitRoute(evt) {
  evt.preventDefault();
  const id = el('route-id').value;
  const payload = {
    name: el('route-name').value.trim(),
    region: el('route-region').value.trim(),
    difficulty: el('route-difficulty').value.trim(),
    elevation_m: Number(el('route-elevation').value),
    status: el('route-status').value.trim(),
  };
  setBusy('route-submit', true, '保存路线');
  try {
    if (id) {
      await api('/api/routes/' + id, { method: 'PUT', body: JSON.stringify(payload) });
    } else {
      await api('/api/routes', { method: 'POST', body: JSON.stringify(payload) });
    }
    resetRouteForm();
    await loadRoutes();
  } catch (err) {
    showStatus('routes-status', '保存失败: ' + err.message, 'error');
  } finally {
    setBusy('route-submit', false, id ? '更新路线' : '保存路线');
  }
}

// ---------- Climbs ----------
async function loadClimbs() {
  showStatus('climbs-status', '加载中...', '');
  const params = new URLSearchParams({ page: climbsState.page, page_size: climbsState.pageSize });
  if (climbsState.routeId) params.set('route_id', climbsState.routeId);
  try {
    const data = await api('/api/climbs?' + params.toString());
    climbsState.total = data.total;
    climbsState.totalPages = data.total_pages;
    renderClimbs(data.items);
    showStatus('climbs-status', data.total === 0 ? '暂无攀登记录' : '', '');
  } catch (err) {
    showStatus('climbs-status', '加载记录失败: ' + err.message, 'error');
    renderClimbs([]);
  }
  updateClimbPager();
}

function renderClimbs(items) {
  const body = el('climbs-body');
  body.innerHTML = '';
  if (!items || items.length === 0) {
    body.innerHTML = '<tr><td colspan="7" class="empty">暂无数据</td></tr>';
    return;
  }
  items.forEach((c) => {
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${c.id}</td><td>${c.route_id}</td><td>${escapeHtml(c.climber)}</td><td>${escapeHtml(c.climbed_on)}</td><td>${escapeHtml(c.result)}</td><td>${escapeHtml(c.notes || '')}</td>`;
    const actions = document.createElement('td');
    const editBtn = document.createElement('button');
    editBtn.textContent = '编辑';
    editBtn.onclick = () => startEditClimb(c);
    const delBtn = document.createElement('button');
    delBtn.textContent = '删除';
    delBtn.onclick = () => deleteClimb(c.id);
    actions.appendChild(editBtn);
    actions.appendChild(delBtn);
    tr.appendChild(actions);
    body.appendChild(tr);
  });
}

function updateClimbPager() {
  el('climbs-pageinfo').textContent = `第 ${climbsState.page} / ${Math.max(climbsState.totalPages, 1)} 页 · 共 ${climbsState.total} 条`;
  el('climbs-prev').disabled = climbsState.page <= 1;
  el('climbs-next').disabled = climbsState.page >= climbsState.totalPages;
}

function resetClimbForm() {
  el('climb-id').value = '';
  el('climb-form').reset();
  el('climb-form-title').textContent = '新增攀登记录';
  el('climb-submit').textContent = '保存记录';
}

function startEditClimb(c) {
  el('climb-id').value = c.id;
  el('climb-route-id').value = c.route_id;
  el('climb-climber').value = c.climber;
  el('climb-date').value = c.climbed_on;
  el('climb-result').value = c.result;
  el('climb-notes').value = c.notes || '';
  el('climb-form-title').textContent = '编辑攀登记录 #' + c.id;
  el('climb-submit').textContent = '更新记录';
}

async function deleteClimb(id) {
  if (!window.confirm('确定删除攀登记录 #' + id + ' 吗？')) return;
  try {
    await api('/api/climbs/' + id, { method: 'DELETE' });
    await loadClimbs();
  } catch (err) {
    showStatus('climbs-status', '删除失败: ' + err.message, 'error');
  }
}

async function submitClimb(evt) {
  evt.preventDefault();
  const id = el('climb-id').value;
  const payload = {
    route_id: Number(el('climb-route-id').value),
    climber: el('climb-climber').value.trim(),
    climbed_on: el('climb-date').value,
    result: el('climb-result').value.trim(),
    notes: el('climb-notes').value.trim(),
  };
  setBusy('climb-submit', true, '保存记录');
  try {
    if (id) {
      await api('/api/climbs/' + id, { method: 'PUT', body: JSON.stringify(payload) });
    } else {
      await api('/api/climbs', { method: 'POST', body: JSON.stringify(payload) });
    }
    resetClimbForm();
    await loadClimbs();
  } catch (err) {
    showStatus('climbs-status', '保存失败: ' + err.message, 'error');
  } finally {
    setBusy('climb-submit', false, id ? '更新记录' : '保存记录');
  }
}

// ---------- Helpers ----------
function escapeHtml(value) {
  return String(value == null ? '' : value)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

// ---------- Wiring ----------
el('f-search').onclick = () => {
  routesState.q = el('f-q').value.trim();
  routesState.region = el('f-region').value.trim();
  routesState.difficulty = el('f-difficulty').value.trim();
  routesState.page = 1;
  loadRoutes();
};
el('f-reset').onclick = () => {
  el('f-q').value = ''; el('f-region').value = ''; el('f-difficulty').value = '';
  routesState.q = ''; routesState.region = ''; routesState.difficulty = ''; routesState.page = 1;
  loadRoutes();
};
el('routes-prev').onclick = () => { if (routesState.page > 1) { routesState.page -= 1; loadRoutes(); } };
el('routes-next').onclick = () => { if (routesState.page < routesState.totalPages) { routesState.page += 1; loadRoutes(); } };
el('route-form').onsubmit = submitRoute;
el('route-cancel').onclick = resetRouteForm;

el('c-search').onclick = () => {
  climbsState.routeId = el('c-route-id').value.trim();
  climbsState.page = 1;
  loadClimbs();
};
el('c-reset').onclick = () => { el('c-route-id').value = ''; climbsState.routeId = ''; climbsState.page = 1; loadClimbs(); };
el('climbs-prev').onclick = () => { if (climbsState.page > 1) { climbsState.page -= 1; loadClimbs(); } };
el('climbs-next').onclick = () => { if (climbsState.page < climbsState.totalPages) { climbsState.page += 1; loadClimbs(); } };
el('climb-form').onsubmit = submitClimb;
el('climb-cancel').onclick = resetClimbForm;

loadRoutes();
loadClimbs();
