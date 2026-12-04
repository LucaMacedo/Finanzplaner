document.addEventListener('DOMContentLoaded', function(){
  const addBtn = document.getElementById('add-cat');
  if (addBtn) {
    addBtn.addEventListener('click', async (e) => {
      e.preventDefault();
      const input = document.getElementById('new-cat');
      const name = input.value.trim();
      if (!name) return;
      const res = await fetch('/categories', { method: 'POST', headers: {'Content-Type':'application/x-www-form-urlencoded'}, body: 'name='+encodeURIComponent(name)});
      if (res.ok) {
        const data = await res.json();
        const ul = document.getElementById('cat-list');
        const li = document.createElement('li');
        li.className = 'list-group-item d-flex justify-content-between align-items-center';
        li.innerHTML = `${data.name} <button class="btn btn-sm btn-danger btn-delete-cat" data-id="${data.id}">Löschen</button>`;
        ul.appendChild(li);
        input.value = '';
      } else {
        const j = await res.json(); alert(j.error || 'Fehler');
      }
    });
  }

  document.body.addEventListener('click', async (e) => {
    if (e.target.matches('.btn-delete-cat')) {
      const id = e.target.dataset.id;
      if (!confirm('Kategorie löschen?')) return;
      const form = new URLSearchParams(); form.append('id', id);
      const res = await fetch('/categories/delete', { method: 'POST', headers: {'Content-Type':'application/x-www-form-urlencoded'}, body: form.toString() });
      if (res.ok) { e.target.closest('li').remove(); }
      else { const j = await res.json(); alert(j.error || 'Fehler'); }
    }
  });
});
