/* VeeBee Code Apps. No libraries, no trackers. */
(function () {
  "use strict";
  var root = document.documentElement, reduce = matchMedia("(prefers-reduced-motion:reduce)").matches;
  function all(q, el) { return Array.prototype.slice.call((el || document).querySelectorAll(q)); }

  /* ---- menu ---- */
  var nav = document.querySelector(".nav"), burger = document.querySelector(".burger");
  function menu(open) { nav.classList.toggle("open", open); burger.setAttribute("aria-expanded", open ? "true" : "false"); }
  if (burger) {
    burger.addEventListener("click", function () { menu(!nav.classList.contains("open")); });
    all("#menu a").forEach(function (a) { a.addEventListener("click", function () { menu(false); }); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") menu(false); });
  }
  all("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });

  /* ---- scroll scenes: only for browsers without CSS scroll timelines ---- */
  var scenes = all(".scene");
  function progress(el) { var r = el.getBoundingClientRect(), d = r.height - innerHeight; return d > 0 ? Math.max(0, Math.min(1, -r.top / d)) : 0; }
  if (root.classList.contains("fx-js")) {
    var due = false, tick = function () { due = false; scenes.forEach(function (s) { s.style.setProperty("--p", progress(s).toFixed(4)); }); };
    addEventListener("scroll", function () { if (!due) { due = true; requestAnimationFrame(tick); } }, { passive: true });
    addEventListener("resize", tick); tick();
  }

  /* ---- the light behind the ribbed glass ---- */
  function hex(c) { c = c.trim().replace("#", ""); return [0, 2, 4].map(function (i) { return parseInt(c.substr(i, 2), 16) / 255; }); }
  function field(host) {
    var cv = host.querySelector(".glassfield"); if (!cv) return;
    var gl = cv.getContext("webgl", { alpha: false, antialias: false, depth: false, powerPreference: "low-power" }); if (!gl) return;
    var cols = host.getAttribute("data-colors").split(",").map(hex), N = cols.length, rest = (host.getAttribute("data-rest") || "").split(",").map(hex);
    if (rest.length < 2) rest = [cols[0], cols[N - 1]];
    /* A, B: the two colours at rest. M: 0 at rest, 1 once the apps take turns. F: which app is in front. */
    var fs = "#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\nuniform vec2 R;uniform float T,F,W,M;uniform vec3 A,B,C[" + N + "];" +
      "float g(vec2 q,vec2 m,float s){float d=length((q-m)*vec2(1.,.82));return exp(-d*d*s);}" +
      "void main(){vec2 p=gl_FragCoord.xy/R;float a=R.x/R.y,n=R.x/W,u=fract(p.x*n),c=(floor(p.x*n)+.5)/n;" +
      "float x=c+(u-.5)*3.1/n;vec2 q=vec2(x*a,p.y);vec3 k=vec3(.012,.024,.082),r=vec3(0.),h=vec3(0.);float s=mix(5.,2.2,clamp(a-.5,0.,1.));" +
      "r+=A*1.05*g(q,vec2((.22+.10*sin(T*.23))*a,.30+.10*sin(T*.19)),s);r+=B*1.05*g(q,vec2((.80+.10*sin(T*.17+2.))*a,.40+.12*sin(T*.21+1.)),s);" +
      "for(int i=0;i<" + N + ";i++){float f=float(i),w=1.-smoothstep(0.,.85,abs(f-F));h+=C[i]*w*1.12*g(q,vec2((.5+.16*sin(T*.2+f))*a,.34+.10*sin(T*.17+f)),3.4);}" +
      "k+=mix(r*mix(.72,1.,clamp(a-.4,0.,1.)),h,M);" +
      "float e=.80+.34*smoothstep(0.,.22,u)*(1.-smoothstep(.2,.62,u))-.30*smoothstep(.55,1.,u);k*=e;k+=.030*(1.-smoothstep(0.,.05,abs(u-.07)));" +
      "k*=mix(.24,1.,1.-smoothstep(.42,.86,p.y));vec2 j=fract(gl_FragCoord.xy*vec2(.1031,.1130));j+=dot(j,j.yx+vec2(3.33));k+=(fract((j.x+j.y)*j.x*7.)-.5)/170.;gl_FragColor=vec4(k,1.);}";
    function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; }
    var pr = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, "attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}"));
    gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
    gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    var l = gl.getAttribLocation(pr, "p"); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
    var u = {}; ["R", "T", "F", "W", "M", "A", "B"].forEach(function (k) { u[k] = gl.getUniformLocation(pr, k); });
    gl.uniform3fv(gl.getUniformLocation(pr, "C"), new Float32Array([].concat.apply([], cols))); gl.uniform3fv(u.A, rest[0]); gl.uniform3fv(u.B, rest[1]);
    var seen = true, on = false, last = 0, clock = 4000, until = performance.now() + 5000, wheel = host.classList.contains("hero"), scale = 1;
    function size() { var w = cv.clientWidth, h = cv.clientHeight; scale = Math.min(1, 1000 / w); cv.width = Math.round(w * scale); cv.height = Math.round(h * scale); gl.viewport(0, 0, cv.width, cv.height); }
    function draw() {
      var p = wheel ? progress(host) : 0, at = (p - .11) / .89 * N - .42;
      gl.uniform2f(u.R, cv.width, cv.height); gl.uniform1f(u.T, clock / 1000); gl.uniform1f(u.F, Math.max(0, Math.min(N - 1, at))); gl.uniform1f(u.M, Math.max(0, Math.min(1, (p - .02) / .08)));
      gl.uniform1f(u.W, (cv.clientWidth < 700 ? 34 : 56) * scale); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    }
    /* The light moves while you scroll and for a few seconds after, then holds still, so an open page costs nothing. */
    function loop(t) { if (!seen || document.hidden || t > until) { on = false; last = 0; return; } requestAnimationFrame(loop); if (last && t - last < 30) return; clock += last ? Math.min(60, t - last) : 0; last = t; draw(); }
    function wake() { until = performance.now() + 3500; if (!on && !reduce) { on = true; requestAnimationFrame(loop); } }
    size(); draw(); cv.classList.add("on");
    addEventListener("resize", function () { size(); draw(); });
    if (reduce) return;
    new IntersectionObserver(function (es) { seen = es[0].isIntersecting; if (seen) wake(); }).observe(host);
    addEventListener("scroll", function () { if (seen) wake(); }, { passive: true });
    wake();
  }
  function later(fn) { "requestIdleCallback" in window ? requestIdleCallback(fn, { timeout: 2500 }) : setTimeout(fn, 400); }
  function start() { all("[data-colors]").forEach(function (h) { later(function () { field(h); }); }); }
  addEventListener("scroll", function () { all("[data-sizes]").forEach(function (i) { i.sizes = i.getAttribute("data-sizes"); i.removeAttribute("data-sizes"); }); }, { passive: true, once: true });
  document.readyState === "complete" ? start() : addEventListener("load", start);

  /* ---- films: YouTube loads only after a tap ---- */
  all("[data-film]").forEach(function (b) {
    b.addEventListener("click", function () {
      var wide = b.getAttribute("data-wide"), id = wide && innerWidth > innerHeight ? wide : b.getAttribute("data-film");
      var d = document.createElement("dialog"); d.className = "player"; d.setAttribute("aria-label", b.getAttribute("data-title"));
      var file = id ? "" : b.getAttribute("data-file");
      d.innerHTML = file ? '<video src="' + file + '" controls autoplay playsinline></video><button class="btn small" type="button">Close</button>' : '<iframe allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen title="' + b.getAttribute("data-title") + '" src="https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=1&rel=0&playsinline=1"></iframe><button class="btn small" type="button">Close</button>';
      document.body.appendChild(d);
      d.addEventListener("close", function () { d.remove(); b.focus(); });
      d.addEventListener("click", function (e) { if (e.target === d) d.close(); });
      d.querySelector("button").addEventListener("click", function () { d.close(); });
      d.showModal();
    });
  });

  /* ---- one phone, two screens ---- */
  all("[data-wipe]").forEach(function (w) {
    var ph = w.querySelector(".phone"), r = w.querySelector(".range"), bs = all("[data-to]", w);
    function set(v, glide) {
      w.classList.toggle("go", !!glide); ph.style.setProperty("--w", v + "%"); r.value = v;
      bs.forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-to") === String(Math.round(v)) ? "true" : "false"); });
    }
    r.addEventListener("input", function () { set(+r.value); });
    bs.forEach(function (b) { b.addEventListener("click", function () { set(+b.getAttribute("data-to"), true); }); });
    var sc = w.querySelector(".p-screen"), on = false;
    function drag(e) { var q = sc.getBoundingClientRect(); set(Math.max(0, Math.min(100, 100 - (e.clientX - q.left) / q.width * 100))); }
    sc.addEventListener("pointerdown", function (e) { if (e.pointerType === "mouse") { e.preventDefault(); } on = true; drag(e); });
    addEventListener("pointermove", function (e) { if (on) drag(e); });
    addEventListener("pointerup", function () { on = false; }); addEventListener("pointercancel", function () { on = false; });
  });

  /* ---- find a calculator ---- */
  all("[data-finder]").forEach(function (f) {
    var box = f.querySelector("input"), out = f.querySelector(".hits"), li = all(".groups li", f);
    var also = { "Income tax": "it slab salary", "PPF": "provident fund", "EPF and VPF": "pf provident", "FD": "fixed deposit", "RD": "recurring deposit", "SSY": "sukanya girl", "SCSS": "senior citizen", "NSC": "savings certificate", "KVP": "kisan vikas", "SIP": "mutual fund", "SWP": "withdrawal", "NPS": "pension", "FIRE": "retire early", "Prepayment savings": "part payment foreclose", "Old gold exchange": "sell jewellery" };
    box.addEventListener("input", function () {
      var q = box.value.trim().toLowerCase(), hit = !q ? [] : li.map(function (el) { return el.textContent; }).filter(function (t) { return (t + " " + (also[t] || "")).toLowerCase().indexOf(q) > -1; });
      f.classList.toggle("finding", !!q); out.textContent = "";
      hit.forEach(function (t) { var c = document.createElement("span"); c.textContent = t; out.appendChild(c); });
      if (q && !hit.length) { var p = document.createElement("p"); p.textContent = "Nothing by that name. Try EMI, tax, gold or PPF."; out.appendChild(p); }
    });
  });

  /* ---- quick calculator (same sums as before) ---- */
  var calc = document.querySelector("[data-calc]"); if (!calc) return;
  var inr = new Intl.NumberFormat("en-IN", { maximumFractionDigits: 0 });
  function money(v) { return "₹" + inr.format(Math.round(v)); }
  function short(v) {
    if (v >= 1e7) return "₹" + (v / 1e7).toFixed(2) + " Cr";
    if (v >= 1e5) return "₹" + (v / 1e5).toFixed(2) + " L";
    return money(v);
  }
  var pct = function (v) { return v.toFixed(1) + "%"; }, yrs = function (v) { return v + (v === 1 ? " yr" : " yrs"); };
  var modes = {
    emi: {
      full: ["/emi-calculator.html", "Open the full EMI calculator"],
      fields: [
        { id: "a", label: "Loan amount", min: 100000, max: 20000000, step: 50000, value: 2500000, fmt: short },
        { id: "r", label: "Interest rate, per year", min: 5, max: 20, step: 0.1, value: 8.5, fmt: pct },
        { id: "n", label: "Tenure", min: 1, max: 30, step: 1, value: 20, fmt: yrs }],
      compute: function (v) {
        var P = v.a, r = v.r / 1200, n = v.n * 12;
        var emi = r === 0 ? P / n : P * r * Math.pow(1 + r, n) / (Math.pow(1 + r, n) - 1);
        var total = emi * n;
        return { headLabel: "Monthly EMI", head: money(emi), a: P, b: total - P, aLabel: "Principal", bLabel: "Total interest", totalLabel: "Total payable", total: total };
      }
    },
    sip: {
      full: ["/sip-calculator.html", "Open the full SIP calculator"],
      fields: [
        { id: "a", label: "Monthly investment", min: 500, max: 200000, step: 500, value: 10000, fmt: money },
        { id: "r", label: "Expected return, per year", min: 1, max: 20, step: 0.5, value: 12, fmt: pct },
        { id: "n", label: "Time period", min: 1, max: 40, step: 1, value: 15, fmt: yrs }],
      compute: function (v) {
        var M = v.a, i = v.r / 1200, n = v.n * 12;
        var fv = i === 0 ? M * n : M * ((Math.pow(1 + i, n) - 1) / i) * (1 + i);
        var invested = M * n;
        return { headLabel: "Estimated value", head: short(fv), a: invested, b: fv - invested, aLabel: "Invested", bLabel: "Estimated returns", totalLabel: "Total value", total: fv };
      }
    }
  };
  var box = calc.querySelector(".fields"), tabs = all(".tabs button", calc), mode = "emi", val = {};
  function put(k, t) { calc.querySelector("[data-" + k + "]").textContent = t; }
  function update() {
    var r = modes[mode].compute(val);
    calc.querySelector("[data-bar]").style.transform = "scaleX(" + (r.a / (r.a + r.b)).toFixed(4) + ")";
    put("head-label", r.headLabel); put("head", r.head); put("a-label", r.aLabel); put("b-label", r.bLabel); put("t-label", r.totalLabel);
    put("a", short(r.a)); put("b", short(r.b)); put("t", short(r.total));
  }
  function render() {
    var m = modes[mode]; box.innerHTML = ""; val = {};
    m.fields.forEach(function (f) {
      val[f.id] = f.value;
      var w = document.createElement("div"); w.className = "field";
      w.innerHTML = '<label for="f-' + f.id + '"><span>' + f.label + '</span><output></output></label><input class="range" type="range" id="f-' + f.id + '" min="' + f.min + '" max="' + f.max + '" step="' + f.step + '" value="' + f.value + '">';
      box.appendChild(w);
      var i = w.querySelector("input"), o = w.querySelector("output");
      function sync() { var v = parseFloat(i.value); val[f.id] = v; o.textContent = f.fmt(v); i.setAttribute("aria-valuetext", f.fmt(v)); i.style.setProperty("--fill", ((v - f.min) / (f.max - f.min) * 100).toFixed(2) + "%"); }
      i.addEventListener("input", function () { sync(); update(); }); sync();
    });
    var a = calc.querySelector("[data-full]"); a.href = m.full[0]; a.textContent = m.full[1];
    update();
  }
  tabs.forEach(function (b) { b.addEventListener("click", function () { tabs.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); }); mode = b.getAttribute("data-mode"); render(); }); });
  render();
})();
