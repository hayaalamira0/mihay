const root = document.documentElement;

document.getElementById('theme-toggle').addEventListener('click', () => {
  const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
  root.dataset.theme = next;
  try { localStorage.setItem('tz-theme', next); } catch (e) {}
});

let favs = [];
if (window.TZ_USER) {
  favs = window.TZ_FAVS || [];
} else {
  try { favs = JSON.parse(localStorage.getItem('tz-favs')) || []; } catch (e) { favs = []; }
}

function saveLocal() {
  if (window.TZ_USER) return;
  try { localStorage.setItem('tz-favs', JSON.stringify(favs)); } catch (e) {}
}

function refreshFavPage() {
  const grid = document.getElementById('fav-grid');
  if (!grid) return;
  let shown = 0;
  grid.querySelectorAll('.card').forEach(c => {
    const on = favs.includes(c.dataset.id);
    c.hidden = !on;
    if (on) shown++;
  });
  document.getElementById('fav-empty').hidden = shown > 0;
}

document.querySelectorAll('.fav').forEach(btn => {
  const id = btn.dataset.id;
  const setState = on => {
    btn.setAttribute('aria-pressed', String(on));
    btn.textContent = on ? '♥' : '♡';
  };
  setState(favs.includes(id));
  btn.addEventListener('click', async () => {
    const on = !favs.includes(id);
    if (window.TZ_USER) {
      try {
        const res = await fetch('/api/favorite/' + id, { method: 'POST' });
        if (!res.ok) return;
      } catch (e) { return; }
    }
    favs = on ? [...favs, id] : favs.filter(x => x !== id);
    saveLocal();
    setState(on);
    refreshFavPage();
  });
});
refreshFavPage();