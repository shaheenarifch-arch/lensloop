/* LensLoop guides: text size buttons, and the current section marked in the contents list.
   The size is remembered on this device only. Help: https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage */
(function () {
  var S = ['18px', '21px', '25px'], K = 'llTextSize';
  var bar = document.querySelector('.size');
  if (bar) {
    var bs = [].slice.call(bar.querySelectorAll('button'));
    var set = function (n) {
      document.body.style.setProperty('--fs', S[n]);
      bs.forEach(function (b, k) { b.setAttribute('aria-pressed', k === n); });
    };
    var saved = 0; try { saved = +localStorage.getItem(K) || 0; } catch (e) { /* storage blocked */ }
    set(S[saved] ? saved : 0); bar.hidden = false;
    bs.forEach(function (b, k) { b.addEventListener('click', function () { set(k); try { localStorage.setItem(K, k); } catch (e) { /* storage blocked */ } }); });
  }
  var box = document.querySelector('.side details');
  if (box && matchMedia('(max-width:700px)').matches) box.open = false;
  var links = [].slice.call(document.querySelectorAll('.side .toc a[href^="#"]'));
  if (!links.length || !('IntersectionObserver' in window)) return;
  var map = {};
  links.forEach(function (a) { var h = document.getElementById(decodeURIComponent(a.hash.slice(1))); if (h) map[h.id] = a; });
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) links.forEach(function (a) { a.classList.toggle('here', a === map[e.target.id]); }); });
  }, { rootMargin: '-90px 0px -70% 0px' });
  Object.keys(map).forEach(function (id) { io.observe(document.getElementById(id)); });
})();
