(() => {
  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (prefersReducedMotion) return;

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
  elements.forEach((element, index) => {
    element.classList.add('ku-reveal');
    element.style.setProperty('--ku-reveal-delay', `${Math.min(index % 4, 3) * 70}ms`);
  });

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('ku-reveal-visible');
        observer.unobserve(entry.target);
      }
    });
  }, {
    threshold: 0.12,
    rootMargin: '0px 0px -8% 0px',
  });

  elements.forEach((element) => observer.observe(element));
})();

(() => {
  const stage = document.querySelector('.ku-visual-stage');
  const images = document.querySelectorAll('.ku-ai-image');
  if (!stage) return;

  if (images.length > 1) {
    let current = 0;
    window.setInterval(() => {
      images[current].classList.remove('ku-ai-image-active');
      current = (current + 1) % images.length;
      images[current].classList.add('ku-ai-image-active');
    }, 4200);
  }

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const slider = stage.closest('.ku-slider');
  if (!slider) return;

  slider.addEventListener('mousemove', (event) => {
    const rect = slider.getBoundingClientRect();
    const x = (event.clientX - rect.left) / rect.width - 0.5;
    const y = (event.clientY - rect.top) / rect.height - 0.5;
    stage.style.transform = `translateY(-50%) perspective(1100px) rotateY(${-7 + x * 5}deg) rotateX(${-y * 4}deg)`;
  });

  slider.addEventListener('mouseleave', () => {
    stage.style.transform = 'translateY(-50%) perspective(1100px) rotateY(-7deg) rotateX(0deg)';
  });
})();
