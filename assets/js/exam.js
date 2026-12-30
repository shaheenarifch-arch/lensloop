/* LensLoop home page. 1) Move the glasses over the scene. 2) "One or two": a quick frame picker.
   Everything here is optional: without JavaScript the photos, prices and links still work.
   Help: https://developer.mozilla.org/en-US/docs/Web/API/Pointer_events */
(function () {
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var sc = document.querySelector('.scene');
  if (sc) {
    var W, H, w, x, y, tx, ty, raf = 0, panel = sc.querySelector('.panel');
    var size = function () {
      W = sc.clientWidth; H = sc.clientHeight - panel.offsetHeight;
      w = Math.min(W * .86, H * 1.9, 860);
      sc.style.setProperty('--w', w + 'px');
    };
    var paint = function () { sc.style.setProperty('--gx', x + 'px'); sc.style.setProperty('--gy', y + 'px'); };
    var clamp = function () {
      tx = Math.max(-w * .3, Math.min(W - w * .7, tx));
      ty = Math.max(-w * .06, Math.min(H - w * .27, ty));
    };
    var step = function () {
      x += (tx - x) * .16; y += (ty - y) * .16; paint();
      raf = Math.abs(tx - x) + Math.abs(ty - y) > .4 ? requestAnimationFrame(step) : 0;
    };
    var to = function (a, b) { tx = a; ty = b; clamp(); if (calm) { x = tx; y = ty; paint(); } else if (!raf) raf = requestAnimationFrame(step); };
    var home = function () { return [(W - w) / 2, (H - w * .33) / 2]; };
    size(); var h = home(); x = h[0]; y = calm ? h[1] : -w * .4; paint(); sc.classList.add('ready'); to(h[0], h[1]);
    addEventListener('resize', function () { size(); var h = home(); to(h[0], h[1]); });
    sc.addEventListener('pointermove', function (e) {
      if (e.target.closest('.panel,.wear')) return;
      var r = sc.getBoundingClientRect();
      to(e.clientX - r.left - w / 2, e.clientY - r.top - w * .16);
    });
    sc.querySelector('.grab').addEventListener('keydown', function (e) {
      var d = { ArrowLeft: [-40, 0], ArrowRight: [40, 0], ArrowUp: [0, -40], ArrowDown: [0, 40] }[e.key];
      if (d) { e.preventDefault(); to(tx + d[0], ty + d[1]); }
    });
    var btns = [].slice.call(sc.querySelectorAll('.lenses button'));
    var say = sc.querySelector('.say p'), link = sc.querySelector('.say a'), cred = sc.querySelector('.credit');
    var load = function (s) { s.querySelectorAll('img[data-src]').forEach(function (i) { i.src = i.dataset.src; i.removeAttribute('data-src'); }); };
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        var s = sc.querySelector('.sc[data-l=' + b.dataset.l + ']'); load(s);
        sc.querySelectorAll('.sc').forEach(function (o) { o.classList.toggle('on', o === s); });
        btns.forEach(function (o) { o.setAttribute('aria-pressed', o === b); });
        say.textContent = b.dataset.say; link.textContent = b.dataset.link; link.href = b.dataset.href; cred.textContent = b.dataset.by;
      });
      b.addEventListener('pointerenter', function () { load(sc.querySelector('.sc[data-l=' + b.dataset.l + ']')); });
    });
  }

  var box = document.querySelector('.pair');
  if (!box) return;
  var all = [].slice.call(document.querySelectorAll('.fr[data-pick]')).map(function (f) {
    var a = f.querySelector('a'), i = f.querySelector('img');
    return { n: f.querySelector('b').textContent, p: f.querySelector('span:last-child').textContent, u: a.href, i: i.getAttribute('src'), a: i.alt };
  });
  var count = document.querySelector('.ask output'), LOOKS = 5, q, look, cur;
  var esc = function (s) { return s.replace(/[&<>"]/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
  function face(b, f) { b.querySelector('img').src = f.i; b.querySelector('img').alt = f.a; b.querySelector('span').textContent = f.n + ', ' + f.p; }
  function draw() {
    var b = box.querySelectorAll('button'); face(b[0], cur[0]); face(b[1], cur[1]);
    count.textContent = 'Look ' + look + ' of ' + LOOKS;
    box.classList.remove('swap'); void box.offsetWidth; box.classList.add('swap');
  }
  function start(focus) {
    q = all.slice().sort(function () { return Math.random() - .5; }); look = 1; cur = [q.pop(), q.pop()];
    box.classList.remove('done');
    box.innerHTML = [1, 2].map(function (n) { return '<button type="button" aria-label="Choose frame ' + n + '"><i aria-hidden="true">' + n + '</i><img width="640" height="640" alt="Glasses frame"><span></span></button>'; }).join('');
    box.querySelectorAll('button').forEach(function (b, k) { b.addEventListener('click', function () { pick(k); }); });
    draw(); if (focus) box.querySelector('button').focus();
  }
  function pick(k) {
    if (look === LOOKS) return end(cur[k]);
    look++; cur[1 - k] = q.pop(); draw();
  }
  function end(f) {
    count.textContent = 'Done'; box.classList.add('done');
    box.innerHTML = '<div class="found"><img src="' + esc(f.i) + '" alt="' + esc(f.a) + '" width="640" height="640"><div><h3 class="opt" tabindex="-1">' + esc(f.n) + ' is your one</h3><p>' + esc(f.p) + ' at the store, before lenses. Prices may change.</p><a class="btn" target="_blank" rel="sponsored noopener nofollow" href="' + esc(f.u) + '">Shop ' + esc(f.n) + '</a><button type="button" class="again">Start again</button></div></div>';
    box.querySelector('.again').addEventListener('click', function () { start(true); });
    box.querySelector('h3').focus({ preventScroll: true });
  }
  if (all.length > LOOKS + 1) start(false); else box.closest('section').hidden = true;
})();
