const API_BASE = new URLSearchParams(window.location.search).get('api') || `${window.location.protocol}//${window.location.host}`;
const state = { page: 1, pageSize: 3, total: 0, totalPages: 0, search: '', category: '', status: '', editingId: null };
const $ = (id) => document.getElementById(id);

function setMessage(id, text, type = '') {
  const node = $(id);
  node.textContent = text;
  node.className = `message${type ? ` ${type}` : ''}`;
}

async function api(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  const data = response.status === 204 ? null : await response.json();
  if (!response.ok) throw new Error(data?.error?.message || `请求失败 (${response.status})`);
  return data;
}

function resetForm() {
  $('dish-form').reset();
  $('dish-id').value = '';
  $('dish-category').value = '主菜';
  $('dish-status').value = '在售';
  $('dish-form-title').textContent = '新增菜品';
  $('form-mode').textContent = 'CREATE';
  $('save-dish').textContent = '保存菜品';
  $('cancel-edit').hidden = true;
  state.editingId = null;
}

function renderRows(items) {
  const body = $('dish-rows');
  body.innerHTML = '';
  if (!items.length) {
    body.innerHTML = '<tr><td class="empty" colspan="5">没有符合条件的菜品</td></tr>';
    return;
  }
  for (const dish of items) {
    const row = document.createElement('tr');
    row.dataset.dishId = String(dish.id);
    row.innerHTML = `
      <td class="dish-name">${escapeHtml(dish.name)}</td>
      <td>${escapeHtml(dish.category)}</td>
      <td>¥${Number(dish.price).toFixed(2)}</td>
      <td><span class="status-${dish.status === '在售' ? 'active' : 'soldout'}">${escapeHtml(dish.status)}</span></td>
      <td><div class="row-actions">
        <button class="edit-dish" type="button">编辑</button>
        <button class="delete-dish danger" type="button">删除</button>
      </div></td>`;
    row.querySelector('.edit-dish').addEventListener('click', () => beginEdit(dish));
    row.querySelector('.delete-dish').addEventListener('click', () => deleteDish(dish));
    body.appendChild(row);
  }
}

async function loadDishes() {
  setMessage('list-status', '加载中...');
  const params = new URLSearchParams({ page: state.page, page_size: state.pageSize });
  if (state.search) params.set('search', state.search);
  if (state.category) params.set('category', state.category);
  if (state.status) params.set('status', state.status);
  try {
    const data = await api(`/api/dishes?${params}`);
    state.total = data.total;
    state.totalPages = data.total_pages;
    renderRows(data.items);
    $('page-info').textContent = `第 ${state.page} / ${Math.max(1, state.totalPages)} 页 · 共 ${state.total} 条`;
    $('previous-page').disabled = state.page <= 1;
    $('next-page').disabled = state.page >= state.totalPages || state.totalPages === 0;
    setMessage('list-status', `${state.total} 条结果`, 'success');
  } catch (error) {
    renderRows([]);
    setMessage('list-status', `加载失败: ${error.message}`, 'error');
  }
}

function beginEdit(dish) {
  state.editingId = dish.id;
  $('dish-id').value = dish.id;
  $('dish-name').value = dish.name;
  $('dish-category').value = dish.category;
  $('dish-price').value = dish.price;
  $('dish-status').value = dish.status;
  $('dish-form-title').textContent = `编辑菜品 #${dish.id}`;
  $('form-mode').textContent = 'EDIT';
  $('save-dish').textContent = '更新菜品';
  $('cancel-edit').hidden = false;
  $('dish-name').focus();
}

async function submitDish(event) {
  event.preventDefault();
  const payload = {
    name: $('dish-name').value.trim(),
    category: $('dish-category').value,
    price: Number($('dish-price').value),
    status: $('dish-status').value,
  };
  const method = state.editingId ? 'PUT' : 'POST';
  const path = state.editingId ? `/api/dishes/${state.editingId}` : '/api/dishes';
  $('save-dish').disabled = true;
  try {
    await api(path, { method, body: JSON.stringify(payload) });
    resetForm();
    state.page = 1;
    setMessage('form-message', method === 'POST' ? '菜品已创建' : '菜品已更新', 'success');
    await loadDishes();
  } catch (error) {
    setMessage('form-message', `保存失败: ${error.message}`, 'error');
  } finally {
    $('save-dish').disabled = false;
  }
}

async function deleteDish(dish) {
  if (!window.confirm(`确定删除“${dish.name}”吗？`)) return;
  try {
    await api(`/api/dishes/${dish.id}`, { method: 'DELETE' });
    setMessage('form-message', `已删除 ${dish.name}`, 'success');
    await loadDishes();
  } catch (error) {
    setMessage('list-status', `删除失败: ${error.message}`, 'error');
  }
}

function applyFilters(event) {
  event.preventDefault();
  state.search = $('filter-search').value.trim();
  state.category = $('filter-category').value;
  state.status = $('filter-status').value;
  state.page = 1;
  loadDishes();
}

function escapeHtml(value) {
  return String(value).replace(/[&<>'"]/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[char]));
}

$('dish-form').addEventListener('submit', submitDish);
$('cancel-edit').addEventListener('click', resetForm);
$('filter-form').addEventListener('submit', applyFilters);
$('reset-filter').addEventListener('click', () => {
  $('filter-form').reset();
  state.search = '';
  state.category = '';
  state.status = '';
  state.page = 1;
  loadDishes();
});
$('previous-page').addEventListener('click', () => { state.page -= 1; loadDishes(); });
$('next-page').addEventListener('click', () => { state.page += 1; loadDishes(); });
resetForm();
loadDishes();
