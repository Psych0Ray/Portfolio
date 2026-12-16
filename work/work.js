/* Project pages: the video player and the scaled product stages.

   PLAYER (.vp). Each project video sits at one fixed size inside the page grid, never pinned
   and never zoomed. It starts playing, muted, when half of it is on screen and pauses when it
   leaves, like a normal embedded clip. The viewer owns it from the first touch: once they
   pause, scrolling past it will not start it again. The bar gives play/pause, back and
   forward 10 seconds, a draggable seek bar with keyboard steps, the time, and full screen,
   which takes the whole player so the controls stay. Long walkthroughs carry chapters, which
   are buttons that jump to a moment and also show which part is playing. Only Relique's video
   has sound, with its own button. Under reduced motion nothing starts on its own.

   STAGE (.stage[data-w]). A product screen built at its own design width (a 1200px dashboard,
   say) is laid out at that width and scaled down to fit the column, so it keeps its real
   proportions on a laptop and still fits on a phone. Its height follows the scale. */
(function () {
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function fmt(s) {
    if (!isFinite(s) || s < 0) s = 0;
    s = Math.floor(s);
    var m = Math.floor(s / 60), r = s % 60;
    return m + ':' + (r < 10 ? '0' : '') + r;
  }

  function player(fig) {
    var v = fig.querySelector('video');
    var big = fig.querySelector('.vp-big');
    var playBtn = fig.querySelector('.vp-play');
    var back = fig.querySelector('.vp-back');
    var fwd = fig.querySelector('.vp-fwd');
    var cur = fig.querySelector('.vp-cur');
    var durEl = fig.querySelector('.vp-dur');
    var track = fig.querySelector('.vp-track');
    var fill = fig.querySelector('.vp-fill');
    var knob = fig.querySelector('.vp-knob');
    var full = fig.querySelector('.vp-full');
    var vol = fig.querySelector('.vp-vol');
    var chapters = [].slice.call(fig.querySelectorAll('.vp-ch button'));
    var dur = parseFloat(fig.getAttribute('data-dur')) || 0;
    /* a video with sound still starts muted when it plays on its own (browsers refuse sound
       without a gesture); pressing play or a chapter is that gesture, so the sound comes on
       then, unless the viewer has turned it off with the sound button */
    var audio = fig.hasAttribute('data-audio'), userMuted = false;
    var userPaused = false, dragging = false, raf = 0, idleT = 0;

    v.muted = true; v.defaultMuted = true; v.setAttribute('muted', '');

    function D() { return (v.duration && isFinite(v.duration)) ? v.duration : dur; }

    function paint() {
      var d = D(), t = v.currentTime || 0, p = d ? Math.min(1, t / d) : 0;
      fill.style.transform = 'scaleX(' + p + ')';
      knob.style.left = (p * 100) + '%';
      cur.textContent = fmt(t);
      durEl.textContent = ' / ' + fmt(d);
      track.setAttribute('aria-valuenow', Math.round(t));
      track.setAttribute('aria-valuetext', fmt(t) + ' of ' + fmt(d));
      if (chapters.length) {
        var on = 0;
        chapters.forEach(function (b, i) { if (t + 0.25 >= parseFloat(b.getAttribute('data-t'))) on = i; });
        chapters.forEach(function (b, i) {
          var cur = i === on;
          b.classList.toggle('on', cur);
          if (cur) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
        });
      }
    }
    function loop() { paint(); if (!v.paused) raf = requestAnimationFrame(loop); }

    function state() {
      var playing = !v.paused && !v.ended;
      fig.classList.toggle('playing', playing);
      playBtn.setAttribute('aria-label', playing ? 'Pause' : 'Play');
      big.setAttribute('aria-label', playing ? 'Pause' : 'Play video');
      cancelAnimationFrame(raf);
      if (playing) raf = requestAnimationFrame(loop); else paint();
    }

    function play() {
      if (v.preload === 'none') v.preload = 'auto';
      var p = v.play();
      if (p && p.catch) p.catch(function () { state(); });
    }
    function sound() { if (audio && !userMuted) v.muted = false; }
    function toggle() {
      if (v.paused || v.ended) { userPaused = false; sound(); play(); }
      else { userPaused = true; v.pause(); }
    }
    function volState() {
      fig.classList.toggle('muted', v.muted);
      if (vol) vol.setAttribute('aria-label', v.muted ? 'Turn sound on' : 'Turn sound off');
    }
    function seek(t) {
      var d = D();
      if (v.preload === 'none') v.preload = 'auto';
      v.currentTime = Math.max(0, Math.min(d ? d - 0.05 : t, t));
      paint();
    }

    v.addEventListener('play', state);
    v.addEventListener('pause', state);
    v.addEventListener('ended', state);
    v.addEventListener('loadedmetadata', function () { track.setAttribute('aria-valuemax', Math.round(D())); paint(); });
    v.addEventListener('seeked', paint);
    v.addEventListener('volumechange', volState);

    big.addEventListener('click', toggle);
    v.addEventListener('click', toggle);
    playBtn.addEventListener('click', toggle);
    back.addEventListener('click', function () { seek((v.currentTime || 0) - 10); });
    fwd.addEventListener('click', function () { seek((v.currentTime || 0) + 10); });
    if (vol) vol.addEventListener('click', function () {
      v.muted = !v.muted;
      userMuted = v.muted;
    });
    chapters.forEach(function (b) {
      b.addEventListener('click', function () {
        seek(parseFloat(b.getAttribute('data-t')));
        userPaused = false; sound(); play();
      });
    });

    /* seek bar: press anywhere on it and drag; the pointer is captured so a drag that
       leaves the bar keeps scrubbing */
    function at(e) {
      var r = track.getBoundingClientRect();
      return Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * D();
    }
    track.addEventListener('pointerdown', function (e) {
      if (e.button) return;
      dragging = true; fig.classList.add('scrub');
      track.setPointerCapture(e.pointerId);
      seek(at(e));
    });
    track.addEventListener('pointermove', function (e) { if (dragging) seek(at(e)); });
    function end() { dragging = false; fig.classList.remove('scrub'); }
    track.addEventListener('pointerup', end);
    track.addEventListener('pointercancel', end);
    track.addEventListener('keydown', function (e) {
      var k = e.key, t = v.currentTime || 0, step = D() > 120 ? 10 : 5;
      if (k === 'ArrowRight' || k === 'ArrowUp') seek(t + step);
      else if (k === 'ArrowLeft' || k === 'ArrowDown') seek(t - step);
      else if (k === 'Home') seek(0);
      else if (k === 'End') seek(D());
      else if (k === 'PageUp') seek(t + 30);
      else if (k === 'PageDown') seek(t - 30);
      else return;
      e.preventDefault();
    });
    /* space or k anywhere on the player toggles, f goes full screen, as on every video site */
    fig.addEventListener('keydown', function (e) {
      if (e.target.closest('button') && e.key === ' ') return;
      if (e.key === ' ' || e.key === 'k') { e.preventDefault(); toggle(); }
      else if (e.key === 'f') { e.preventDefault(); fullscreen(); }
    });

    /* full screen takes the whole player, so the bar, the seek bar and the exit button come
       along. While it plays and the pointer rests for 2.5s, the bar and cursor step aside;
       moving, tapping or a key brings them back. Esc still works. iPhones, which cannot put
       an element in full screen, get the system player instead. */
    function fsEl() { return document.fullscreenElement || document.webkitFullscreenElement; }
    function fullscreen() {
      if (fsEl()) { (document.exitFullscreen || document.webkitExitFullscreen).call(document); return; }
      if (fig.requestFullscreen) fig.requestFullscreen();
      else if (fig.webkitRequestFullscreen) fig.webkitRequestFullscreen();
      else if (v.webkitEnterFullscreen) v.webkitEnterFullscreen();
    }
    function wake() {
      fig.classList.remove('idle');
      clearTimeout(idleT);
      if (fig.classList.contains('fs') && !v.paused) {
        idleT = setTimeout(function () { if (!dragging) fig.classList.add('idle'); }, 2500);
      }
    }
    function fsChange() {
      var on = fsEl() === fig;
      fig.classList.toggle('fs', on);
      full.setAttribute('aria-label', on ? 'Exit full screen' : 'Full screen');
      wake();
    }
    full.addEventListener('click', fullscreen);
    document.addEventListener('fullscreenchange', fsChange);
    document.addEventListener('webkitfullscreenchange', fsChange);
    fig.addEventListener('pointermove', wake);
    fig.addEventListener('pointerdown', wake);
    fig.addEventListener('keydown', wake);
    v.addEventListener('play', wake);
    v.addEventListener('pause', wake);

    /* on screen: play, unless the viewer paused it or asked for less motion */
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) { if (!reduced && !userPaused && v.paused) play(); }
          else if (!v.paused) v.pause();
        });
      }, { threshold: 0.5 }).observe(v);
      /* fetch the first frames a little before it arrives, so it does not open on a spinner */
      var near = new IntersectionObserver(function (es) {
        if (es[0].isIntersecting) { if (v.preload === 'none') v.preload = 'metadata'; near.disconnect(); }
      }, { rootMargin: '600px 0px' });
      near.observe(v);
    }
    paint();
    volState();
  }

  [].forEach.call(document.querySelectorAll('.vp'), player);

  /* the nav wears the project's colours while the trailer is under it (work.css, INSIDE THE
     WORK): an observer watches a one-pixel line through the middle of the nav bar */
  /* a trailer can be split in two around the full-case-study bar, so every .deck counts */
  var decks = [].slice.call(document.querySelectorAll('.deck'));
  if (decks.length && 'IntersectionObserver' in window) {
    var io = null, under = [];
    var watch = function () {
      if (io) io.disconnect();
      under = [];
      var line = 52;   /* the nav bar's middle: 22px from the top, 66px tall (the phone button: 16 + 58) */
      io = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          var i = under.indexOf(e.target);
          if (e.isIntersecting && i < 0) under.push(e.target);
          if (!e.isIntersecting && i >= 0) under.splice(i, 1);
        });
        document.documentElement.classList.toggle('on-deck', under.length > 0);
      }, { rootMargin: '-' + line + 'px 0px -' + Math.max(0, window.innerHeight - line - 1) + 'px 0px' });
      decks.forEach(function (d) { io.observe(d); });
    };
    watch();
    var rt = 0;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(watch, 150); });
  }

  /* sideways strips of frames: each arrow moves one frame, and greys out at its end */
  [].forEach.call(document.querySelectorAll('[data-strip]'), function (w) {
    var s = w.querySelector('.strip');
    var prev = w.querySelector('[data-dir="-1"]'), next = w.querySelector('[data-dir="1"]');
    function step() {
      var a = s.children[0], b = s.children[1];
      return b ? b.offsetLeft - a.offsetLeft : s.clientWidth;
    }
    function sync() {
      prev.disabled = s.scrollLeft <= 2;
      next.disabled = s.scrollLeft >= s.scrollWidth - s.clientWidth - 2;
    }
    w.addEventListener('click', function (e) {
      var b = e.target.closest('[data-dir]');
      if (b) s.scrollBy({ left: step() * +b.getAttribute('data-dir'), behavior: reduced ? 'auto' : 'smooth' });
    });
    s.addEventListener('scroll', function () { cancelAnimationFrame(s._r); s._r = requestAnimationFrame(sync); }, { passive: true });
    window.addEventListener('resize', sync);
    sync();
  });

  /* slideshows of screens (work.css .t-slides): the arrows, a tab, the arrow keys or a swipe
     change the screen, which slides in from the side it is coming from. While on screen the
     show also moves on by itself every 7s (the playing tab's line fills; hover does not pause it) until
     the viewer takes over, after which it stays where they put it. */
  [].forEach.call(document.querySelectorAll('[data-slides]'), function (box) {
    var view = box.querySelector('.t-slides-view');
    var imgs = [].slice.call(view.querySelectorAll(':scope > img'));
    var tabs = [].slice.call(box.querySelectorAll('.t-slides-tabs button'));
    var n = tabs.length, at = 0;
    function show(i, byUser, dir) {
      var next = (i + n) % n;
      if (next === at) return;
      view.classList.toggle('back', (dir || (i > at ? 1 : -1)) < 0);
      imgs.forEach(function (im, k) {
        im.classList.toggle('out', k === at);
        im.classList.toggle('on', k === next);
      });
      at = next;
      tabs.forEach(function (t, k) { t.setAttribute('aria-pressed', k === at ? 'true' : 'false'); });
      if (byUser) box.classList.remove('auto');
    }
    tabs.forEach(function (t, i) { t.addEventListener('click', function () { show(i, true); }); });
    [].forEach.call(box.querySelectorAll('.t-slides-arrow'), function (b) {
      b.addEventListener('click', function () { var d = +b.getAttribute('data-dir'); show(at + d, true, d); });
    });
    box.addEventListener('keydown', function (e) {
      var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!d || !e.target.closest('button')) return;
      e.preventDefault(); show(at + d, true, d);
      if (e.target.closest('.t-slides-tabs')) tabs[at].focus();
    });
    box.addEventListener('animationend', function (e) {
      if (box.classList.contains('auto') && e.target.parentElement === tabs[at]) show(at + 1, false, 1);
    });
    var x0 = null;
    view.addEventListener('pointerdown', function (e) { if (!e.target.closest('button')) x0 = e.clientX; });
    view.addEventListener('pointerup', function (e) {
      if (x0 !== null && Math.abs(e.clientX - x0) > 40) { var d = e.clientX < x0 ? 1 : -1; show(at + d, true, d); }
      x0 = null;
    });
    if (!reduced && 'IntersectionObserver' in window) {
      box.classList.add('auto');
      new IntersectionObserver(function (es) { box.classList.toggle('live', es[0].isIntersecting); }, { threshold: 0.4 }).observe(view);
    }
  });

  /* scaled stages */
  var stages = [].slice.call(document.querySelectorAll('.stage[data-w]'));
  /* data-min: below this scale the screen stops shrinking and the stage pans sideways
     instead, so a dashboard stays readable and usable on a phone. data-focus (0 to 1) is
     where the pan starts, so the part the caption talks about is what shows first. */
  function fit(st) {
    var inner = st.firstElementChild, w = parseFloat(st.getAttribute('data-w'));
    var min = parseFloat(st.getAttribute('data-min')) || 0;
    /* in the zoom viewer a screen may grow past its design size */
    var s = Math.min(st.closest('.lb') ? 4 : 1, st.clientWidth / w), pan = s < min;
    if (pan) s = min;
    inner.style.width = w + 'px';
    inner.style.transform = 'scale(' + s + ')';
    st.classList.toggle('pan', pan);
    st.style.height = Math.ceil(inner.offsetHeight * s) + (pan ? 14 : 0) + 'px';
    st.style.setProperty('--s', s);
    if (pan && !st._panned) {
      st._panned = true;
      var f = parseFloat(st.getAttribute('data-focus')) || 0;
      st.scrollLeft = Math.max(0, (w * s - st.clientWidth) * f);
    }
    if (!pan) st._panned = false;
    /* a clipped edge alone does not say the screen goes on, so say it once, under it */
    if (pan && !st._hint) {
      st._hint = document.createElement('p');
      st._hint.className = 'pan-hint';
      st._hint.textContent = 'Swipe sideways to see the whole screen';
      st.after(st._hint);
    }
    if (st._hint) st._hint.hidden = !pan;
  }
  function fitAll() { stages.forEach(fit); }
  fitAll();
  if ('ResizeObserver' in window) {
    var ro = new ResizeObserver(function (es) {
      es.forEach(function (e) { fit(e.target.classList.contains('stage') ? e.target : e.target.parentElement); });
    });
    stages.forEach(function (st) { ro.observe(st); ro.observe(st.firstElementChild); });
  } else window.addEventListener('resize', fitAll);
  window.FIT_STAGES = fitAll;
})();

