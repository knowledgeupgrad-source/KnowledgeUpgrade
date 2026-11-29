/* KnowledgeUpgrad — scroll-reveal + hero interactions */

/* ── 1. Scroll-reveal ─────────────────────────────────── */
(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const selectors = [
    '.ku-about .row',
    '.ku-explore .sectionHeading',
    '.ku-explore .row > [class*="col-"]',
    '.ku-why .sectionHeading',
    '.ku-why .row > [class*="col-"]',
    '.blog-card',
    '.form-shell',
    '.inner-banner .container',
    '.page-hero-dark .container',
  ];

  const elements = document.querySelectorAll(selectors.join(','));
  elements.forEach((el, index) => {
    el.classList.add('ku-reveal');
    /* stagger: 0 / 70 / 140 / 210 ms, then reset */
    el.style.setProperty('--ku-reveal-delay', `${(index % 4) * 70}ms`);
  });

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('ku-reveal-visible');
        observer.unobserve(entry.target);
      }
    });
  }, {
    threshold: 0.10,
    rootMargin: '0px 0px -6% 0px',
  });

  elements.forEach((el) => observer.observe(el));
})();


/* ── 2. Hero visual-stage AI image rotator ───────────── */
(() => {
  const images = document.querySelectorAll('.ku-ai-image');
  if (images.length < 2) return;

  let current = 0;
  setInterval(() => {
    images[current].classList.remove('ku-ai-image-active');
    current = (current + 1) % images.length;
    images[current].classList.add('ku-ai-image-active');
  }, 4200);
})();


/* ── 3. Hero stage mouse-parallax tilt ────────────────── */
(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const stage  = document.querySelector('.ku-visual-stage');
  const slider = document.querySelector('.ku-slider');
  if (!stage || !slider) return;

  const BASE = 'translateY(-50%) perspective(1200px)';

  slider.addEventListener('mousemove', (e) => {
    const rect = slider.getBoundingClientRect();
    const x = (e.clientX - rect.left)  / rect.width  - 0.5;   /* -0.5 → +0.5 */
    const y = (e.clientY - rect.top)   / rect.height - 0.5;
    stage.style.transform = `${BASE} rotateY(${-8 + x * 6}deg) rotateX(${-y * 5}deg)`;
  });

  slider.addEventListener('mouseleave', () => {
    stage.style.transform = `${BASE} rotateY(-8deg) rotateX(0deg)`;
  });
})();


/* ── 4. Sticky header elevation on scroll ─────────────── */
(() => {
  const header = document.querySelector('.mainHeader');
  if (!header) return;

  const toggle = () => {
    if (window.scrollY > 24) {
      header.classList.add('fixedHeader');
    } else {
      header.classList.remove('fixedHeader');
    }
  };

  window.addEventListener('scroll', toggle, { passive: true });
  toggle(); /* run once on load */
})();
