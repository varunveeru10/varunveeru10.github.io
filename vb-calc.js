/* The full calculators. The sums are the ones the site has always used. */
(function () {
  "use strict";
  var page = document.querySelector("[data-full-calc]"); if (!page) return;
  var kind = page.getAttribute("data-full-calc");
  function $(id) { return document.getElementById(id); }
  function all(q, el) { return Array.prototype.slice.call((el || document).querySelectorAll(q)); }
  function put(id, t) { var el = $(id); if (el && el.textContent !== t) el.textContent = t; }

  var inr = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 });
  function formatInr(val) { return inr.format(Math.round(val)); }
  function short(v) { return v >= 1e7 ? "₹" + (v / 1e7).toFixed(2) + " crore" : v >= 1e5 ? "₹" + (v / 1e5).toFixed(2) + " lakh" : formatInr(v); }
  function parseInr(val) {
    if (val === null || val === undefined) return 0;
    if (typeof val === "number") return isNaN(val) ? 0 : val;
    var cleaned = String(val).replace(/[^0-9.]/g, "");
    if (!cleaned) return 0;
    var num = parseFloat(cleaned);
    return isNaN(num) ? 0 : num;
  }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }

  /* ---------- the sums ---------- */
  function calculateEmi(p, rateAnnual, years) {
    var r = rateAnnual / 12 / 100;
    var n = years * 12;
    var emi = 0;
    if (p > 0 && n > 0) {
      if (r === 0) {
        emi = p / n;
      } else {
        var rFactor = Math.pow(1 + r, n);
        emi = (p * r * rFactor) / (rFactor - 1);
      }
    }
    var totalPayment = emi * n;
    var totalInterest = Math.max(0, totalPayment - p);
    var principalPct = totalPayment > 0 ? (p / totalPayment) * 100 : 100;
    var interestPct = totalPayment > 0 ? (totalInterest / totalPayment) * 100 : 0;
    return { emi: emi, total: totalPayment, interest: totalInterest, principalPct: principalPct, interestPct: interestPct };
  }

  function calculateSip(p, rateAnnual, years) {
    var monthlyRate = rateAnnual / 12 / 100;
    var totalMonths = Math.round(years * 12);
    var corpus = 0, rows = [];
    for (var m = 1; m <= totalMonths; m++) {
      corpus = (corpus + p) * (1 + monthlyRate);
      if (m % 12 === 0) rows.push({ paid: p * m, value: corpus });
    }
    var totalInvested = p * totalMonths;
    var estimatedReturns = Math.max(0, corpus - totalInvested);
    var multiplier = totalInvested > 0 ? (corpus / totalInvested) : 1.0;
    var investedPct = corpus > 0 ? (totalInvested / corpus) * 100 : 100;
    var returnsPct = corpus > 0 ? (estimatedReturns / corpus) * 100 : 0;
    return { corpus: corpus, invested: totalInvested, gain: estimatedReturns, multiplier: multiplier, investedPct: investedPct, returnsPct: returnsPct, rows: rows };
  }

  /* FY 2025-26, New regime. false = as on the site until now (the FY 2024-25 slabs).
     true = the slabs of Budget 2025: the same as 2026-27, with no tax up to ₹12 lakh of taxable income. */
  var FY_2025_26_USES_BUDGET_2025 = true;

  function computeRegimeTax(gross, fy, isNewRegime, isSalaried, deds) {
    let stdDed = 0;
    if (isSalaried) {
      stdDed = isNewRegime ? 75000 : 50000;
      stdDed = Math.min(stdDed, gross);
    }

    let taxable = gross - stdDed;
    let totalDeds = stdDed;

    if (!isNewRegime) {
      const sec80c = Math.min(deds.c80 || 0, 150000);
      const sec80d = Math.min(deds.d80 || 0, 100000);
      const sec24b = Math.min(deds.s24 || 0, 200000);
      const nps = Math.min(deds.nps || 0, 50000);
      const extraDeds = sec80c + sec80d + sec24b + nps;
      totalDeds += extraDeds;
      taxable = Math.max(0, gross - totalDeds);
    } else {
      taxable = Math.max(0, taxable);
    }

    let slabs = [];
    let rebateLimit = 0;
    let maxRebate = 0;

    if (isNewRegime) {
      if (fy === '2026-27' || (FY_2025_26_USES_BUDGET_2025 && fy === '2025-26')) {
        rebateLimit = 1200000;
        maxRebate = 60000;
        slabs = [
          { min: 0, max: 400000, rate: 0, label: '₹0 – ₹4 Lakhs' },
          { min: 400000, max: 800000, rate: 5, label: '₹4 Lakhs – ₹8 Lakhs' },
          { min: 800000, max: 1200000, rate: 10, label: '₹8 Lakhs – ₹12 Lakhs' },
          { min: 1200000, max: 1600000, rate: 15, label: '₹12 Lakhs – ₹16 Lakhs' },
          { min: 1600000, max: 2000000, rate: 20, label: '₹16 Lakhs – ₹20 Lakhs' },
          { min: 2000000, max: 2400000, rate: 25, label: '₹20 Lakhs – ₹24 Lakhs' },
          { min: 2400000, max: Infinity, rate: 30, label: 'Above ₹24 Lakhs' }
        ];
      } else { // FY 2025-26 & 2024-25 New
        rebateLimit = 700000;
        maxRebate = 25000;
        slabs = [
          { min: 0, max: 300000, rate: 0, label: '₹0 – ₹3 Lakhs' },
          { min: 300000, max: 700000, rate: 5, label: '₹3 Lakhs – ₹7 Lakhs' },
          { min: 700000, max: 1000000, rate: 10, label: '₹7 Lakhs – ₹10 Lakhs' },
          { min: 1000000, max: 1200000, rate: 15, label: '₹10 Lakhs – ₹12 Lakhs' },
          { min: 1200000, max: 1500000, rate: 20, label: '₹12 Lakhs – ₹15 Lakhs' },
          { min: 1500000, max: Infinity, rate: 30, label: 'Above ₹15 Lakhs' }
        ];
      }
    } else { // Old Regime
      rebateLimit = 500000;
      maxRebate = 12500;
      slabs = [
        { min: 0, max: 250000, rate: 0, label: '₹0 – ₹2.5 Lakhs' },
        { min: 250000, max: 500000, rate: 5, label: '₹2.5 Lakhs – ₹5 Lakhs' },
        { min: 500000, max: 1000000, rate: 20, label: '₹5 Lakhs – ₹10 Lakhs' },
        { min: 1000000, max: Infinity, rate: 30, label: 'Above ₹10 Lakhs' }
      ];
    }

    let baseTax = 0;
    let breakdown = [];
    for (const s of slabs) {
      if (taxable > s.min) {
        const ceiling = Math.min(taxable, s.max);
        const amtInSlab = ceiling - s.min;
        const taxForSlab = amtInSlab * (s.rate / 100);
        baseTax += taxForSlab;
        breakdown.push({
          label: s.label,
          rate: s.rate,
          amtInSlab: amtInSlab,
          tax: taxForSlab
        });
      } else {
        breakdown.push({
          label: s.label,
          rate: s.rate,
          amtInSlab: 0,
          tax: 0
        });
      }
    }

    let rebate = 0;
    let taxAfterRebate = baseTax;

    if (taxable <= rebateLimit) {
      rebate = Math.min(baseTax, maxRebate);
      taxAfterRebate = Math.max(0, baseTax - rebate);
    } else if (isNewRegime) {
      // Marginal Relief
      const excess = taxable - rebateLimit;
      if (baseTax > excess) {
        taxAfterRebate = excess;
        rebate = Math.max(0, baseTax - excess);
      } else {
        taxAfterRebate = baseTax;
      }
    }

    let surcharge = 0;
    if (taxable > 50000000) surcharge = taxAfterRebate * (isNewRegime ? 0.25 : 0.37);
    else if (taxable > 20000000) surcharge = taxAfterRebate * 0.25;
    else if (taxable > 10000000) surcharge = taxAfterRebate * 0.15;
    else if (taxable > 5000000) surcharge = taxAfterRebate * 0.10;

    const cess = (taxAfterRebate + surcharge) * 0.04;
    const totalTax = Math.round(taxAfterRebate + surcharge + cess);

    return {
      gross,
      stdDed,
      totalDeds,
      taxable,
      baseTax,
      rebate,
      taxAfterRebate,
      surcharge,
      cess,
      totalTax,
      breakdown
    };
  }

  /* ---------- a box to type in, tied to a slider ---------- */
  var draw;
  function pair(o) {
    var box = $(o.box), sl = $(o.slider);
    function slide(v) { sl.value = clamp(v, +sl.min, +sl.max); sl.style.setProperty("--fill", ((sl.value - sl.min) / (sl.max - sl.min) * 100).toFixed(2) + "%"); sl.setAttribute("aria-valuetext", o.fmt(v)); }
    o.set = function (v) { o.value = v; box.value = o.fmt(v); slide(v); };
    box.addEventListener("focus", function () { setTimeout(function () { box.select(); }, 0); });
    box.addEventListener("input", function () { var v = o.live(parseInr(box.value)); if (v === null) return; o.value = v; slide(v); chips(null); draw(); });
    box.addEventListener("blur", function () { o.set(o.done(parseInr(box.value))); draw(); });
    box.addEventListener("keydown", function (e) { if (e.key === "Enter") box.blur(); });
    sl.addEventListener("input", function () { o.value = parseFloat(sl.value) || 0; box.value = o.fmt(o.value); slide(o.value); chips(null); draw(); });
    o.set(o.value);
    return o;
  }
  function chips(on) { all("[data-preset]").forEach(function (c) { c.setAttribute("aria-pressed", c === on ? "true" : "false"); }); }
  function presets(fs) {
    all("[data-preset]").forEach(function (c) {
      c.addEventListener("click", function () { c.getAttribute("data-preset").split(",").forEach(function (v, i) { fs[i].set(+v); }); chips(c); draw(); });
    });
  }
  function rate(d) { return { value: d, fmt: function (v) { var d = Math.round(v * 100) / 100; return (d * 10 % 1 > 1e-6 && d * 10 % 1 < 1 - 1e-6 ? d.toFixed(2) : v.toFixed(1)) + "%"; }, live: function (v) { return v > 0 ? Math.max(0.1, Math.min(30.0, v)) : null; }, done: function (v) { return Math.max(0.1, Math.min(30.0, v || d)); } }; }
  function years(d, max) { return { value: d, fmt: function (v) { return v + (v === 1 ? " year" : " years"); }, live: function (v) { v = Math.round(v); return v > 0 ? Math.max(1, Math.min(max, v)) : null; }, done: function (v) { return Math.max(1, Math.min(max, Math.round(v) || d)); } }; }
  function amount(d, lo, hi) { return { value: d, fmt: formatInr, live: function (v) { return Math.max(0, v); }, done: function (v) { return Math.max(lo, Math.min(hi, v || d)); } }; }
  function mix(a, b) { for (var k in b) a[k] = b[k]; return a; }

  /* ---------- one glass rib for each year ---------- */
  function ribs(tell) {
    var host = $("ribs"), pick = $("year-pick"), rows = [], at = null;
    function say() {
      var i = Math.min(rows.length, at || Math.ceil(rows.length / 2)); pick.value = i;
      all("i", host).forEach(function (c, k) { c.classList.toggle("on", k === i - 1); });
      var t = tell(rows[i - 1], i); $("year-say").innerHTML = "<b>Year " + i + "</b>" + t.map(function (x) { return "<span>" + x[0] + "<strong>" + x[1] + "</strong></span>"; }).join("");
      pick.setAttribute("aria-valuetext", "Year " + i + ": " + t.map(function (x) { return x[0] + " " + x[1]; }).join(", "));
    }
    pick.addEventListener("input", function () { at = +pick.value; say(); });
    return function (r) {
      rows = r; pick.max = r.length; host.style.setProperty("--n", r.length);
      while (host.children.length > r.length) host.removeChild(host.lastChild);
      while (host.children.length < r.length) host.appendChild(document.createElement("i"));
      r.forEach(function (x, k) { host.children[k].style.cssText = "--a:" + x.a.toFixed(4) + ";--b:" + x.b.toFixed(4); });
      put("last-year", "Year " + r.length); say();
    };
  }
  function table(rows) { $("schedule").innerHTML = rows.map(function (r, i) { return "<tr><th scope=row>" + (i + 1) + "</th>" + r.map(function (c) { return "<td>" + formatInr(c) + "</td>"; }).join("") + "</tr>"; }).join(""); }

  if (kind === "emi") {
    var amt = pair(mix(amount(2500000, 10000, 100000000), { box: "input-amount-val", slider: "slider-amount" })),
      rt = pair(mix(rate(8.5), { box: "input-rate-val", slider: "slider-rate" })),
      yr = pair(mix(years(20, 30), { box: "input-tenure-val", slider: "slider-tenure" }));
    var show = ribs(function (x) { return [["Interest", formatInr(x.interest)], ["Loan repaid", formatInr(x.principal)], ["Still to repay", formatInr(x.left)]]; });
    draw = function () {
      var p = amt.value, c = calculateEmi(p, rt.value, yr.value);
      put("res-emi", formatInr(c.emi)); put("res-principal", formatInr(p)); put("res-interest", formatInr(c.interest)); put("res-total", formatInr(c.total));
      put("res-share", c.interestPct.toFixed(1) + "% of all you pay");
      $("bar").style.transform = "scaleX(" + (c.principalPct / 100).toFixed(4) + ")";
      var left = p, r = rt.value / 12 / 100, rows = [];
      for (var y = 1; y <= yr.value; y++) {
        var it = 0, pr = 0;
        for (var m = 0; m < 12; m++) { var i = left * r, k = Math.min(left, c.emi - i); it += i; pr += k; left -= k; }
        if (y === yr.value) left = 0;
        rows.push({ interest: it, principal: pr, left: left, a: it + pr > 0 ? pr / (it + pr) : 0, b: 1 });
      }
      show(rows); table(rows.map(function (x) { return [x.principal, x.interest, x.left]; }));
      var h = 0; while (h < rows.length && rows[h].principal < rows[h].interest) h++;
      put("turn", !p ? "" : h === 0 ? "You repay more loan than interest from the very first year." : h >= rows.length ? "" : "Until year " + (h + 1) + ", more of each year goes to interest than to the loan itself.");
    };
    presets([amt, rt, yr]);
  }

  if (kind === "sip") {
    var mon = pair(mix(amount(10000, 100, 10000000), { box: "input-monthly-val", slider: "slider-monthly" })),
      ret = pair(mix(rate(12), { box: "input-return-val", slider: "slider-return" })),
      per = pair(mix(years(10, 40), { box: "input-tenure-val", slider: "slider-tenure" }));
    var grow = ribs(function (x) { return [["You put in", formatInr(x.paid)], ["Growth", formatInr(x.value - x.paid)], ["Value", formatInr(x.value)]]; });
    draw = function () {
      var c = calculateSip(mon.value, ret.value, per.value), top = c.corpus || 1;
      put("res-corpus", formatInr(c.corpus)); put("res-invested", formatInr(c.invested)); put("res-gain", formatInr(c.gain));
      put("res-multiplier", c.multiplier.toFixed(2) + " times"); put("res-share", c.returnsPct.toFixed(1) + "% of the total");
      $("bar").style.transform = "scaleX(" + (c.investedPct / 100).toFixed(4) + ")";
      c.rows.forEach(function (x) { x.b = Math.max(.012, x.value / top); x.a = x.value ? x.paid / x.value : 0; });
      grow(c.rows); table(c.rows.map(function (x) { return [x.paid, x.value - x.paid, x.value]; }));
      var h = 0; while (h < c.rows.length && c.rows[h].value - c.rows[h].paid <= c.rows[h].paid) h++;
      put("turn", h < c.rows.length ? "By year " + (h + 1) + ", growth is more than everything you have put in." : "At this rate, what you put in is still the larger part after " + per.fmt(per.value) + ".");
    };
    presets([mon, ret, per]);
  }

  if (kind === "tax") {
    var fy = "2026-27", salaried = true, side = "new", deds = { c80: 150000, d80: 25000, s24: 0, nps: 0 };
    var gross = pair({ box: "input-gross-val", slider: "slider-gross", value: 1500000, fmt: formatInr, live: function (v) { return Math.max(0, Math.min(100000000, v)); }, done: function (v) { return Math.max(0, Math.min(100000000, v)); } });
    var group = function (q, fn) { all(q).forEach(function (b) { b.addEventListener("click", function () { all(q).forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); }); fn(b); draw(); }); }); };
    group("[data-fy]", function (b) { fy = b.getAttribute("data-fy"); });
    group("[data-work]", function (b) { salaried = b.getAttribute("data-work") === "salaried"; });
    group("[data-side]", function (b) { side = b.getAttribute("data-side"); });
    [["c80", "input-80c-val", 150000], ["d80", "input-80d-val", 100000], ["s24", "input-24b-val", 200000], ["nps", "input-nps-val", 50000]].forEach(function (d) {
      var box = $(d[1]);
      box.addEventListener("focus", function () { setTimeout(function () { box.select(); }, 0); });
      box.addEventListener("input", function () { deds[d[0]] = Math.min(Math.max(0, parseInr(box.value)), d[2]); draw(); });
      box.addEventListener("blur", function () { deds[d[0]] = Math.min(Math.max(0, parseInr(box.value)), d[2]); box.value = formatInr(deds[d[0]]); draw(); });
      box.addEventListener("keydown", function (e) { if (e.key === "Enter") box.blur(); });
    });
    draw = function () {
      var g = gross.value, a = computeRegimeTax(g, fy, true, salaried, {}), b = computeRegimeTax(g, fy, false, salaried, deds);
      var rateOf = function (t) { return (g > 0 ? ((t.totalTax / g) * 100).toFixed(1) : 0) + "% of income, " + formatInr(t.totalTax / 12) + " a month"; };
      put("tax-new-display", formatInr(a.totalTax)); put("tax-new-sub", rateOf(a)); put("tax-old-display", formatInr(b.totalTax)); put("tax-old-sub", rateOf(b));
      var diff = Math.abs(a.totalTax - b.totalTax), newWins = a.totalTax <= b.totalTax;
      $("card-new").classList.toggle("wins", newWins && diff > 0); $("card-old").classList.toggle("wins", !newWins);
      put("verdict", diff === 0 ? "Both regimes come to the same tax" : (newWins ? "The New regime" : "The Old regime") + " costs you less, by");
      put("verdict-by", diff === 0 ? formatInr(a.totalTax) : formatInr(diff));
      var t = side === "new" ? a : b;
      put("res-gross", formatInr(g)); put("res-std-ded", formatInr(t.stdDed)); put("res-other-ded", formatInr(t.totalDeds - t.stdDed)); $("other-ded").hidden = side === "new";
      put("res-taxable", formatInr(t.taxable)); put("res-base", formatInr(t.baseTax)); put("res-rebate", formatInr(t.rebate)); put("res-surcharge", formatInr(t.surcharge)); $("surcharge").hidden = !t.surcharge;
      put("res-cess", formatInr(t.cess)); put("res-total", formatInr(t.totalTax));
      put("slab-title", (side === "new" ? "New" : "Old") + " regime, " + (fy === "2026-27" ? "tax year 2026-27" : "FY " + fy));
      var top = Math.max.apply(null, t.breakdown.map(function (r) { return r.rate; }));
      $("steps").innerHTML = t.breakdown.map(function (r, i) {
        var next = SLAB_WIDTH(t.breakdown, i, r);
        return '<li style="--h:' + (r.rate / top).toFixed(3) + ";--f:" + next.toFixed(4) + '"><i></i><b>' + r.rate + "%</b><span>" + r.label.replace(/ Lakhs/g, " L").replace("–", "to") + "</span><em>" + (r.tax > 0 ? formatInr(r.tax) : "₹0") + "</em></li>";
      }).join("");
      $("slab-table-body").innerHTML = t.breakdown.map(function (r) { return "<tr><th scope=row>" + r.label.replace(/Lakhs/g, "lakh").replace("–", "to") + "</th><td>" + r.rate + "%</td><td>" + (r.amtInSlab > 0 ? formatInr(r.amtInSlab) : "₹0") + "</td><td>" + (r.tax > 0 ? formatInr(r.tax) : "₹0") + "</td></tr>"; }).join("");
    };
    /* how full a step is: 1 when the income goes past it */
    var SLAB_WIDTH = function (rows, i, r) {
      if (r.amtInSlab <= 0) return 0;
      if (i < rows.length - 1 && rows[i + 1].amtInSlab > 0) return 1;
      var n = r.label.match(/[\d.]+/g).map(Number); return n.length < 2 ? Math.min(1, r.amtInSlab / 1000000 + .08) : Math.min(1, r.amtInSlab / ((n[1] - n[0]) * 100000));
    };
  }
  draw();
})();
