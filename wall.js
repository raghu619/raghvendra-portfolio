// The shelf wall: 2,497 real test products, each drawn on the shelf a model chose for it.
// wall.json holds the 21 aisles, the product titles, the shelf each one belongs on ("home"),
// and what the same logistic regression answered from raw and from rewritten listings.
(function () {
  var root = document.querySelector("[data-wall]");
  if (!root || !window.fetch) return;
  var canvas = root.querySelector("canvas"), ctx = canvas.getContext("2d");
  var signs = root.querySelector("[data-wall-signs]"), tip = root.querySelector("[data-wall-tip]");
  var countEl = root.querySelector("[data-wall-count]");
  var buttons = Array.prototype.slice.call(root.querySelectorAll("[data-wall-state]"));
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var COLOR = ["#ffd43b", "#9db5f2", "#6472a0"];   // right shelf, right aisle, wrong aisle: brightest to dimmest
  var WORD = ["On the right shelf", "Right aisle, wrong shelf", "Wrong aisle"];
  var D, shelfAisle = [], shelfName = [], state = "raw", items = [], cells = [], bays = [], W = 0, H = 0, raf = 0, picked = -1, touched = false;

  function verdict(i, s) {
    var at = D[s][i], home = D.home[i];
    return at === home ? 0 : shelfAisle[at] === shelfAisle[home] ? 1 : 2;
  }

  // Shelving units stand on the floor. Each aisle gets as many columns as its shelves need.
  function layout() {
    W = canvas.parentNode.clientWidth;
    var phone = W < 1040, rows = phone ? 4 : 8, gap = phone ? 7 : 9, perFloor = W < 700 ? 10 : phone ? 16 : 99;   // narrow screens stack the wall into floors
    var cols = D.aisles.map(function (a) { return Math.ceil(a[2].length / rows); });
    var floors = [[]], used = 0;
    cols.forEach(function (c, a) {
      if (used + c > perFloor) { floors.push([]); used = 0; }
      floors[floors.length - 1].push(a); used += c;
    });
    var total = cols.reduce(function (s, c) { return s + c; }, 0);
    var colW = phone ? 0 : (W - gap * (cols.length - 1)) / total;
    // On a laptop, size the shelves so the whole wall and its count fit in the first screen.
    var room = (window.innerHeight - canvas.getBoundingClientRect().top - window.scrollY - 100) / rows;
    var cellH = phone ? (W < 700 ? 27 : 36) : Math.max(31, Math.min(room, colW * 1.02, 52));
    var signH = phone ? 21 : 27, floorH = rows * cellH + signH + (phone ? 9 : 0), first = 0, start = [];
    D.aisles.forEach(function (a) { start.push(first); first += a[2].length; });
    cells = []; bays = []; signs.textContent = ""; signs.classList.toggle("is-tight", !phone && colW < 41);
    floors.forEach(function (f, fi) {
      var n = f.reduce(function (s, a) { return s + cols[a]; }, 0);
      var cw = phone ? (W - gap * (f.length - 1)) / n : colW, x = 0, base = fi * floorH + rows * cellH;
      f.forEach(function (a) {
        var count = D.aisles[a][2].length, w = cols[a] * cw, high = Math.min(rows, Math.ceil(count / cols[a]));
        bays.push({ x: x, w: w, top: base - high * cellH, base: base, cols: cols[a], cw: cw, high: high, ch: cellH });
        for (var k = 0; k < count; k++) {
          var c = k % cols[a], r = Math.floor(k / cols[a]);
          cells[start[a] + k] = { x: x + c * cw + 3, y: base - r * cellH - 2, w: cw - 6, h: cellH - 7, bay: bays.length - 1 };
        }
        var s = document.createElement("span");
        s.textContent = D.aisles[a][1]; s.style.left = x + "px"; s.style.width = w + (phone ? 6 : 8) + "px"; s.style.top = base + (phone ? 3 : 7) + "px";
        signs.appendChild(s); x += w + gap;
      });
    });
    H = floors.length * floorH;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    canvas.style.height = H + "px"; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  // Stack every shelf's products from the board up, the right ones first.
  function targets(s) {
    var on = cells.map(function () { return []; }), out = new Array(items.length);
    D[s].forEach(function (shelf, i) { on[shelf].push(i); });
    on.forEach(function (list, shelf) {
      var c = cells[shelf], pitch = Math.min(6.5, c.w / 4), n = Math.floor(c.w / pitch);
      while (Math.ceil(list.length / n) * pitch > c.h) { pitch *= 0.96; n = Math.floor(c.w / pitch); }
      pitch = Math.min(pitch, c.w / n);
      list.sort(function (a, b) { return verdict(a, s) - verdict(b, s) || a - b; });
      list.forEach(function (i, k) {
        out[i] = { x: c.x + (k % n) * pitch, y: c.y - (Math.floor(k / n) + 1) * pitch, s: pitch - Math.max(0.8, pitch * 0.16), v: verdict(i, s), shelf: shelf };
      });
    });
    return out;
  }

  function draw(now) {
    ctx.clearRect(0, 0, W, H);
    bays.forEach(function (b, k) {
      ctx.fillStyle = "#1c274a"; ctx.fillRect(b.x, b.top, b.w, b.base - b.top);
      ctx.fillStyle = "#3d4a76";
      for (var r = 0; r <= b.high; r++) ctx.fillRect(b.x, b.base - r * b.ch - (r ? 1 : 0), b.w, r ? 1.5 : 3);
      for (var c = 0; c <= b.cols; c++) ctx.fillRect(b.x + c * b.cw - (c ? 1.5 : 0), b.top, 1.5, b.base - b.top);
    });
    var busy = false, flying = [];
    items.forEach(function (p) {
      var t = p.dur ? Math.max(0, Math.min(1, (now - p.t0) / p.dur)) : 1;
      if (t < 1) busy = true;
      if (t > 0 && t < 1 && p.far) { flying.push([p, t]); return; }
      paint(p, t);
    });
    flying.forEach(function (f) { paint(f[0], f[1]); });
    if (picked >= 0 && !busy) {
      var q = items[picked]; ctx.strokeStyle = "#fff"; ctx.lineWidth = 2; ctx.strokeRect(q.x - 2, q.y - 2, q.s + 4, q.s + 4);
    }
    raf = busy ? requestAnimationFrame(draw) : 0;
  }
  function paint(p, t) {
    var e = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
    var lift = p.far ? Math.sin(Math.PI * e) * Math.min(90, 20 + Math.abs(p.to.x - p.from.x) * 0.16) : 0;
    p.x = p.from.x + (p.to.x - p.from.x) * e; p.y = p.from.y + (p.to.y - p.from.y) * e - lift; p.s = p.from.s + (p.to.s - p.from.s) * e;
    ctx.fillStyle = COLOR[e < 0.6 ? p.from.v : p.to.v];
    ctx.fillRect(p.x, p.y, p.s, p.s);
  }
  function render() { if (!raf) raf = requestAnimationFrame(draw); }

  function counted(s) { return D[s].filter(function (shelf, i) { return shelf === D.home[i]; }).length; }
  function setCount(n) { countEl.textContent = n.toLocaleString("en-US"); }

  function go(next, animate) {
    var to = targets(next), now = performance.now(), from = counted(state), end = counted(next);
    items.forEach(function (p, i) {
      var far = p.to && p.to.shelf !== to[i].shelf;
      p.from = animate && p.to ? { x: p.x, y: p.y, s: p.s, v: p.to.v } : to[i];
      p.to = to[i]; p.far = far && animate;
      p.t0 = now + (far ? 150 + (p.from.x / W) * 700 + (i % 17) * 22 : 250); p.dur = animate ? (far ? 950 : 1300) : 0;
    });
    state = next; hide();
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-wall-state") === next)); });
    if (animate) {
      var t0 = now;
      (function tick(t) { var k = Math.max(0, Math.min(1, (t - t0 - 300) / 1700)); setCount(Math.round(from + (end - from) * k)); if (k < 1 && state === next) requestAnimationFrame(tick); })(now);
    } else setCount(end);
    render();
  }

  function hide() { picked = -1; tip.hidden = true; }
  function pick(ev) {
    if (raf) return;
    var box = canvas.getBoundingClientRect(), mx = ev.clientX - box.left, my = ev.clientY - box.top, best = -1, dist = 144;
    items.forEach(function (p, i) {
      var dx = p.x + p.s / 2 - mx, dy = p.y + p.s / 2 - my, d = dx * dx + dy * dy;
      if (d < dist) { dist = d; best = i; }
    });
    if (best === picked) return;
    if (best < 0) { hide(); render(); return; }
    picked = best;
    var p = items[best], at = D[state][best], home = D.home[best];
    tip.querySelector("[data-tip-title]").textContent = D.titles[best];
    tip.querySelector("[data-tip-verdict]").textContent = WORD[p.to.v];
    tip.querySelector("[data-tip-verdict]").className = "wall-tip__verdict v" + p.to.v;
    tip.querySelector("[data-tip-at]").textContent = shelfName[at];
    var h = tip.querySelector("[data-tip-home]"); h.textContent = shelfName[home]; h.parentNode.hidden = at === home;
    tip.hidden = false;
    var tw = tip.offsetWidth, th = tip.offsetHeight, x = Math.max(0, Math.min(W - tw, p.x - tw / 2)), above = p.y - th - 12;
    tip.style.left = x + "px"; tip.style.top = (box.top + above > 8 ? above : p.y + p.s + 12) + "px";
    render();
  }

  fetch(root.getAttribute("data-wall")).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) {
    D = d;
    D.aisles.forEach(function (a, k) { a[2].forEach(function (s) { shelfAisle.push(k); shelfName.push(a[0] + " > " + s); }); });
    items = D.titles.map(function () { return {}; });
    layout(); root.classList.add("is-ready");
    go(calm ? "rewritten" : "raw", false);
    buttons.forEach(function (b) {
      b.disabled = false;
      b.addEventListener("click", function () { touched = true; var s = b.getAttribute("data-wall-state"); if (s !== state) go(s, !calm); });
    });
    canvas.addEventListener("pointermove", function (e) { if (e.pointerType === "mouse") pick(e); });
    canvas.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse") { hide(); render(); } });
    canvas.addEventListener("click", pick);
    var last = W;
    window.addEventListener("resize", function () { if (canvas.parentNode.clientWidth !== last) { last = canvas.parentNode.clientWidth; layout(); go(state, false); } });
    // Once, when the wall is first seen: re-file everything the way the better input did.
    if (!calm && "IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (e) {
        if (!e[0].isIntersecting) return; io.disconnect();
        setTimeout(function () { if (!touched) go("rewritten", true); }, 1600);
      }, { threshold: 0.35 });
      io.observe(canvas);
    }
  }).catch(function () { root.classList.add("is-static"); });
})();
