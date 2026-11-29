/**
 * KnowledgeUpgrad — Ambient Nebula Background
 * Full-page canvas: slow-morphing glowing blobs + subtle star field.
 * Inspired by OpenAI's deep-space visual style.
 */
(() => {
  const CANVAS_ID = 'ku-nebula-canvas';

  /* ── blob definitions ──────────────────────────────── */
  const BLOBS = [
    { x: 0.18, y: 0.22, r: 0.38, hue: 248, sat: 72, lit: 42, speed: 0.00012, phase: 0.0  },
    { x: 0.78, y: 0.18, r: 0.30, hue: 195, sat: 80, lit: 38, speed: 0.00009, phase: 1.4  },
    { x: 0.55, y: 0.72, r: 0.34, hue: 270, sat: 65, lit: 36, speed: 0.00014, phase: 2.8  },
    { x: 0.88, y: 0.65, r: 0.22, hue: 215, sat: 75, lit: 40, speed: 0.00010, phase: 0.9  },
    { x: 0.12, y: 0.80, r: 0.20, hue: 290, sat: 60, lit: 34, speed: 0.00013, phase: 3.5  },
  ];

  /* ── star field ────────────────────────────────────── */
  const STAR_COUNT = 110;

  function randBetween(a, b) { return a + Math.random() * (b - a); }

  class Star {
    constructor(w, h) { this.reset(w, h, true); }
    reset(w, h, init) {
      this.x  = Math.random() * w;
      this.y  = init ? Math.random() * h : -2;
      this.r  = randBetween(0.4, 1.4);
      this.a  = randBetween(0.2, 0.7);
      this.vy = randBetween(0.04, 0.14);
      this.twinkle = Math.random() * Math.PI * 2;
      this.twinkleSpeed = randBetween(0.008, 0.022);
    }
    update(w, h) {
      this.y += this.vy;
      this.twinkle += this.twinkleSpeed;
      if (this.y > h + 2) this.reset(w, h, false);
    }
    draw(ctx) {
      const alpha = this.a * (0.6 + 0.4 * Math.sin(this.twinkle));
      ctx.beginPath();
      ctx.arc(this.x, this.y, this.r, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(200,210,255,${alpha})`;
      ctx.fill();
    }
  }

  function init() {
    const canvas = document.getElementById(CANVAS_ID);
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let w, h, stars, raf;

    function resize() {
      w = canvas.width  = window.innerWidth;
      h = canvas.height = document.documentElement.scrollHeight;
      stars = Array.from({ length: STAR_COUNT }, () => new Star(w, h));
    }

    function drawBlobs(t) {
      BLOBS.forEach(b => {
        /* slowly drift position */
        const px = (b.x + 0.06 * Math.sin(t * b.speed * 0.7 + b.phase)) * w;
        const py = (b.y + 0.05 * Math.cos(t * b.speed       + b.phase)) * h;
        const radius = b.r * Math.min(w, h) * (0.9 + 0.1 * Math.sin(t * b.speed * 1.3 + b.phase));

        /* breathe hue & lightness */
        const hue  = b.hue  + 12 * Math.sin(t * b.speed * 2 + b.phase);
        const lit  = b.lit  +  6 * Math.cos(t * b.speed * 1.5 + b.phase);

        const g = ctx.createRadialGradient(px, py, 0, px, py, radius);
        g.addColorStop(0,   `hsla(${hue},${b.sat}%,${lit}%,0.22)`);
        g.addColorStop(0.4, `hsla(${hue},${b.sat}%,${lit - 8}%,0.10)`);
        g.addColorStop(1,   `hsla(${hue},${b.sat}%,${lit - 16}%,0.00)`);

        ctx.beginPath();
        ctx.ellipse(px, py, radius, radius * 0.72, t * b.speed * 0.4 + b.phase, 0, Math.PI * 2);
        ctx.fillStyle = g;
        ctx.fill();
      });
    }

    let t = 0;
    function loop() {
      t += 16;

      /* resize height dynamically (page may have expanded) */
      const docH = document.documentElement.scrollHeight;
      if (Math.abs(canvas.height - docH) > 60) {
        canvas.height = docH;
        h = docH;
      }

      ctx.clearRect(0, 0, w, h);

      /* blobs */
      ctx.globalCompositeOperation = 'screen';
      drawBlobs(t);
      ctx.globalCompositeOperation = 'source-over';

      /* stars */
      stars.forEach(s => { s.update(w, h); s.draw(ctx); });

      raf = requestAnimationFrame(loop);
    }

    window.addEventListener('resize', () => {
      cancelAnimationFrame(raf);
      resize();
      loop();
    });

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      resize();
      ctx.globalCompositeOperation = 'screen';
      drawBlobs(0);
      ctx.globalCompositeOperation = 'source-over';
      stars.forEach(s => s.draw(ctx));
      return;
    }

    resize();
    loop();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