/* ── POP · scroll moments inside the decks ────────────────────────────
   Everything that follows the scroll is scrubbed to it, so it is always exactly where the
   reader is; only the counting numbers run once, on arrival.
   - big pictures rise and unmask as they come up the screen
   - a .t-band wipes open from its middle; its contents rise into it
   - facts count up to their value; a .t-drop's after number counts down from the before one
   - Canva's bar charts grow from their baseline
   - a request in a band (.cv-ask) types itself out as you scroll past it
   Off under reduced motion, where everything is simply there. */
(function pop() {
  if (typeof gsap === 'undefined' || typeof ScrollTrigger === 'undefined') return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var decks = document.querySelectorAll('.deck');
  if (!decks.length) return;
  var q = function (sel) { return [].slice.call(document.querySelectorAll(sel)); };

  // pictures: the shadow sits outside the box, so the unmask ends well past the edges
  q('.deck .t-inset > .t-media, .deck .t-sec > .t-media, .deck .t-feat > .t-media, .deck .t-pair > figure').forEach(function (el) {
    if (el.closest('.t-band')) return;
    gsap.fromTo(el, { y: 70, clipPath: 'inset(7% 5% 7% 5% round 20px)' },
      { y: 0, clipPath: 'inset(-15% -15% -15% -15% round 0px)', ease: 'none',
        scrollTrigger: { trigger: el, start: 'top 98%', end: 'top 55%', scrub: .6 } });
  });

  // the band: opens from a strip in the middle to the full width, then its contents settle
  q('.deck .t-band').forEach(function (band) {
    gsap.fromTo(band, { clipPath: 'inset(0% 46% 0% 46%)' },
      { clipPath: 'inset(0% 0% 0% 0%)', ease: 'power2.out',
        scrollTrigger: { trigger: band, start: 'top 92%', end: 'top 35%', scrub: .6 } });
    gsap.fromTo(band.children, { y: 90, opacity: 0 },
      { y: 0, opacity: 1, ease: 'power2.out',
        scrollTrigger: { trigger: band, start: 'top 70%', end: 'top 25%', scrub: .6 } });
  });

  // numbers: "30 cr+", "60%", "950+", "2,467". Anything with more digits after (24/7) stays as is
  function counter(b, from) {
    var m = b.textContent.trim().match(/^([\d,]*\d)(\D*)$/);
    if (!m) return;
    var to = parseInt(m[1].replace(/,/g, ''), 10), suffix = m[2], commas = m[1].indexOf(',') > -1;
    var fmt = function (n) { n = Math.round(n); return (commas ? n.toLocaleString('en-US') : String(n)) + suffix; };
    var o = { v: from == null ? 0 : from };
    b.style.fontVariantNumeric = 'tabular-nums';
    b.textContent = fmt(o.v);
    ScrollTrigger.create({ trigger: b, start: 'top 88%', once: true, onEnter: function () {
      gsap.to(o, { v: to, duration: 1.6, ease: 'expo.out', onUpdate: function () { b.textContent = fmt(o.v); } });
    } });
  }
  q('.deck .t-facts b').forEach(function (b) { counter(b); });
  q('.deck .t-drop').forEach(function (drop) {
    var bs = drop.querySelectorAll('b');
    if (bs.length < 2) return;
    var before = parseInt(bs[0].textContent.replace(/\D/g, ''), 10);
    counter(bs[bs.length - 1], before);
  });

  // Canva's bars grow from the baseline, one after another
  q('.deck .cv-bars').forEach(function (ol) {
    gsap.fromTo(ol.querySelectorAll('i'), { scaleY: 0 }, { scaleY: 1, ease: 'power2.out', stagger: .12,
      scrollTrigger: { trigger: ol, start: 'top 90%', end: 'top 45%', scrub: .6 } });
  });

  // the request types itself out: a transparent copy holds the box's size and is what is read aloud
  q('.deck .cv-hero .cv-ask').forEach(function (box) {
    var text = box.textContent;
    box.innerHTML = '';
    var ghost = document.createElement('span'); ghost.className = 'ghost'; ghost.textContent = text;
    var typed = document.createElement('span'); typed.className = 'typed'; typed.setAttribute('aria-hidden', 'true');
    box.appendChild(ghost); box.appendChild(typed);
    var o = { n: 0 };
    gsap.to(o, { n: text.length, ease: 'none', onUpdate: function () { typed.textContent = text.slice(0, Math.round(o.n)); },
      scrollTrigger: { trigger: box, start: 'top 85%', end: 'top 50%', scrub: .4 } });
  });
})();

