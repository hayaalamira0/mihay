(function () {
  const scene = document.getElementById('scene');
  const obj = document.getElementById('obj');
  if (!scene || !obj) return;
  const flat = scene.dataset.kind === 'flat';
  let ry = -25, rx = flat ? 0 : -8, auto = true, drag = false, lx = 0, ly = 0;

  const draw = () => { obj.style.transform = `rotateX(${rx}deg) rotateY(${ry}deg)`; };

  scene.addEventListener('pointerdown', e => {
    drag = true; auto = false; lx = e.clientX; ly = e.clientY;
    scene.setPointerCapture(e.pointerId);
  });
  scene.addEventListener('pointermove', e => {
    if (!drag) return;
    ry += (e.clientX - lx) * 0.6;
    if (!flat) rx = Math.max(-70, Math.min(70, rx - (e.clientY - ly) * 0.4));
    lx = e.clientX; ly = e.clientY;
    draw();
  });
  const stop = () => { drag = false; };
  scene.addEventListener('pointerup', stop);
  scene.addEventListener('pointercancel', stop);
  document.getElementById('spin').addEventListener('click', () => { auto = !auto; });

  (function loop() {
    if (auto) { ry += 0.5; draw(); }
    requestAnimationFrame(loop);
  })();
  draw();
})();