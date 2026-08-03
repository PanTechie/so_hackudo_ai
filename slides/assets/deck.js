/* PanHacker AI — motor de slides compartilhado.
   Uso no HTML da aula:
     <div class="deck" data-aula="06 · AGENTOS"> ...<section class="slide">... </div>
   Navegação: ← → ↑ ↓ espaço PageUp/Down Home End · setas/pontos (botões) · swipe.
   Acessibilidade: controles são <button> com aria-label e foco visível;
   aria-live anuncia a troca; respeita prefers-reduced-motion; deep-link via #N. */
(function () {
  const deck = document.querySelector('.deck');
  const slides = [...deck.querySelectorAll('.slide')];
  if (!slides.length) return;

  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const progress = document.createElement('div');
  progress.className = 'progress';
  document.body.appendChild(progress);

  const dotsWrap = document.createElement('div');
  dotsWrap.className = 'dots';
  dotsWrap.setAttribute('role', 'tablist');
  dotsWrap.setAttribute('aria-label', 'Navegação de slides');
  document.body.appendChild(dotsWrap);

  const hud = document.createElement('div');
  hud.className = 'hud';
  hud.innerHTML =
    '<div class="id">AULA <b>' + (deck.dataset.aula || '') + '</b></div>' +
    '<nav class="nav" aria-label="Controles do slide">' +
    '<button type="button" id="pk-prev" aria-label="Slide anterior">‹</button>' +
    '<button type="button" id="pk-next" aria-label="Próximo slide">›</button></nav>';
  document.body.appendChild(hud);

  const hint = document.createElement('div');
  hint.className = 'hint';
  hint.innerHTML = 'use <kbd>←</kbd> <kbd>→</kbd> ou <kbd>espaço</kbd>';
  document.body.appendChild(hint);

  const live = document.createElement('div');
  live.setAttribute('aria-live', 'polite');
  live.style.cssText = 'position:fixed;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)';
  document.body.appendChild(live);

  slides.forEach((s, idx) => {
    s.setAttribute('role', 'group');
    s.setAttribute('aria-roledescription', 'slide');
    s.setAttribute('aria-label', (idx + 1) + ' de ' + slides.length);
    s.setAttribute('tabindex', '-1');
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'dot';
    b.setAttribute('role', 'tab');
    b.setAttribute('aria-label', 'Ir para o slide ' + (idx + 1));
    b.addEventListener('click', () => go(idx));
    dotsWrap.appendChild(b);
  });
  const dots = [...dotsWrap.children];

  let i = -1;
  function go(n, focus) {
    const target = Math.max(0, Math.min(slides.length - 1, n));
    if (target === i) return;
    i = target;
    slides.forEach((s, idx) => s.classList.toggle('active', idx === i));
    dots.forEach((d, idx) => {
      d.classList.toggle('on', idx === i);
      d.setAttribute('aria-selected', idx === i ? 'true' : 'false');
    });
    progress.style.transform = 'scaleX(' + (i / (slides.length - 1)) + ')';
    live.textContent = 'Slide ' + (i + 1) + ' de ' + slides.length;
    if (('#' + (i + 1)) !== location.hash) history.replaceState(null, '', '#' + (i + 1));
    if (focus !== false) slides[i].focus({ preventScroll: true });
  }
  const next = () => go(i + 1);
  const prev = () => go(i - 1);

  document.getElementById('pk-next').addEventListener('click', next);
  document.getElementById('pk-prev').addEventListener('click', prev);

  addEventListener('keydown', (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (['ArrowRight', 'ArrowDown', ' ', 'PageDown'].includes(e.key)) { e.preventDefault(); next(); }
    else if (['ArrowLeft', 'ArrowUp', 'PageUp'].includes(e.key)) { e.preventDefault(); prev(); }
    else if (e.key === 'Home') { e.preventDefault(); go(0); }
    else if (e.key === 'End') { e.preventDefault(); go(slides.length - 1); }
  });

  // Swipe (toque)
  let x0 = null;
  addEventListener('touchstart', (e) => (x0 = e.touches[0].clientX), { passive: true });
  addEventListener('touchend', (e) => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 50) (dx < 0 ? next : prev)();
    x0 = null;
  });

  // Deep-link / navegação do browser via hash
  addEventListener('hashchange', () => {
    const n = parseInt(location.hash.replace('#', ''), 10);
    if (Number.isFinite(n)) go(n - 1);
  });
  const start = parseInt(location.hash.replace('#', ''), 10);
  go(Number.isFinite(start) && start > 0 ? start - 1 : 0, false);

  // Esconde a dica após a primeira navegação
  let moved = false;
  ['click', 'keydown', 'touchend'].forEach((ev) =>
    addEventListener(ev, () => {
      if (moved) return; moved = true;
      hint.style.transition = 'opacity .6s'; hint.style.opacity = '0';
      setTimeout(() => hint.remove(), 800);
    }, { once: true })
  );
})();