/* ── REVEAL · the entrances every project page shares ───────────────
   The same choreography as Green Lane's, for the parts all the decks are built from: the title
   and its facts, each column of text (label, heading, paragraphs, one after another), rows,
   steps, cards, tables, slideshows and phones. Each rises a short way as it fades in, on the
   long expo ease, and the members of a group follow one another.

   Two rules keep it smooth:
   - every entrance is built when the page loads, so its first frame (lowered, clear) is already
     in place long before it is reached; the scroll only presses play. Building it on arrival
     shows the finished thing, snaps it back, then animates: a jerk.
   - a CSS transition on transform would chase every frame GSAP writes and stutter, so it is
     switched off while the entrance runs and handed back when it ends, along with the element's
     own transform (hover lifts keep working).
   Anything a page's own script or the scrubbed POP above already moves is left alone, and so is
   everything under reduced motion. */
(function reveal() {
  if (typeof gsap === 'undefined' || typeof ScrollTrigger === 'undefined') return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var deck = document.querySelector('.deck');
  if (!deck) return;
  var EASE = 'expo.out';
  var q = function (sel, root) { return [].slice.call((root || deck).querySelectorAll(sel)); };
  var done = [];
  function moved(el) {
    if (el.closest('[class*="gl-"], .t-band, .t-cover')) return true;
    for (var n = el; n && n !== deck; n = n.parentElement) if (done.indexOf(n) > -1 || gsap.getTweensOf(n).length) return true;
    // nor a box whose contents already move on their own (offsets would add up)
    return done.some(function (d) { return el.contains(d); });
  }
  function play(targets, trigger, vars, start) {
    targets = targets.filter(function (el) { return el && !moved(el); });
    if (!targets.length) return;
    targets.forEach(function (el) { done.push(el); el.style.transition = 'none'; });
    var v = { y: 32, opacity: 0, duration: 1.1, ease: EASE, stagger: .08,
      scrollTrigger: { trigger: trigger || targets[0], start: start || 'top 86%', once: true },
      onComplete: function () { targets.forEach(function (el) { el.style.transition = ''; }); },
      clearProps: 'transform,opacity' };
    for (var k in vars) v[k] = vars[k];
    gsap.from(targets, v);
  }
  var kids = function (el) { return [].slice.call(el.children); };

  // the title: the name, then its facts one by one
  q('.t-head').forEach(function (h) {
    play(q('h1', h), h, { y: 48, duration: 1.3 }, 'top 92%');
    play(q('.t-meta > div', h), h, { y: 20, delay: .15, stagger: .06 }, 'top 92%');
  });
  // the full case studies' summary under the title
  q('.cs-short').forEach(function (d) { play(kids(d), d, { y: 20, stagger: .06 }, 'top 92%'); });

  // the lead, then the facts beside it
  q('.t-lead').forEach(function (p) { play([p], p, { y: 36, duration: 1.2 }); });
  q('.t-facts').forEach(function (ul) { play(kids(ul), ul, { y: 28, stagger: .09 }); });

  // a column of text: label, heading, paragraphs, link, a little after one another
  q('.t-text').forEach(function (t) { play(kids(t), t, { y: 28 }); });

  // rows, steps and cards: the group deals itself out
  var GROUPS = '.t-rows, .cs-steps, .cs-marks, .cs-method, .cs-attrs, .cs-pairs, .cs-trio, .cs-personas, .cs-people, ' +
    '.cs-journey, .cs-journey-h, .u-track, .u-trace, .u-phones, .cs-phones, .cs-quotes, .cs-groups, .cs-two, .cv-cap, .cv-steps, .cs-formula, ' +
    '.cs-worked, .cs-story, .t-strip, .cs-links, .t-pair';
  q(GROUPS).forEach(function (g) {
    var n = g.children.length;
    play(kids(g), g, { y: 36, stagger: n > 6 ? .05 : .09 });
  });
  q('.cs-out').forEach(function (p) { play([p], p, { y: 24 }); });

  // tables: the rows fill in from the top
  q('.cs-table').forEach(function (t) { play(q('tr', t), t, { y: 16, duration: .9, stagger: .04 }, 'top 84%'); });

  // the before and after: the old number, the arrow across, then the new one
  q('.t-drop').forEach(function (d) {
    var c = kids(d);
    play([c[0]], d, { y: 30 });
    play([c[1]], d, { x: -30, y: 0, delay: .2 });
    play([c[2]], d, { y: 30, delay: .35 });
  });

  // big pieces: a slideshow, a journey map, a rebuilt screen, a figure that is not a picture
  q('.t-slides, .jm-wrap, .cv-hero, .t-obj').forEach(function (el) {
    play([el], el, { y: 70, scale: .97, duration: 1.3 }, 'top 90%');
  });
  // captions follow what they describe
  q('figcaption, .t-cap, .cv-replay').forEach(function (c) { play([c], c, { y: 14, duration: .9 }, 'top 92%'); });
})();

