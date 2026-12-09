/* Tariff Desk — shared page behaviour. No dependencies, no tracking. */
(function () {
  'use strict';

  // Kept so a quick console check can prove nothing threw on this page.
  window.__errors = [];
  window.addEventListener('error', function (e) {
    window.__errors.push((e.message || 'error') + ' @ ' + (e.filename || '') + ':' + (e.lineno || 0));
  });

  var header = document.querySelector('.site-header');
  var onScroll = function () {
    if (!header) return;
    header.classList.toggle('is-scrolled', window.scrollY > 6);
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  var yr = document.getElementById('yr');
  if (yr) yr.textContent = String(new Date().getFullYear());

  // Reveal on scroll, once. Falls back to visible when unsupported.
  var targets = document.querySelectorAll('.section, .hub-card, .feature, .banner, .timeline');
  if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.06 });
    targets.forEach(function (t) { t.classList.add('reveal'); io.observe(t); });
  }
})();
