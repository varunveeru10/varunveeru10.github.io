/* VeeBee Code Apps — site interactions. No dependencies. */
(function () {
  "use strict";
  var doc = document.documentElement;
  doc.classList.remove("no-js");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var finePointer = window.matchMedia("(pointer: fine)").matches;

  /* ---- Header state, scroll progress, parallax ---- */
  var nav = document.querySelector(".nav");
  var progress = document.querySelector(".progress");
  var ticking = false;
  function onScroll() {
    var y = window.scrollY;
    var max = doc.scrollHeight - window.innerHeight;
    if (nav) nav.classList.toggle("scrolled", y > 24);
    if (progress) progress.style.setProperty("--p", max > 0 ? (y / max).toFixed(4) : 0);
    if (!reduce) doc.style.setProperty("--sy", Math.min(y, 1200));
    ticking = false;
  }
  window.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
  onScroll();

  /* ---- Mobile menu ---- */
  var menu = document.querySelector(".nav .menu");
  if (menu) {
    menu.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      menu.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.querySelectorAll(".nav .links a").forEach(function (a) {
      a.addEventListener("click", function () { nav.classList.remove("open"); menu.setAttribute("aria-expanded", "false"); });
    });
  }

  /* ---- Reveal on scroll ---- */
  var revealEls = document.querySelectorAll("[data-reveal]");
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("in"); });
  }

  /* ---- Pointer: background spotlight, lit glass, custom cursor, magnetic buttons ---- */
  if (finePointer && !reduce) {
    var bg = document.querySelector(".bg");
    var dot = document.createElement("div"); dot.className = "cursor-dot";
    var ring = document.createElement("div"); ring.className = "cursor-ring";
    document.body.appendChild(dot); document.body.appendChild(ring);
    var mx = innerWidth / 2, my = innerHeight / 2, rx = mx, ry = my;

    window.addEventListener("pointermove", function (e) {
      mx = e.clientX; my = e.clientY;
      document.body.classList.add("cursor-on");
      dot.style.transform = "translate(" + mx + "px," + my + "px)";
      if (bg) { bg.style.setProperty("--mx", mx + "px"); bg.style.setProperty("--my", my + "px"); }
    }, { passive: true });
    document.addEventListener("pointerleave", function () { document.body.classList.remove("cursor-on"); });

    (function loop() {
      rx += (mx - rx) * 0.18; ry += (my - ry) * 0.18;
      ring.style.transform = "translate(" + rx.toFixed(1) + "px," + ry.toFixed(1) + "px)";
      requestAnimationFrame(loop);
    })();

    document.querySelectorAll("a, button, summary, input[type=range], .glass.lit").forEach(function (el) {
      var big = !el.classList.contains("glass");
      el.addEventListener("pointerenter", function () { if (big) document.body.classList.add("cursor-hover"); });
      el.addEventListener("pointerleave", function () { if (big) document.body.classList.remove("cursor-hover"); });
    });

    document.querySelectorAll(".glass.lit").forEach(function (card) {
      card.addEventListener("pointermove", function (e) {
        var r = card.getBoundingClientRect();
        card.style.setProperty("--x", (e.clientX - r.left) + "px");
        card.style.setProperty("--y", (e.clientY - r.top) + "px");
      });
    });

    document.querySelectorAll("[data-magnetic]").forEach(function (btn) {
      btn.addEventListener("pointermove", function (e) {
        var r = btn.getBoundingClientRect();
        btn.style.setProperty("--bx", ((e.clientX - r.left - r.width / 2) * 0.22).toFixed(1) + "px");
        btn.style.setProperty("--by", ((e.clientY - r.top - r.height / 2) * 0.3).toFixed(1) + "px");
      });
      btn.addEventListener("pointerleave", function () { btn.style.setProperty("--bx", "0px"); btn.style.setProperty("--by", "0px"); });
    });

    var stage = document.querySelector(".stage");
    if (stage) {
      var tilt = stage.querySelector(".tilt");
      window.addEventListener("pointermove", function (e) {
        var r = stage.getBoundingClientRect();
        var px = (e.clientX - (r.left + r.width / 2)) / innerWidth;
        var py = (e.clientY - (r.top + r.height / 2)) / innerHeight;
        tilt.style.setProperty("--ry", (px * 10).toFixed(2) + "deg");
        tilt.style.setProperty("--rx", (-py * 8).toFixed(2) + "deg");
      }, { passive: true });
    }
  }

  /* ---- Count-up stats ---- */
  var counters = document.querySelectorAll("[data-count]");
  function countUp(el) {
    var target = parseFloat(el.getAttribute("data-count"));
    var suffix = el.getAttribute("data-suffix") || "";
    if (reduce) { el.textContent = target + suffix; return; }
    var start = performance.now(), dur = 1400;
    (function step(t) {
      var k = Math.min(1, (t - start) / dur);
      var eased = 1 - Math.pow(1 - k, 4);
      el.textContent = Math.round(target * eased) + suffix;
      if (k < 1) requestAnimationFrame(step);
    })(start);
  }
  if ("IntersectionObserver" in window) {
    var cio = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { countUp(e.target); cio.unobserve(e.target); } });
    }, { threshold: 0.6 });
    counters.forEach(function (c) { cio.observe(c); });
  } else { counters.forEach(countUp); }

  /* ---- Quick calculator (EMI / SIP) ---- */
  var calc = document.querySelector("[data-calc]");
  if (calc) {
    var inr = new Intl.NumberFormat("en-IN", { maximumFractionDigits: 0 });
    function money(v) { return "₹" + inr.format(Math.round(v)); }
    function short(v) {
      if (v >= 1e7) return "₹" + (v / 1e7).toFixed(2) + " Cr";
      if (v >= 1e5) return "₹" + (v / 1e5).toFixed(2) + " L";
      return money(v);
    }
    var modes = {
      emi: {
        fields: [
          { id: "a", label: "Loan amount", min: 100000, max: 20000000, step: 50000, value: 2500000, fmt: short },
          { id: "r", label: "Interest rate (p.a.)", min: 5, max: 20, step: 0.1, value: 8.5, fmt: function (v) { return v.toFixed(1) + "%"; } },
          { id: "n", label: "Tenure", min: 1, max: 30, step: 1, value: 20, fmt: function (v) { return v + (v === 1 ? " yr" : " yrs"); } }
        ],
        compute: function (v) {
          var P = v.a, r = v.r / 1200, n = v.n * 12;
          var emi = r === 0 ? P / n : P * r * Math.pow(1 + r, n) / (Math.pow(1 + r, n) - 1);
          var total = emi * n;
          return { headLabel: "Monthly EMI", head: money(emi), a: P, b: total - P, aLabel: "Principal", bLabel: "Total interest", totalLabel: "Total payable", total: total };
        }
      },
      sip: {
        fields: [
          { id: "a", label: "Monthly investment", min: 500, max: 200000, step: 500, value: 10000, fmt: money },
          { id: "r", label: "Expected return (p.a.)", min: 1, max: 20, step: 0.5, value: 12, fmt: function (v) { return v.toFixed(1) + "%"; } },
          { id: "n", label: "Time period", min: 1, max: 40, step: 1, value: 15, fmt: function (v) { return v + (v === 1 ? " yr" : " yrs"); } }
        ],
        compute: function (v) {
          var M = v.a, i = v.r / 1200, n = v.n * 12;
          var fv = i === 0 ? M * n : M * ((Math.pow(1 + i, n) - 1) / i) * (1 + i);
          var invested = M * n;
          return { headLabel: "Estimated value", head: short(fv), a: invested, b: fv - invested, aLabel: "Invested", bLabel: "Est. returns", totalLabel: "Total value", total: fv };
        }
      }
    };
    var fieldsEl = calc.querySelector(".fields");
    var donut = calc.querySelector(".donut");
    var tabs = calc.querySelectorAll(".tabs button");
    var ind = calc.querySelector(".tabs .ind");
    var fullLink = calc.querySelector("[data-full]");
    var mode = "emi", values = {};

    function moveIndicator(btn) {
      ind.style.width = btn.offsetWidth + "px";
      ind.style.transform = "translateX(" + (btn.offsetLeft - 4) + "px)";
    }
    function render() {
      var m = modes[mode];
      fieldsEl.innerHTML = "";
      values = {};
      m.fields.forEach(function (f) {
        values[f.id] = f.value;
        var wrap = document.createElement("div");
        wrap.className = "field";
        wrap.innerHTML = '<div class="top"><label for="f-' + f.id + '">' + f.label + '</label><output id="o-' + f.id + '"></output></div>' +
          '<input class="range" type="range" id="f-' + f.id + '" min="' + f.min + '" max="' + f.max + '" step="' + f.step + '" value="' + f.value + '">';
        fieldsEl.appendChild(wrap);
        var input = wrap.querySelector("input");
        var out = wrap.querySelector("output");
        function sync() {
          var v = parseFloat(input.value);
          values[f.id] = v;
          out.textContent = f.fmt(v);
          input.style.setProperty("--fill", ((v - f.min) / (f.max - f.min) * 100).toFixed(2) + "%");
          update();
        }
        input.addEventListener("input", sync);
        out.textContent = f.fmt(f.value);
        input.style.setProperty("--fill", ((f.value - f.min) / (f.max - f.min) * 100).toFixed(2) + "%");
      });
      if (fullLink) {
        fullLink.href = mode === "emi" ? "emi-calculator.html" : "sip-calculator.html";
        fullLink.querySelector("span").textContent = mode === "emi" ? "Open full EMI calculator" : "Open full SIP calculator";
      }
      update();
    }
    function update() {
      var res = modes[mode].compute(values);
      var share = res.a / (res.a + res.b) * 100;
      donut.style.setProperty("--a", share.toFixed(2) + "%");
      calc.querySelector("[data-head-label]").textContent = res.headLabel;
      calc.querySelector("[data-head]").textContent = res.head;
      calc.querySelector("[data-a-label]").textContent = res.aLabel;
      calc.querySelector("[data-b-label]").textContent = res.bLabel;
      calc.querySelector("[data-t-label]").textContent = res.totalLabel;
      calc.querySelector("[data-a]").textContent = short(res.a);
      calc.querySelector("[data-b]").textContent = short(res.b);
      calc.querySelector("[data-t]").textContent = short(res.total);
    }
    tabs.forEach(function (btn) {
      btn.addEventListener("click", function () {
        tabs.forEach(function (b) { b.setAttribute("aria-selected", b === btn ? "true" : "false"); });
        mode = btn.getAttribute("data-mode");
        moveIndicator(btn);
        render();
      });
    });
    window.addEventListener("resize", function () { moveIndicator(calc.querySelector('.tabs button[aria-selected="true"]')); });
    moveIndicator(tabs[0]);
    render();
  }

  /* ---- Footer year ---- */
  document.querySelectorAll("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
