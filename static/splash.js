(function () {
  const s = document.getElementById('splash');
  if (!s) return;
  let finished = false;
  function finish() {
    if (finished) return;
    finished = true;
    s.classList.add('done');
    try { sessionStorage.removeItem('splashSeen'); } catch (e) {}
    setTimeout(() => s.remove(), 1100);
  }
  s.addEventListener('click', finish);
  setTimeout(finish, 10000);
})();