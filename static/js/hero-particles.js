/**
 * KnowledgeUpgrad — Hero Particle Mesh
 * Renders an animated 3-D-style node network on a <canvas>.
 * Inspired by fractal.ai deep-tech aesthetics.
 */
(() => {
  const CANVAS_ID  = 'ku-particle-canvas';
  const NODE_COUNT = 72;
  const MAX_DIST   = 160;
  const SPEED      = 0.38;
  const NODE_R     = 2.2;

  /* colour palette — cool indigo / cyan */
  const COLOURS = ['#818cf8','#6366f1','#38bdf8','#7dd3fc','#a5b4fc'];

  function rand(min, max) { return min + Math.random() * (max - min); }
  function pickColour() { return COLOURS[Math.floor(Math.random() * COLOURS.length)]; }

  class Node {
    constructor(w, h) {
      this.reset(w, h);
    }
    reset(w, h) {
      this.x  = rand(0, w);
      this.y  = rand(0, h);
      this.z  = rand(0.3, 1);           /* pseudo-depth */
      this.vx = rand(-SPEED, SPEED) * this.z;
      this.vy = rand(-SPEED, SPEED) * this.z;
      this.r  = NODE_R * (0.6 + this.z * 0.6);
      this.colour = pickColour();
    }
    move(w, h) {
      this.x += this.vx;
      this.y += this.vy;
      if (this.x < 0 || this.x > w) this.vx *= -1;
      if (this.y < 0 || this.y > h) this.vy *= -1;
    }
    draw(ctx) {
      ctx.beginPath();
      ctx.arc(this.x, this.y, this.r, 0, Math.PI * 2);
      ctx.fillStyle = this.colour;
      ctx.globalAlpha = 0.55 + this.z * 0.35;
      ctx.fill();
      ctx.globalAlpha = 1;
    }
  }

  function init() {
    const canvas = document.getElementById(CANVAS_ID);
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    let w, h, nodes, raf;
    let mouse = { x: -9999, y: -9999 };

    function resize() {
      const rect = canvas.parentElement.getBoundingClientRect();
      w = canvas.width  = rect.width;
      h = canvas.height = rect.height;
      nodes = Array.from({ length: NODE_COUNT }, () => new Node(w, h));
    }

    function drawEdges() {
      for (let i = 0; i < nodes.length; i++) {
        for (let j = i + 1; j < nodes.length; j++) {
          const a = nodes[i], b = nodes[j];
          const dx = a.x - b.x, dy = a.y - b.y;
          const dist = Math.sqrt(dx * dx + dy * dy);
          if (dist < MAX_DIST) {
            const alpha = (1 - dist / MAX_DIST) * 0.22;
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.strokeStyle = `rgba(129,140,248,${alpha})`;
            ctx.lineWidth = 1;
            ctx.stroke();
          }
        }
        /* mouse attraction edges */
        const a = nodes[i];
        const mdx = a.x - mouse.x, mdy = a.y - mouse.y;
        const mdist = Math.sqrt(mdx * mdx + mdy * mdy);
        if (mdist < MAX_DIST * 1.4) {
          const alpha = (1 - mdist / (MAX_DIST * 1.4)) * 0.38;
          ctx.beginPath();
          ctx.moveTo(a.x, a.y);
          ctx.lineTo(mouse.x, mouse.y);
          ctx.strokeStyle = `rgba(56,189,248,${alpha})`;
          ctx.lineWidth = 1.4;
          ctx.stroke();
        }
      }
    }

    function loop() {
      ctx.clearRect(0, 0, w, h);
      nodes.forEach(n => { n.move(w, h); n.draw(ctx); });
      drawEdges();
      raf = requestAnimationFrame(loop);
    }

    function onMouse(e) {
      const rect = canvas.getBoundingClientRect();
      mouse.x = e.clientX - rect.left;
      mouse.y = e.clientY - rect.top;
    }
    function onLeave() { mouse.x = -9999; mouse.y = -9999; }

    window.addEventListener('resize', () => {
      cancelAnimationFrame(raf);
      resize();
      loop();
    });
    canvas.addEventListener('mousemove', onMouse);
    canvas.addEventListener('mouseleave', onLeave);

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      resize();
      /* still draw one static frame */
      ctx.clearRect(0, 0, w, h);
      nodes.forEach(n => n.draw(ctx));
      drawEdges();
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
