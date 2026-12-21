/**
 * Sahara Christmas & New Year Crossover Theme
 * Combines Erg Chegaga luxury golden desert aesthetics with festive Christmas lights,
 * hanging ornaments, Santa hat logo accent, and gentle snow + golden stardust.
 */
(function () {
  'use strict';

  function initChristmasDesert() {
    if (document.getElementById('xmas-top-bar')) return;

    // 1. Top Festive Announcement Bar
    var topBar = document.createElement('div');
    topBar.id = 'xmas-top-bar';
    topBar.innerHTML =
      '<div class="xmas-bar-inner">' +
        '<span>🎄 <span class="xmas-gold">Sahara Christmas &amp; New Year Season</span> — Magical Nights Under the Erg Chegaga Stars ✨</span>' +
        '<a href="tours.html" class="xmas-cta-pill">🎁 Festive Tours</a>' +
      '</div>';
    document.body.prepend(topBar);

    // 2. Festive String Lights
    var lights = document.createElement('div');
    lights.id = 'xmas-lights';
    var strand = document.createElement('div');
    strand.className = 'xmas-strand';
    var bulbCount = window.innerWidth < 768 ? 16 : 34;
    var colors = ['bulb-gold', 'bulb-red', 'bulb-green', 'bulb-amber'];
    for (var i = 0; i < bulbCount; i++) {
      var bulb = document.createElement('span');
      bulb.className = 'xmas-bulb ' + colors[i % colors.length];
      strand.appendChild(bulb);
    }
    lights.appendChild(strand);
    document.body.appendChild(lights);

    function syncTopOffset() {
      var barHeight = topBar.offsetHeight || 46;
      var header = document.getElementById('main-header');
      if (header) header.style.setProperty('top', barHeight + 'px', 'important');
      lights.style.top = Math.max(0, barHeight - 2) + 'px';
    }
    syncTopOffset();
    window.addEventListener('resize', syncTopOffset);

    // 3. Hanging Desert-Christmas Ornaments (left & right sides)
    var ornamentsWrap = document.createElement('div');
    ornamentsWrap.id = 'xmas-ornaments';
    var ornaments = [
      { side: 'left', pos: '2%', len: 95, cls: 'orn-gold', delay: '0s' },
      { side: 'left', pos: '6.5%', len: 145, cls: 'orn-red', delay: '0.8s' },
      { side: 'right', pos: '2%', len: 110, cls: 'orn-red', delay: '0.4s' },
      { side: 'right', pos: '6%', len: 165, cls: 'orn-gold', delay: '1.2s' },
      { side: 'right', pos: '10%', len: 80, cls: 'orn-green', delay: '1.7s' }
    ];
    ornaments.forEach(function (o) {
      var el = document.createElement('div');
      el.className = 'xmas-ornament ' + o.cls;
      el.style[o.side] = o.pos;
      el.style.animationDelay = o.delay;
      el.innerHTML =
        '<div class="xmas-string" style="height:' + o.len + 'px"></div>' +
        '<div class="xmas-bauble"></div>';
      ornamentsWrap.appendChild(el);
    });
    document.body.appendChild(ornamentsWrap);

    // 4. Santa Hat Accent on Header Logo
    var logo = document.querySelector('.header-logo');
    if (logo && !logo.querySelector('.xmas-logo-hat')) {
      var hat = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      hat.setAttribute('viewBox', '0 0 64 64');
      hat.setAttribute('class', 'xmas-logo-hat');
      hat.setAttribute('aria-hidden', 'true');
      hat.innerHTML =
        '<path d="M12 42 C16 18, 36 10, 52 22 C44 24, 40 34, 44 42 Z" fill="#c91d2d"/>' +
        '<rect x="8" y="39" width="40" height="10" rx="5" fill="#f8fafc"/>' +
        '<circle cx="53" cy="23" r="6" fill="#f8fafc"/>';
      logo.appendChild(hat);
    }

    // 5. Enhance Hero Badge with Sahara Christmas Greeting (Home Page)
    var heroBadge = document.querySelector('.hero-badge');
    if (heroBadge) {
      heroBadge.classList.add('xmas-hero-badge');
      heroBadge.textContent = '🎄 Sahara Christmas & New Year — Erg Chegaga Dunes ✨';
    }

    // 6. Gentle Snowflakes + Golden Desert Stardust Canvas
    var canvas = document.createElement('canvas');
    canvas.id = 'xmas-snow-canvas';
    document.body.appendChild(canvas);

    var ctx = canvas.getContext('2d');
    if (!ctx) return;

    var w = (canvas.width = window.innerWidth);
    var h = (canvas.height = window.innerHeight);

    window.addEventListener('resize', function () {
      w = canvas.width = window.innerWidth;
      h = canvas.height = window.innerHeight;
    });

    var count = w < 768 ? 26 : 52;
    var particles = [];
    for (var p = 0; p < count; p++) {
      var isGold = p % 4 === 0; // Mix Sahara gold stardust with snow
      particles.push({
        x: Math.random() * w,
        y: Math.random() * h,
        r: isGold ? Math.random() * 2.2 + 1 : Math.random() * 2.6 + 1.2,
        vy: Math.random() * 0.9 + 0.45,
        vx: (Math.random() - 0.5) * 0.45,
        alpha: Math.random() * 0.55 + 0.3,
        gold: isGold
      });
    }

    function draw() {
      ctx.clearRect(0, 0, w, h);
      for (var i = 0; i < particles.length; i++) {
        var pt = particles[i];
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, pt.r, 0, Math.PI * 2);
        ctx.fillStyle = pt.gold
          ? 'rgba(244, 208, 111, ' + pt.alpha + ')'
          : 'rgba(255, 255, 255, ' + pt.alpha + ')';
        ctx.fill();

        pt.y += pt.vy;
        pt.x += pt.vx + Math.sin(pt.y * 0.015) * 0.25;

        if (pt.y > h + 6) {
          pt.y = -6;
          pt.x = Math.random() * w;
        }
        if (pt.x > w + 6) pt.x = -6;
        if (pt.x < -6) pt.x = w + 6;
      }
      requestAnimationFrame(draw);
    }
    requestAnimationFrame(draw);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initChristmasDesert);
  } else {
    initChristmasDesert();
  }
})();
