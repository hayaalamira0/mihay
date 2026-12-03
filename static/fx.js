(function () {
  if (matchMedia('(hover:hover)').matches) {
    document.querySelectorAll('.card').forEach(function (c) {
      c.addEventListener('mousemove', function (e) {
        var r = c.getBoundingClientRect();
        var x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
        c.style.transform = 'perspective(700px) rotateY(' + (x - .5) * 12 + 'deg) rotateX(' + (.5 - y) * 12 + 'deg) translateY(-6px)';
        c.style.setProperty('--mx', x * 100 + '%');
        c.style.setProperty('--my', y * 100 + '%');
      });
      c.addEventListener('mouseleave', function () { c.style.transform = ''; });
    });
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      var el = en.target;
      el.classList.add('in');
      io.unobserve(el);
      setTimeout(function () {
        el.classList.remove('reveal', 'in');
        el.style.transitionDelay = '';
      }, 900);
    });
  }, { threshold: .12 });
  document.querySelectorAll('.card,.tile,.sec-title,.review,.meter').forEach(function (el, i) {
    el.style.transitionDelay = (i % 6) * 70 + 'ms';
    el.classList.add('reveal');
    io.observe(el);
  });
})();
/* خلفية حية */
(function () {
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  var cv = document.createElement('canvas');
  cv.id = 'tz-bg';
  document.body.prepend(cv);
  var ctx = cv.getContext('2d'), W, H, pts = [];
  function size() {
    W = cv.width = innerWidth; H = cv.height = innerHeight;
    var n = Math.min(70, Math.floor(W * H / 20000));
    pts = [];
    for (var i = 0; i < n; i++) pts.push({
      x: Math.random() * W, y: Math.random() * H,
      vx: (Math.random() - .5) * .35, vy: (Math.random() - .5) * .35
    });
  }
  function loop() {
    var dark = document.documentElement.dataset.theme === 'dark';
    var col = dark ? '120,160,255' : '59,110,230';
    ctx.clearRect(0, 0, W, H);
    for (var i = 0; i < pts.length; i++) {
      var p = pts[i];
      p.x += p.vx; p.y += p.vy;
      if (p.x < 0 || p.x > W) p.vx *= -1;
      if (p.y < 0 || p.y > H) p.vy *= -1;
      ctx.beginPath();
      ctx.arc(p.x, p.y, 1.8, 0, 6.283);
      ctx.fillStyle = 'rgba(' + col + ',.8)';
      ctx.fill();
      for (var j = i + 1; j < pts.length; j++) {
        var q = pts[j], d = Math.hypot(p.x - q.x, p.y - q.y);
        if (d < 130) {
          ctx.strokeStyle = 'rgba(' + col + ',' + (1 - d / 130) * .35 + ')';
          ctx.lineWidth = 1;
          ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke();
        }
      }
    }
    requestAnimationFrame(loop);
  }
  addEventListener('resize', size);
  size(); loop();
})();

/* أرقام متحركة (تنحط تلقائياً تحت العنوان الرئيسي) */
(function () {
  var hero = document.querySelector('.hero');
  if (!hero) return;
  var box = document.createElement('div');
  box.className = 'tz-stats';
  box.innerHTML =
    '<div class="tz-stat"><b data-count="500" data-plus="1">0</b><span>جهاز</span></div>' +
    '<div class="tz-stat"><b data-count="1000" data-plus="1">0</b><span>تقييم</span></div>' +
    '<div class="tz-stat"><b data-count="12" data-plus="0">0</b><span>قسم</span></div>';
  hero.insertAdjacentElement('afterend', box);

  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      io.unobserve(e.target);
      var el = e.target, end = +el.dataset.count, plus = el.dataset.plus === '1', t0 = performance.now(), dur = 1800;
      (function step(t) {
        var k = Math.min((t - t0) / dur, 1), v = Math.round(end * (1 - Math.pow(1 - k, 3)));
        el.textContent = (plus ? '+' : '') + v.toLocaleString('en');
        if (k < 1) requestAnimationFrame(step);
      })(t0);
    });
  }, { threshold: .4 });
  box.querySelectorAll('b').forEach(function (b) { io.observe(b); });
})();