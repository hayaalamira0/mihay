(function () {
  const box = document.getElementById('ads');
  if (!box) return;
  const slides = [...box.querySelectorAll('.ad')];
  const dots = box.querySelector('.dots');
  let i = 0, timer;

  slides.forEach((_, n) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('aria-label', 'إعلان ' + (n + 1));
    b.addEventListener('click', () => { show(n); restart(); });
    dots.appendChild(b);
  });

  function show(n) {
    i = n;
    slides.forEach((s, k) => s.classList.toggle('active', k === n));
    [...dots.children].forEach((d, k) => d.classList.toggle('on', k === n));
  }
  function restart() {
    clearInterval(timer);
    timer = setInterval(() => show((i + 1) % slides.length), 4500);
  }
  show(0);
  restart();
})();