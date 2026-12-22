/* ULS: the interactive parts of the rebuilt screens.

   Foreman console: the three tabs switch, attendance and payments can be marked and the
   counts follow, and the whole console switches between English and Hindi, because the
   deck designs it in both (Hindi first, for foremen on site). Every string below is the
   deck's own, from the English frames 2265:5100/5462/5323 and the Hindi frames
   2265:4758/4605/4929. Names and trades stay in English in both, as they do in the deck.

   Contractor dashboard: Ramesh Kumar's row opens and closes, and Hire Now hires him. */
(function () {
  var root = document.getElementById('uf');
  var U = 'ui/uls/';

  var T = {
    en: { title: 'Foreman Console', sub: 'Site Management', sync: 'Synced 2 min ago',
      present: 'Present', pending: 'Pending', absent: 'Absent', tabs: ['Attendance', 'Assign Work', 'Payments'],
      markH: 'Mark Attendance', ok: 'Present', no: 'Marked Absent', yes: 'Mark Present', nah: 'Mark Absent',
      totalK: 'Total Pending Today', waiting: function (n) { return n + ' workers awaiting payment'; },
      payH: 'Today’s Payments', due: 'Pending', paid: 'Paid', markPaid: 'Mark as Paid', remind: 'Send Reminder',
      payAll: 'Process All Pending Payments', areasH: 'Work Areas', newTask: '+ New Task',
      assigned: function (n) { return n + ' workers assigned'; }, ongoing: 'ongoing', waitChip: 'pending',
      view: 'View Details', assign: 'Assign Workers', need: 'Need more workers?', request: 'Request Workers from Naka',
      nav: ['Dashboard', 'Schedule', 'Workers'],
      w: { kick: 'Today’s work', state: 'Assigned', day: 'Day 4 of 7', report: 'Report', wage: 'Wage', per: '/day',
        details: 'View job details', route: 'View route', arrive: 'Mark arrival', disp: 'Dispatch: in transit', eta: 'ETA',
        naka: 'Nearby naka', map: 'View map', stats: ['Workers', 'Jobs open', 'Avg wage'], tabs: ['Home', 'Map', 'Alerts', 'Profile'] } },
    hi: { title: 'फोरमैन कंसोल', sub: 'साइट प्रबंधन', sync: 'सिंक किया 2 min ago',
      present: 'उपस्थित', pending: 'बकाया', absent: 'अनुपस्थित', tabs: ['उपस्थिति', 'कार्य सौंपें', 'भुगतान'],
      markH: 'उपस्थिति दर्ज करें', ok: 'उपस्थित', no: 'अनुपस्थित चिन्हित', yes: 'उपस्थित करें', nah: 'अनुपस्थित करें',
      totalK: 'आज का कुल बकाया', waiting: function (n) { return n + ' मज़दूर भुगतान की प्रतीक्षा में'; },
      payH: 'आज के भुगतान', due: 'बकाया', paid: 'भुगतान हो गया', markPaid: 'भुगतान किया चिन्हित करें', remind: 'रिमाइंडर भेजें',
      payAll: 'सभी बकाया भुगतान करें', areasH: 'कार्य क्षेत्र', newTask: '+ नया कार्य',
      assigned: function (n) { return n + ' मज़दूर नियुक्त'; }, ongoing: 'चल रहा है', waitChip: 'बकाया',
      view: 'विवरण देखें', assign: 'मज़दूर सौंपें', need: 'और मज़दूर चाहिए?', request: 'नाके से मज़दूर मंगाएं',
      nav: ['डैशबोर्ड', 'शेड्यूल', 'मज़दूर'],
      w: { kick: 'आज का काम', state: 'सौंपा गया', day: 'दिन 4 / 7', report: 'रिपोर्ट', wage: 'मज़दूरी', per: '/दिन',
        details: 'काम का विवरण देखें', route: 'रास्ता देखें', arrive: 'पहुँच दर्ज करें', disp: 'गाड़ी: रास्ते में', eta: 'पहुँच',
        naka: 'पास का नाका', map: 'नक्शा देखें', stats: ['मज़दूर', 'खुले काम', 'औसत मज़दूरी'], tabs: ['होम', 'नक्शा', 'सूचनाएँ', 'प्रोफ़ाइल'] } }
  };

  /* the iPhone status bar, the same one the full case study's screens carry (styles: .up-sb in uls.css) */
  var SB = '<div class="up-sb" aria-hidden="true"><span>9:41</span><i></i><span class="r"></span></div>';
  function ic(name, size) { return '<i data-lucide="' + name + '" class="i' + size + '"></i>'; }

  /* worker app, home screen: the same markup as the full case study's "Today" screen, in either language */
  var wroot = document.getElementById('uw');
  function worker() {
    if (!wroot) return;
    var w = T[lang].w;
    wroot.setAttribute('lang', lang === 'hi' ? 'hi' : 'en');
    wroot.innerHTML = SB +
      '<div class="up-body"><div class="up-hd"><div><p class="up-k">' + w.kick + '</p><h4 class="up-t">Ramesh Kumar</h4></div><span class="up-av">RK</span></div>' +
      '<div class="up-card"><div class="up-row"><span class="up-st g">' + w.state + '</span><span class="up-k">' + w.day + '</span></div>' +
        '<h5 class="up-site">Sunrise Apartments</h5><p class="up-s">Andheri East, Mumbai</p>' +
        '<div class="up-tiles"><div><span class="k">' + ic('clock', 14) + w.report + '</span><b>7:00 AM</b></div>' +
          '<div><span class="k">' + ic('indian-rupee', 14) + w.wage + '</span><b>' + rs(750) + ' <small>' + w.per + '</small></b></div></div>' +
        '<div class="up-li">' + w.details + ic('chevron-right', 18) + '</div><div class="up-li">' + w.route + ic('navigation', 18) + '</div>' +
        '<div class="up-btn y">' + ic('map-pin', 20) + w.arrive + '</div></div>' +
      '<div class="up-card up-line"><span class="up-tile">' + ic('truck', 22) + '</span><div><b>' + w.disp + '</b><small>' + w.eta + ' 7:00 AM &middot; MH-02-AB-4521</small></div>' + ic('chevron-right', 18) + '</div>' +
      '<div class="up-card"><div class="up-row"><span class="up-h">' + w.naka + '</span><span class="up-link">' + w.map + '</span></div>' +
        '<div class="up-stats"><div><b>47</b><small>' + w.stats[0] + '</small></div><div><b>12</b><small>' + w.stats[1] + '</small></div><div><b class="y">' + rs(680) + '</b><small>' + w.stats[2] + '</small></div></div></div></div>' +
      '<nav class="up-tab"><span class="on">' + ic('house', 24) + w.tabs[0] + '</span><span>' + ic('map-pin', 24) + w.tabs[1] + '</span>' +
        '<span><b class="bd">2</b>' + ic('bell', 24) + w.tabs[2] + '</span><span>' + ic('user', 24) + w.tabs[3] + '</span></nav>';
    if (window.LUCIDE) window.LUCIDE(wroot, 1.9);
  }

  var crew = [
    { n: 'Ramesh Kumar', job: 'Mason', wage: 750, s: 'present', at: '07:30 AM', img: 'av-ramesh.jpg' },
    { n: 'Prakash Sharma', job: 'Plumber', wage: 680, s: 'pending', img: 'av-ramesh.jpg' },
    { n: 'Sunita Devi', job: 'Helper', wage: 500, s: 'present', at: '07:45 AM', img: 'av-sunita.jpg' },
    { n: 'Vijay Singh', job: 'Carpenter', wage: 700, s: 'absent', img: 'av-vijay.jpg' },
    { n: 'Amit Patel', job: 'Electrician', wage: 800, s: 'present', at: '07:20 AM', img: 'av-amit.jpg' }
  ];
  var pay = [
    { n: 'Ramesh Kumar', amt: 750, paid: false },
    { n: 'Sunita Devi', amt: 500, paid: false },
    { n: 'Amit Patel', amt: 800, paid: true }
  ];
  var areas = [
    { n: 'Floor 1 - Masonry', c: 3, on: true },
    { n: 'Floor 2 - Electrical', c: 2, on: true },
    { n: 'Floor 3 - Plumbing', c: 1, on: false }
  ];
  var lang = 'en', tab = 0, fresh = null;

  /* every icon is Lucide (work/ui/lucide.js), the same set as the contractor dashboard and the worker app */
  var ICON = { 'f-check.svg': 'circle-check', 'f-clock.svg': 'clock', 'f-users-sm.svg': 'users', 'f-users-lg.svg': 'users',
    'f-attend-on.svg': 'user-check', 'f-attend-off.svg': 'user-check', 'f-assign-on.svg': 'clipboard-list', 'f-assign.svg': 'clipboard-list',
    'f-pay-on.svg': 'indian-rupee', 'f-pay.svg': 'indian-rupee', 'f-refresh.svg': 'refresh-cw', 'f-pin.svg': 'map-pin', 'f-down.svg': 'chevron-down',
    'fn-dash.svg': 'layout-dashboard', 'fn-schedule.svg': 'calendar', 'fn-workers.svg': 'users' };
  function img(f, w, cls) {
    var px = Math.round(w);
    return '<i data-lucide="' + ICON[f] + '" class="ico' + (cls ? ' ' + cls : '') + '" style="width:' + px + 'px;height:' + px + 'px"></i>';
  }
  function rs(n) { return '₹' + n.toLocaleString('en-IN'); }
  function now() {
    var d = new Date(), h = d.getHours(), m = d.getMinutes(), ap = h < 12 ? 'AM' : 'PM';
    h = h % 12 || 12;
    return (h < 10 ? '0' : '') + h + ':' + (m < 10 ? '0' : '') + m + ' ' + ap;
  }

  function counts() {
    var c = { present: 0, pending: 0, absent: 0 };
    crew.forEach(function (w) { c[w.s]++; });
    return c;
  }

  function attendance(t) {
    return '<div class="uf-h"><h4>' + t.markH + '</h4><span>7 Apr</span></div><div class="uf-list">' +
      crew.map(function (w, i) {
        var state;
        if (w.s === 'present') state = '<button type="button" class="uf-ok" data-undo="' + i + '"' + (w.undo ? '' : ' disabled') + '><span>' +
          img('f-check.svg', 17.5) + t.ok + '</span><time>' + w.at + '</time></button>';
        else if (w.s === 'absent') state = '<button type="button" class="uf-no" data-undo="' + i + '"' + (w.undo ? '' : ' disabled') + '>' + t.no + '</button>';
        else state = '<div class="uf-pair"><button type="button" class="yes" data-mark="' + i + '">' + t.yes +
          '</button><button type="button" class="nah" data-miss="' + i + '">' + t.nah + '</button></div>';
        return '<div class="uf-w' + (fresh === i ? ' uf-enter' : '') + '"><div class="uf-who"><img src="' + U + w.img + '" alt="" width="42" height="42">' +
          '<div class="n">' + w.n + '<small>' + w.job + ' • ' + rs(w.wage) + '/day</small></div></div>' + state + '</div>';
      }).join('') + '</div>';
  }

  function payments(t) {
    var due = pay.filter(function (p) { return !p.paid; });
    var total = due.reduce(function (s, p) { return s + p.amt; }, 0);
    return '<div class="uf-total"><small>' + t.totalK + '</small><b>' + rs(total) + '</b><small>' + t.waiting(due.length) + '</small></div>' +
      '<div class="uf-h"><h4 class="lg">' + t.payH + '</h4></div><div class="uf-list">' +
      pay.map(function (p, i) {
        var tag = p.paid ? '<span class="uf-tag paid">' + img('f-check.svg', 17.5) + t.paid + '</span>'
                         : '<span class="uf-tag due">' + img('f-clock.svg', 17.5) + t.due + '</span>';
        var btns = p.paid ? '' : '<div class="uf-pair"><button type="button" class="paidbtn" data-pay="' + i + '">' + t.markPaid +
          '</button><button type="button" class="nah">' + t.remind + '</button></div>';
        return '<div class="uf-pay' + (fresh === 'p' + i ? ' uf-enter' : '') + '"><div class="top"><div class="n">' + p.n + '<b>' + rs(p.amt) + '</b></div>' + tag + '</div>' + btns + '</div>';
      }).join('') + '</div>' +
      '<button type="button" class="uf-big" data-payall' + (due.length ? '' : ' disabled') + '>' + t.payAll + '</button>';
  }

  function assign(t) {
    return '<div class="uf-h"><h4 class="lg">' + t.areasH + '</h4><button type="button" class="new">' + t.newTask + '</button></div>' +
      '<div class="uf-list">' + areas.map(function (a) {
        return '<div class="uf-area"><div class="top"><div class="n">' + a.n + '<small>' + img('f-users-sm.svg', 14) + t.assigned(a.c) + '</small></div>' +
          '<span class="uf-chip ' + (a.on ? 'on">' + t.ongoing : 'wait">' + t.waitChip) + '</span></div>' +
          '<div class="uf-pair"><button type="button" class="v">' + t.view + '</button><button type="button" class="a">' + t.assign + '</button></div></div>';
      }).join('') +
      '<div class="uf-more">' + img('f-users-lg.svg', 42) + '<p>' + t.need + '</p><button type="button">' + t.request + '</button></div></div>';
  }

  function render(bump) {
    var t = T[lang], c = counts();
    var icons = [['f-attend-on.svg', 'f-attend-off.svg'], ['f-assign-on.svg', 'f-assign.svg'], ['f-pay-on.svg', 'f-pay.svg']];
    root.setAttribute('lang', lang === 'hi' ? 'hi' : 'en');
    root.innerHTML = SB +
      '<div class="uf-head"><div class="uf-row"><div><div class="uf-title">' + t.title + '</div><div class="uf-sub">' + t.sub + '</div></div>' +
        '<div class="uf-tools"><span class="rf">' + img('f-refresh.svg', 17.5) + '</span><span class="me">FK</span></div></div>' +
        '<div class="uf-site">' + img('f-pin.svg', 17.5) + '<div class="t">Residential Complex - Phase 2<small>Andheri West, Mumbai</small></div>' + img('f-down.svg', 17.5) + '</div>' +
        '<div class="uf-sync">' + t.sync + '</div></div>' +
      '<div class="uf-body" data-lenis-prevent>' +
        '<div class="uf-stats"><div><b class="g' + (bump === 'present' ? ' bump' : '') + '">' + c.present + '</b><small>' + t.present + '</small></div>' +
          '<div><b class="y' + (bump ? ' bump' : '') + '">' + c.pending + '</b><small>' + t.pending + '</small></div>' +
          '<div><b class="r' + (bump === 'absent' ? ' bump' : '') + '">' + c.absent + '</b><small>' + t.absent + '</small></div></div>' +
        '<div class="uf-tabs" role="tablist">' + t.tabs.map(function (n, i) {
          return '<button type="button" role="tab" aria-selected="' + (i === tab) + '" data-tab="' + i + '"' + (i === tab ? ' class="on"' : '') + '>' +
            img(icons[i][0], 17.5) + n + '</button>';   /* one icon; it takes the tab's colour */
        }).join('') + '</div>' +
        (tab === 0 ? attendance(t) : tab === 1 ? assign(t) : payments(t)) +
      '</div>' +
      '<div class="uf-nav"><span class="on">' + img('fn-dash.svg', 21) + t.nav[0] + '</span><span>' + img('fn-schedule.svg', 21) + t.nav[1] +
        '</span><span>' + img('fn-workers.svg', 21) + t.nav[2] + '</span></div>';
    if (window.LUCIDE) window.LUCIDE(root, 1.75);
    fresh = null;
    if (bump) setTimeout(function () { [].forEach.call(root.querySelectorAll('.bump'), function (b) { b.classList.remove('bump'); }); }, 220);
  }

  if (root) {
    var body = function () { return root.querySelector('.uf-body'); };
    root.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      var keep = body() ? body().scrollTop : 0, bump = null;
      if (b.hasAttribute('data-tab')) { tab = +b.getAttribute('data-tab'); keep = 0; }
      else if (b.hasAttribute('data-mark')) { var w = crew[+b.getAttribute('data-mark')]; w.s = 'present'; w.at = now(); w.undo = true; fresh = +b.getAttribute('data-mark'); bump = 'present'; }
      else if (b.hasAttribute('data-miss')) { var x = crew[+b.getAttribute('data-miss')]; x.s = 'absent'; x.undo = true; fresh = +b.getAttribute('data-miss'); bump = 'absent'; }
      else if (b.hasAttribute('data-undo')) { var u = crew[+b.getAttribute('data-undo')]; if (!u.undo) return; u.s = 'pending'; u.undo = false; fresh = +b.getAttribute('data-undo'); bump = 'pending'; }
      else if (b.hasAttribute('data-pay')) { pay[+b.getAttribute('data-pay')].paid = true; fresh = 'p' + b.getAttribute('data-pay'); }
      else if (b.hasAttribute('data-payall')) { pay.forEach(function (p) { p.paid = true; }); }
      else return;
      render(bump);
      if (body()) body().scrollTop = keep;
      var f = root.querySelector('[data-tab="' + tab + '"]');
      if (b.hasAttribute('data-tab') && f) f.focus();
    });
    render();
    worker();

    [].forEach.call(document.querySelectorAll('.u-lang:not([data-for]) button'), function (b, i, all) {
      b.addEventListener('click', function () {
        lang = b.getAttribute('data-lang');
        [].forEach.call(all, function (o) { o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); });
        var keep = body().scrollTop; render(); body().scrollTop = keep; worker();
      });
    });
  }

  /* contractor dashboard */
  var dash = document.querySelector('.ud');
  if (dash) {
    dash.addEventListener('click', function (e) {
      var head = e.target.closest('.ud-wh[aria-expanded]');
      if (head) {
        var row = head.parentNode, open = !row.classList.contains('open');
        row.classList.toggle('open', open);
        head.setAttribute('aria-expanded', open);
        if (window.FIT_STAGES) window.FIT_STAGES();
        return;
      }
      var hire = e.target.closest('.h[data-hire]');
      if (hire && !hire.classList.contains('done')) {
        hire.classList.add('done');
        hire.textContent = 'Hired';
        var k = dash.querySelector('[data-kpi="hired"]');
        if (k) k.textContent = String(+k.textContent + 1);
      }
    });
  }

  /* the full case study's worker app screens: one toggle (.u-lang[data-for]) turns every screen
     Hindi. The screens are static HTML, so each text node that has a translation is swapped in
     place; names, places, IDs and amounts stay English, as in the foreman's app. */
  var HI = {
    'Today’s work': 'आज का काम', 'Assigned': 'सौंपा गया', 'Day 4 of 7': 'दिन 4 / 7', 'Report': 'रिपोर्ट',
    'Wage': 'मज़दूरी', '/day': '/दिन', 'View job details': 'काम का विवरण देखें', 'View route': 'रास्ता देखें',
    'Mark arrival': 'पहुँच दर्ज करें', 'Dispatch: in transit': 'गाड़ी: रास्ते में',
    'ETA 7:00 AM · MH-02-AB-4521': 'पहुँच 7:00 AM · MH-02-AB-4521', 'Nearby naka': 'पास का नाका',
    'View map': 'नक्शा देखें', 'Workers': 'मज़दूर', 'Jobs open': 'खुले काम', 'Avg wage': 'औसत मज़दूरी',
    'Home': 'होम', 'Map': 'नक्शा', 'Alerts': 'सूचनाएँ', 'Profile': 'प्रोफ़ाइल',
    'Back': 'वापस', 'Active assignment': 'चालू काम', 'Daily wage': 'रोज़ की मज़दूरी',
    'per day · paid daily': 'प्रति दिन · रोज़ भुगतान', 'Skill': 'कौशल', 'Brick laying, floor 3': 'ईंट जुड़ाई, तीसरी मंज़िल',
    'Duration': 'अवधि', '7 days (day 4 of 7)': '7 दिन (दिन 4 / 7)', 'Report at': 'रिपोर्ट का समय', 'Location': 'जगह',
    'Foreman': 'फोरमैन', 'Call foreman': 'फोरमैन को कॉल करें',
    'Dispatch status': 'गाड़ी की स्थिति', 'Batch DSP-0408-03': 'बैच DSP-0408-03', 'Waiting at the naka': 'नाके पर इंतज़ार',
    'Boarding the vehicle': 'गाड़ी में सवार', 'In transit': 'रास्ते में', 'Now': 'अभी', 'Left at 6:30 AM': '6:30 AM पर निकले',
    'Arrived at site': 'साइट पर पहुँचे', 'Expected 7:00 AM': 'अनुमानित 7:00 AM', 'Vehicle': 'गाड़ी',
    'MH-02-AB-4521, tempo': 'MH-02-AB-4521, टेम्पो', 'Pickup': 'पिकअप', 'Drop': 'ड्रॉप', 'ETA': 'पहुँच',
    'In this batch': 'इस बैच में', '8 workers': '8 मज़दूर', 'Track on map': 'नक्शे पर देखें',
    'Andheri East · report by 7:00 AM': 'Andheri East · 7:00 AM तक पहुँचें', 'Navigate to site': 'साइट का रास्ता',
    'Daily registration': 'रोज़ का पंजीकरण', 'Update availability': 'उपलब्धता बताएँ', 'Skills': 'कौशल',
    'Mason': 'मिस्त्री', 'Helper': 'हेल्पर', 'Electrician': 'इलेक्ट्रीशियन', 'Plumber': 'प्लंबर', 'Carpenter': 'बढ़ई',
    'Painter': 'पेंटर', 'Welder': 'वेल्डर', 'Fitter': 'फिटर', 'Experience': 'अनुभव',
    '< 1 yr': '< 1 साल', '1-3 yrs': '1-3 साल', '3-5 yrs': '3-5 साल', '5+ yrs': '5+ साल',
    'Available': 'उपलब्ध', 'Today': 'आज', 'Full day': 'पूरा दिन', 'Half day': 'आधा दिन', 'Confirm registration': 'पंजीकरण पक्का करें',
    '2 unread': '2 नई', 'Mark all read': 'सब पढ़ लिया', 'Job assigned': 'काम सौंपा गया',
    'Sunrise Apartments, brick laying, floor 3': 'Sunrise Apartments, ईंट जुड़ाई, तीसरी मंज़िल',
    '8 min ago': '8 मिनट पहले', 'Wage confirmed': 'मज़दूरी पक्की', '₹750 a day confirmed for today’s work': 'आज के काम के लिए ₹750 रोज़ पक्का',
    '25 min ago': '25 मिनट पहले', 'Dispatch ready': 'गाड़ी तैयार', 'Vehicle at Andheri Naka in 10 min': 'गाड़ी 10 मिनट में Andheri Naka पर',
    '40 min ago': '40 मिनट पहले', 'Payment received': 'भुगतान मिला', '₹750 credited for 7 Apr': '7 Apr के ₹750 जमा हुए',
    'Yesterday': 'कल', '₹750 credited for 6 Apr': '6 Apr के ₹750 जमा हुए', '2 days ago': '2 दिन पहले',
    'Job completed': 'काम पूरा हुआ', 'Metro Station Ph-3 marked complete': 'Metro Station Ph-3 पूरा हुआ', '3 days ago': '3 दिन पहले',
    'Weekly summary': 'हफ़्ते का हिसाब', '₹3,750 earned this week, across 5 days': 'इस हफ़्ते 5 दिन में ₹3,750 कमाए',
    '4 days ago': '4 दिन पहले',
    'Worker login': 'मज़दूर लॉगिन', 'Enter your phone number to get a one-time password.': 'OTP पाने के लिए अपना फ़ोन नंबर डालें।',
    'Phone number': 'फ़ोन नंबर', 'Send OTP': 'OTP भेजें', 'By continuing, you agree to the': 'आगे बढ़कर आप सहमत हैं:',
    'Terms of Service': 'सेवा की शर्तें',
    'Mason · 8 years': 'मिस्त्री · 8 साल', '· 147 jobs': '· 147 काम', 'Masonry': 'चिनाई', 'Brick laying': 'ईंट जुड़ाई',
    'Plastering': 'प्लास्टर', 'Concrete work': 'कंक्रीट का काम', 'Payments': 'भुगतान', 'Last payment': 'पिछला भुगतान',
    'Total earned': 'कुल कमाई', 'Lifetime': 'अब तक', 'Work history': 'काम का इतिहास',
    'Mason · 15 days · Mar 2026': 'मिस्त्री · 15 दिन · Mar 2026', 'Mason · 10 days · Feb 2026': 'मिस्त्री · 10 दिन · Feb 2026',
    'Helper · 8 days · Feb 2026': 'हेल्पर · 8 दिन · Feb 2026', 'Mason · 20 days · Jan 2026': 'मिस्त्री · 20 दिन · Jan 2026'
  };
  [].forEach.call(document.querySelectorAll('.u-lang[data-for]'), function (g) {
    var uis = [].slice.call(document.querySelectorAll(g.getAttribute('data-for') + ' .u-ui')), swaps = [];
    uis.forEach(function (ui) {
      var walk = document.createTreeWalker(ui, NodeFilter.SHOW_TEXT), n, t;
      while ((n = walk.nextNode())) {
        t = n.nodeValue.trim();
        if (HI[t]) swaps.push([n, n.nodeValue, n.nodeValue.replace(t, HI[t])]);
      }
    });
    var btns = [].slice.call(g.querySelectorAll('button'));
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        var hi = b.getAttribute('data-lang') === 'hi';
        btns.forEach(function (o) { o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); });
        swaps.forEach(function (x) { x[0].nodeValue = x[hi ? 2 : 1]; });
        uis.forEach(function (ui) { ui.setAttribute('lang', hi ? 'hi' : 'en'); });
      });
    });
  });

  if (window.LUCIDE) window.LUCIDE(document.querySelector('.p-uls'), 1.75);
  if (window.FIT_STAGES) window.FIT_STAGES();
})();
