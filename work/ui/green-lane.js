/* Green Lane: the page's own motion. Everything here is an entrance; the charts, cards and screens
   are complete in the HTML and simply appear as they are under reduced motion or without GSAP.
   The headings, text, lists and end cards rise in through the shared reveal in work.js.

   Every entrance is built when the page loads, so its starting state (a bar at zero, a card
   lowered and clear, a number at 0) is already in place long before it scrolls into view; the
   scroll only presses play. (Building them at the moment of arrival made each one show its
   finished state, snap back to the start, and then animate: the jerk.)

   - the cover plays its journey once on arrival: the train runs, the lane draws, the auto takes the
     last leg, the honest card arrives (green-lane-art.js, the same drawing as the home card)
   - the deck's icons (Lucide) are swapped in
   - survey bars grow out of their centre line; situation, funnel and theme bars grow from their start;
     their numbers count up
   - CLEAR and LANE: the cards rise one after another and each letter slides up into its card
   - the gate: a green line runs down the five checks, lighting each as it passes; then the card arrives
   - the synthesis lines draw from the insights to where they land
   - the trip: on a wide screen the row of phones is pinned and panned sideways by the scroll
   - the closing line rises word by word */
(function () {
  if (window.LUCIDE) LUCIDE(document, 1.75);

  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // the cover: one take, a beat after the page settles
  var cover = document.querySelector('.t-cover svg.gl');
  if (cover && window.GL_ART) {
    var trip = GL_ART.journey(cover, 3.4);
    if (trip) setTimeout(function () { trip.set(true); }, reduced ? 0 : 700);
  }

  if (reduced || typeof gsap === 'undefined' || typeof ScrollTrigger === 'undefined') return;

  var q = function (sel, root) { return [].slice.call((root || document).querySelectorAll(sel)); };
  var EASE = 'expo.out';
  // a timeline that waits, already showing its first frame, until its trigger comes up the screen
  function tl(trigger, start) {
    return gsap.timeline({ scrollTrigger: { trigger: trigger, start: start || 'top 82%', once: true } });
  }

  // a number counts up to what it says: "75%", "1,094", "₹620", "3.31" (one decimal place kept).
  // It shows 0 from the start, in a box held at the finished number's width, so nothing beside it
  // shifts while it counts.
  function count(el, dur) {
    if (!el) return null;
    var m = el.textContent.trim().match(/^(\D*)([\d,]*\d(?:\.\d+)?)(\D*)$/);
    if (!m) return null;
    var raw = m[2], to = parseFloat(raw.replace(/,/g, '')), dec = (raw.split('.')[1] || '').length;
    var commas = raw.indexOf(',') > -1, o = { v: 0 };
    var fmt = function (n) {
      var s = dec ? n.toFixed(dec) : String(Math.round(n));
      return m[1] + (commas ? Number(s).toLocaleString('en-US') : s) + m[3];
    };
    el.style.fontVariantNumeric = 'tabular-nums';
    if (getComputedStyle(el).display === 'inline') el.style.display = 'inline-block';
    el.style.minWidth = el.getBoundingClientRect().width + 'px';
    el.textContent = fmt(0);
    return gsap.to(o, { v: to, duration: dur || 1.4, ease: EASE,
      onUpdate: function () { el.textContent = fmt(o.v); },
      onComplete: function () { el.textContent = fmt(to); el.style.minWidth = ''; } });
  }
  function addCount(t, el, at, dur) { var c = count(el, dur); if (c) t.add(c, at); }

  // the interview quote rises in, then who said it
  q('.gl-quote').forEach(function (f) {
    tl(f).from(f.children, { y: 36, opacity: 0, duration: 1.2, ease: EASE, stagger: .12 });
  });

  // survey: both sides grow away from the centre line, row by row; numbers count
  q('.gl-div').forEach(function (ol) {
    var t = tl(ol, 'top 78%');
    q('li', ol).forEach(function (li, i) {
      var d = i * .09;
      t.fromTo(q('i', li), { scaleX: 0 }, { scaleX: 1, duration: 1.1, ease: EASE }, d);
      t.from(q('b, .m', li), { opacity: 0, duration: .5 }, d + .3);
      q('b, .m', li).forEach(function (b) { addCount(t, b, d + .1); });
    });
  });

  // bars from their start: situations, shares
  q('.gl-hbar').forEach(function (ol) {
    var t = tl(ol, 'top 78%');
    q('li', ol).forEach(function (li, i) {
      var d = i * .1;
      t.fromTo(q('.bar i', li), { scaleX: 0 }, { scaleX: 1, duration: 1.2, ease: EASE }, d);
      t.from(q('.ic-ring', li), { scale: .4, opacity: 0, duration: .8, ease: 'back.out(2)' }, d);
      var b = li.querySelector('.bar b');
      if (b) { t.from(b, { opacity: 0, x: -14, duration: .6 }, d + .3); addCount(t, b, d); }
    });
  });

  // the analysis narrowing: each bar, then its count
  q('.gl-funnel').forEach(function (ol) {
    var t = tl(ol, 'top 78%');
    q('li', ol).forEach(function (li, i) {
      var d = i * .14;
      t.fromTo(q('i', li), { scaleX: 0 }, { scaleX: 1, duration: 1.2, ease: EASE }, d);
      t.from(q('div', li), { opacity: 0, y: 10, duration: .6 }, d + .2);
      addCount(t, li.querySelector('b'), d);
    });
  });

  // themes: how many of the 53, row by row
  q('.gl-themes > li').forEach(function (li) {
    var t = tl(li, 'top 88%');
    t.fromTo(q('.bar i', li), { scaleX: 0 }, { scaleX: 1, duration: 1.3, ease: EASE }, 0);
    t.from(q('.n, h3, p', li), { opacity: 0, y: 14, duration: .8, ease: EASE, stagger: .05 }, 0);
    var b = li.querySelector('b');
    if (b && b.firstChild && b.firstChild.nodeType === 3) {
      var txt = b.firstChild, to = parseInt(txt.textContent, 10), o = { v: 0 };
      if (!isNaN(to)) {
        txt.textContent = '0';
        t.to(o, { v: to, duration: 1.3, ease: EASE, onUpdate: function () { txt.textContent = Math.round(o.v); } }, 0);
      }
    }
  });

  // a question's answers: the parts of the bar open from the left, one after another
  q('.gl-stack ol').forEach(function (ol) {
    var t = tl(ol, 'top 88%');
    t.fromTo(q('i', ol), { clipPath: 'inset(0% 100% 0% 0% round 8px)' },
      { clipPath: 'inset(0% 0% 0% 0% round 8px)', duration: .9, ease: EASE, stagger: .12 }, 0);
    t.from(q('span', ol), { opacity: 0, duration: .6, stagger: .12 }, .4);
  });

  // big numbers
  q('.gl-stats').forEach(function (ol) {
    var t = tl(ol);
    q('li', ol).forEach(function (li, i) {
      t.from(li, { y: 24, opacity: 0, duration: 1, ease: EASE }, i * .1);
      addCount(t, li.querySelector('b'), i * .1);
    });
  });

  // one dot per switch: the green ones, then the orange ones nothing could fix
  q('.gl-dots').forEach(function (ol) {
    tl(ol, 'top 85%').from(q('li', ol), { scale: 0, duration: .5, ease: 'back.out(2.2)', stagger: .035 });
  });

  // CLEAR + LANE: the cards rise in turn, each letter slides up into its card
  q('.gl-layer').forEach(function (layer) {
    var t = tl(layer, 'top 80%');
    t.from(layer.querySelector('header'), { y: 30, opacity: 0, duration: 1, ease: EASE }, 0);
    q('.gl-l', layer).forEach(function (c, i) {
      var d = .1 + i * .09;
      t.from(c, { y: 60, opacity: 0, duration: 1.1, ease: EASE }, d);
      t.from(c.querySelector('.lt span'), { yPercent: 105, duration: 1.1, ease: EASE }, d + .15);
      t.from(q(':scope > svg, :scope > i', c), { rotate: -40, scale: .5, opacity: 0, duration: .8, ease: 'back.out(2)' }, d + .3);
    });
  });
  q('.gl-bridge').forEach(function (b) {
    tl(b, 'top 88%').from(b, { opacity: 0, scaleX: .6, duration: 1, ease: EASE });
  });

  // the gate: the line runs down the checks with the scroll and lights each one it reaches
  q('.gl-gate').forEach(function (ol) {
    var spine = document.createElement('span');
    spine.className = 'spine';
    spine.setAttribute('aria-hidden', 'true');
    ol.insertBefore(spine, ol.firstChild);
    gsap.fromTo(spine, { scaleY: 0 }, { scaleY: 1, ease: 'none',
      scrollTrigger: { trigger: ol, start: 'top 68%', end: 'bottom 62%', scrub: .5 } });
    q('li', ol).forEach(function (li) {
      ScrollTrigger.create({ trigger: li, start: 'center 64%', toggleClass: { targets: li, className: 'lit' } });
      tl(li, 'top 80%').from(q('.q, .a', li), { x: -18, opacity: 0, duration: .9, ease: EASE, stagger: .12 });
    });
  });
  q('.gl-gate-out').forEach(function (out) {
    var t = tl(out, 'top 85%'), card = out.querySelector('.gl-card');
    if (card) {
      t.from(card, { y: 70, scale: .92, opacity: 0, duration: 1.3, ease: EASE }, 0);
      t.from(q('.t, .h, .s, .save, li, .why', card), { y: 14, opacity: 0, duration: .8, ease: EASE, stagger: .07 }, .35);
    }
    t.from(q(':scope > :not(.gl-card)', out), { opacity: 0, y: 16, duration: .8, ease: EASE, stagger: .1 }, .5);
  });

  // synthesis: the lines draw across from the insights, then the conditions land
  q('.gl-syn').forEach(function (box) {
    var svg = box.querySelector('svg');
    if (svg) gsap.fromTo(svg, { clipPath: 'inset(0% 100% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', ease: 'none',
      scrollTrigger: { trigger: box, start: 'top 72%', end: 'center 45%', scrub: .6 } });
    var t = tl(box, 'top 78%');
    t.from(q('.gl-syn-g li', box), { opacity: 0, x: -16, duration: .7, ease: EASE, stagger: .04 }, 0);
    t.from(q('.gl-syn-t', box), { opacity: 0, x: 30, duration: 1, ease: EASE, stagger: .1 }, .35);
  });

  // concepts: the grid fills in, left to right and top to bottom
  q('.gl-heat').forEach(function (h) {
    tl(h, 'top 78%').from(q('td.s', h), { scale: .3, opacity: 0, duration: .6, ease: 'back.out(1.8)', stagger: { each: .012, from: 'start' } });
  });

  // cards and panels that hold lists
  q('.gl-rq, .gl-guides').forEach(function (g) {
    tl(g, 'top 84%').from(q(':scope > *', g), { y: 40, opacity: 0, duration: 1, ease: EASE, stagger: .08 });
  });
  q('.gl-own').forEach(function (o) {
    tl(o, 'top 80%').from(q('li i', o), { scale: 0, duration: .5, ease: 'back.out(2.5)', stagger: .03 }, .3);
  });

  // screens in pairs (the full page): the phones rise one after the other, tilted back a touch
  q('.gl-pair').forEach(function (p) {
    tl(p, 'top 80%').from(q('.iph', p), { y: 90, rotate: function (i) { return i ? 3 : -3; }, opacity: 0, duration: 1.3, ease: EASE, stagger: .14 });
  });

  // the closing line, word by word
  q('.gl-close p').forEach(function (p) {
    var words = [];
    (function split(node) {
      [].slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (w) {
            if (!w) return;
            if (/^\s+$/.test(w)) { frag.appendChild(document.createTextNode(w)); return; }
            var s = document.createElement('span'); s.className = 'w'; s.textContent = w; frag.appendChild(s); words.push(s);
          });
          node.replaceChild(frag, n);
        } else if (n.nodeType === 1) split(n);
      });
    })(p);
    tl(p, 'top 85%').from(words, { yPercent: 60, opacity: 0, duration: 1.1, ease: EASE, stagger: .06 });
  });

  // the trip: on a wide screen the row is pinned and the scroll pans it; each screen lifts as it comes in
  var mm = gsap.matchMedia();
  mm.add('(min-width: 901px)', function () {
    q('[data-gl-pan]').forEach(function (pan) {
      var track = pan.querySelector('.gl-pan-track');
      pan.classList.add('pinned');
      var sec = pan.closest('.t-sec'); if (sec) sec.classList.add('gl-pinned');
      pan.scrollLeft = 0;
      function dist() {
        var pad = parseFloat(getComputedStyle(pan).paddingLeft) || 0;
        return Math.max(0, track.scrollWidth - (pan.clientWidth - pad * 2));
      }
      var tween = gsap.to(track, { x: function () { return -dist(); }, ease: 'none',
        scrollTrigger: { trigger: pan, start: 'center center', end: function () { return '+=' + dist(); },
          pin: true, scrub: .8, invalidateOnRefresh: true } });
      q('.gl-pan-track > li', pan).forEach(function (li, i) {
        if (i === 0) return;
        gsap.fromTo(li, { y: 50, opacity: .2 }, { y: 0, opacity: 1, ease: 'none',
          scrollTrigger: { trigger: li, containerAnimation: tween, start: 'left 96%', end: 'left 62%', scrub: true } });
      });
      tl(pan, 'top 85%').from(q('.gl-pan-track > li:first-child', pan), { y: 60, opacity: 0, duration: 1.2, ease: EASE });
    });
    return function () {
      q('[data-gl-pan]').forEach(function (pan) {
        pan.classList.remove('pinned');
        var sec = pan.closest('.t-sec'); if (sec) sec.classList.remove('gl-pinned');
        gsap.set(pan.querySelector('.gl-pan-track'), { clearProps: 'transform' });
      });
    };
  });
  mm.add('(max-width: 900px)', function () {
    q('.gl-pan-track > li').forEach(function (li) {
      tl(li, 'top 90%').from(li, { y: 40, opacity: 0, duration: 1, ease: EASE });
    });
  });
})();
