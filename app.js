const VERSION = '1.0.1';
const KEY = 'products';
const $ = (s) => document.getElementById(s);
const FIELDS = ['id', 'name', 'description', 'price', 'dateAdded', 'sklad'];

let products = JSON.parse(localStorage.getItem(KEY) || '[]');
let editingId = null;
let sort = { field: null, dir: 1 };

// "01", "001" і "1" — це той самий ID (BUG-001)
function normalizeId(id) {
  return /^\d+$/.test(id) ? id.replace(/^0+(?=\d)/, '') : id;
}

function validate(p) {
  const errors = [];
  if (FIELDS.some((f) => p[f] === '')) errors.push('Усі поля обовʼязкові.');
  if (p.id !== '' && !/^\d+$/.test(p.id)) errors.push('ID має бути цілим невідʼємним числом.');
  if (p.price !== '' && !Number.isFinite(Number(p.price))) errors.push('Price має бути числом.');
  else if (Number(p.price) < 0) errors.push('Price не може бути відʼємною.');
  if (products.some((x) => x.id !== editingId && normalizeId(x.id) === normalizeId(p.id))) errors.push('Товар з таким ID вже існує.');
  return errors;
}

function save() {
  localStorage.setItem(KEY, JSON.stringify(products));
}

function render() {
  const list = [...products];
  if (sort.field) list.sort((a, b) => (Number(a[sort.field]) - Number(b[sort.field])) * sort.dir);
  $('rows').replaceChildren(...list.map((p) => {
    const tr = document.createElement('tr');
    FIELDS.forEach((f) => { tr.insertCell().textContent = f === 'price' ? Number(p[f]).toFixed(2) : p[f]; });
    const actions = tr.insertCell();
    [['Редагувати', () => edit(p.id)], ['Видалити', () => remove(p.id)]].forEach(([text, fn]) => {
      const b = document.createElement('button');
      b.textContent = text;
      b.onclick = fn;
      actions.append(b, ' ');
    });
    return tr;
  }));
}

function resetForm() {
  $('form').reset();
  editingId = null;
  $('errors').textContent = '';
  $('formTitle').textContent = 'Додати товар';
}

function edit(id) {
  const p = products.find((x) => x.id === id);
  FIELDS.forEach((f) => { $(f).value = p[f]; });
  editingId = id;
  $('errors').textContent = '';
  $('formTitle').textContent = 'Редагувати товар ID ' + id;
}

function remove(id) {
  if (!confirm('Видалити товар ID ' + id + '?')) return;
  products = products.filter((x) => x.id !== id);
  if (editingId === id) resetForm();
  save();
  render();
}

$('form').addEventListener('submit', (e) => {
  e.preventDefault();
  const p = Object.fromEntries(FIELDS.map((f) => [f, $(f).value.trim()]));
  const errors = validate(p);
  if (errors.length) { $('errors').textContent = errors.join(' '); return; }
  p.id = normalizeId(p.id);
  if (editingId === null) products.push(p);
  else products[products.findIndex((x) => x.id === editingId)] = p;
  save();
  resetForm();
  render();
});

$('cancel').onclick = resetForm;
document.querySelectorAll('[data-sort]').forEach((b) => {
  b.onclick = () => {
    const f = b.dataset.sort;
    sort = { field: f, dir: sort.field === f ? -sort.dir : 1 };
    render();
  };
});
$('version').textContent = 'v' + VERSION;
render();