/* Pinned sections add scroll length above whatever follows them, so once everything is built the
   triggers are put in page order and measured again, and again once images and fonts are in. */
(function settle() {
  if (typeof ScrollTrigger === 'undefined') return;
  ScrollTrigger.sort();
  ScrollTrigger.refresh();
  window.addEventListener('load', function () { ScrollTrigger.sort(); ScrollTrigger.refresh(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { ScrollTrigger.refresh(); });
})();

/* The nav starts tucked away on project pages, which open on the cover edge to edge, so it never
   sits over the picture. It comes back the usual ways (any scroll up, lab.js navScroll), and also
   when the mouse goes to the top of the screen or the keyboard tabs into it, so it can always be
   reached even at the very top of the page. */
(function () {
  var wrap = document.querySelector('.navwrap'), burger = document.querySelector('.burger');
  if (!wrap || !document.querySelector('.deck')) return;
  wrap.classList.add('hid');
  if (burger) burger.classList.add('hid');
  function show() { wrap.classList.remove('hid'); if (burger) burger.classList.remove('hid'); }
  document.addEventListener('pointermove', function (e) {
    if (e.pointerType === 'mouse' && e.clientY < 90 && wrap.classList.contains('hid')) show();
  }, { passive: true });
  wrap.addEventListener('focusin', show);
})();

/* ── ZOOM · every product screen opens full screen ───────────────────
   Screenshots (ICCC, Canva's Orb steps), the phone screens (Green Lane) and dense diagrams
   (.cs-zoom) open in a dark full-screen viewer on a click or tap, fitted to the screen and
   scaled up if they are small; a click on the picture then shows it at full resolution (at
   most 3x the fitted size, for phones) to pan around, and another fits it again. A slideshow opens the screen it is showing.
   The rebuilt, working UIs (ULS phones and dashboard, Canva's editor: .stage) get a corner
   button instead, since a click inside them is a click on the UI. The UI itself moves into the
   viewer, still working, at a larger scale, and goes back when it closes.
   Closes with the X, Esc, a click on the dark space, or the browser's back button. */
(function zoom() {
  var deck = document.querySelector('.deck');
  if (!deck || !window.HTMLDialogElement) return;
  var touch = window.matchMedia('(hover: none)').matches;
  var X = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>';
  var EXPAND = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7"/></svg>';
  var lb = document.createElement('dialog');
  lb.className = 'lb';
  lb.setAttribute('aria-label', 'Full size view');
  lb.innerHTML = '<div class="lb-bar"><p class="lb-hint"></p>' +
    '<button type="button" class="lb-x" aria-label="Close">' + X + '</button></div>' +
    '<div class="lb-view" data-lenis-prevent><img alt=""><div class="lb-live"></div></div>';
  document.body.appendChild(lb);
  var view = lb.querySelector('.lb-view'), pic = view.querySelector('img'), live = view.querySelector('.lb-live');
  var hint = lb.querySelector('.lb-hint'), pushed = false, moved = null;

  /* the picture fits the space; small ones are scaled up to fill it (at most 2.5x) */
  function fitPic() {
    if (lb.classList.contains('zoomed') || !pic.naturalWidth) return;
    var cs = getComputedStyle(view);
    var aw = view.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    var ah = view.clientHeight - parseFloat(cs.paddingBottom) - parseFloat(cs.paddingTop);
    var k = Math.min(aw / pic.naturalWidth, ah / pic.naturalHeight, 2.5);
    pic.style.width = Math.round(pic.naturalWidth * k) + 'px';
    pic.style.height = Math.round(pic.naturalHeight * k) + 'px';
    /* already shown at full resolution: no zoom step to offer */
    lb.classList.toggle('fixed', k >= 0.98);
    if (!moved) hint.textContent = k >= 0.98 ? 'Shown at full size' : (touch ? 'Tap the screen to zoom in, tap again to fit' : 'Click the screen to zoom in, click again to fit');
  }
  /* a working UI: as large as the screen allows, and at least 1.5x its size on the page;
     taller than the screen, the viewer scrolls */
  function fitLive() {
    if (!moved) return;
    var cs = getComputedStyle(view);
    var aw = view.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    var ah = view.clientHeight - parseFloat(cs.paddingBottom) - parseFloat(cs.paddingTop);
    var w = Math.min(aw, Math.max(ah / moved.ratio, moved.w * 1.5));
    moved.el.style.width = Math.floor(w) + 'px';
    if (window.FIT_STAGES) window.FIT_STAGES();
  }

  function show() {
    lb.showModal();
    view.scrollTo(0, 0);
    if (window.LENIS) window.LENIS.stop();
    document.documentElement.classList.add('lb-open');
    history.pushState({ lb: 1 }, '');
    pushed = true;
  }
  function openPic(src, alt) {
    lb.classList.remove('zoomed', 'live', 'fixed');
    pic.style.width = pic.style.height = '';
    pic.alt = alt || '';
    pic.onload = fitPic;
    pic.src = src;
    hint.textContent = '';
    show();
    if (pic.complete) fitPic();
  }
  function openLive(dev, still) {
    var r = dev.getBoundingClientRect();
    var hold = document.createElement('div');
    hold.className = 'lb-hold';
    hold.style.height = r.height + 'px';
    dev.parentNode.insertBefore(hold, dev);
    moved = { el: dev, hold: hold, ratio: r.height / r.width, w: r.width, style: dev.getAttribute('style') };
    live.appendChild(dev);
    lb.classList.remove('zoomed', 'fixed');
    lb.classList.add('live');
    pic.removeAttribute('src');
    hint.textContent = still ? '' : 'This screen works: ' + (touch ? 'tap' : 'click') + ' around inside it';
    show();
    fitLive();
  }
  function closed() {
    if (moved) {
      var m = moved; moved = null;
      if (m.style === null) m.el.removeAttribute('style'); else m.el.setAttribute('style', m.style);
      m.hold.parentNode.replaceChild(m.el, m.hold);
      if (window.FIT_STAGES) window.FIT_STAGES();
    }
    if (window.LENIS) window.LENIS.start();
    document.documentElement.classList.remove('lb-open');
    if (pushed) { pushed = false; history.back(); }
  }
  lb.addEventListener('close', closed);
  lb.querySelector('.lb-x').addEventListener('click', function () { lb.close(); });
  lb.addEventListener('click', function (e) { if (e.target === lb || e.target === view || e.target === live) lb.close(); });
  pic.addEventListener('click', function (e) {
    if (lb.classList.contains('fixed')) return;
    var r = pic.getBoundingClientRect(), fx = (e.clientX - r.left) / r.width, fy = (e.clientY - r.top) / r.height;
    lb.classList.toggle('zoomed');
    if (lb.classList.contains('zoomed')) {
      /* full resolution, or 3x the fitted size on a small screen where full resolution would
         be far too much; the spot that was clicked stays under the pointer */
      var zw = Math.min(pic.naturalWidth, r.width * 3), zh = zw * pic.naturalHeight / pic.naturalWidth;
      pic.style.width = Math.round(zw) + 'px';
      pic.style.height = Math.round(zh) + 'px';
      view.scrollTo(fx * zw - view.clientWidth / 2, fy * zh - view.clientHeight / 2);
    } else { view.scrollTo(0, 0); fitPic(); }
  });
  window.addEventListener('resize', function () { if (lb.open) { fitPic(); fitLive(); } });
  window.addEventListener('popstate', function () { if (lb.open) { pushed = false; lb.close(); } });

  /* what opens: each target's box ("host") gets the cursor label, a corner button, and
     (for pictures) the click itself */
  var hosts = [];
  function host(el, open, whole) {
    var h = el.closest('.mac, .iph') || el;
    /* a bare picture cannot hold the button: it gets a box of its own */
    if (h.tagName === 'IMG') {
      var w = document.createElement('span');
      w.className = 'zwrap';
      h.parentNode.insertBefore(w, h);
      w.appendChild(h);
      h = w;
    }
    if (h._zoom) return;
    h._zoom = open;
    if (getComputedStyle(h).position === 'static') h.style.position = 'relative';
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'zm' + (whole ? '' : ' zm-on');
    b.setAttribute('aria-label', whole ? 'View this screen full size' : 'Open this working screen full size');
    b.innerHTML = EXPAND;
    b.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); open(); });
    h.appendChild(b);
    if (whole) {
      h.classList.add('zoomable');
      h.setAttribute('data-cursor', 'Zoom');
      if (window.cursorBind) window.cursorBind(h);
      var x0 = 0, y0 = 0;
      h.addEventListener('pointerdown', function (e) { x0 = e.clientX; y0 = e.clientY; });
      h.addEventListener('click', function (e) {
        if (e.target.closest('button, a:not(.cs-zoom a)')) return;
        if (Math.abs(e.clientX - x0) + Math.abs(e.clientY - y0) > 10) return;   // a swipe, not a tap
        e.preventDefault(); open();
      });
    }
    hosts.push(h);
  }
  /* screenshots and phone screens; a slideshow opens whichever screen is showing */
  [].forEach.call(deck.querySelectorAll('img.shot, .iph-screen > img, .cv-steps-view > img'), function (im) {
    if (im.closest('.stage')) return;
    var show = im.closest('.t-slides-view, .cv-steps-view');
    host(show || im, function () {
      var cur = show ? (show.querySelector(':scope > img.on') || im) : im;
      openPic(cur.src, cur.alt);   // the original, not the smaller copy the page is showing
    }, true);
  });
  /* dense diagrams that link to their full-size file */
  [].forEach.call(document.querySelectorAll('.cs-zoom a[href]'), function (a) {
    a.removeAttribute('target');
    var im = a.querySelector('img');
    host(a, function () { openPic(a.getAttribute('href'), im ? im.alt : ''); }, true);
  });
  /* the swim lane, drawn in code: it opens as it is, as large as the screen allows */
  [].forEach.call(deck.querySelectorAll('.cs-lanes'), function (f) {
    var v = f.querySelector('.cs-lanes-view');
    host(f, function () { openLive(v, true); }, true);
  });
  /* the working UIs; a screen marked data-still is a picture drawn in code, so a tap anywhere
     on it opens it, like a screenshot, and the viewer does not invite clicking around */
  [].forEach.call(deck.querySelectorAll('.stage[data-w]'), function (st) {
    var dev = st.closest('.mac, .iph') || st, still = st.hasAttribute('data-still');
    host(dev, function () { openLive(dev, still); }, still);
  });
})();
