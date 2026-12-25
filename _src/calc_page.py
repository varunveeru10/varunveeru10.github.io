"""The three full calculators. Words live here, the sums live in vb-calc.js."""
from parts import *

FIN = next(a for a in APPS if a["id"] == "finance-calculator")


def pair(box, slider, label, value, lo, hi, step, start, ends):
    return f"""<div class="fld"><div class="fld-top"><label for="{box}">{label}</label><input class="type" id="{box}" type="text" inputmode="decimal" autocomplete="off" value="{value}"></div>
<input class="range" id="{slider}" type="range" min="{lo}" max="{hi}" step="{step}" value="{start}" aria-label="{label}, slider"><p class="ends" aria-hidden="true"><span>{ends[0]}</span><span>{ends[1]}</span></p></div>"""


def chips(items, label):
    return f'<div class="chips" role="group" aria-label="{label}">' + "".join(f'<button type="button" data-preset="{v}" aria-pressed="{"true" if on else "false"}"><b>{t}</b><small>{s}</small></button>' for v, t, s, on in items) + "</div>"


def rows(items):
    return "<dl>" + "".join(f'<div><dt>{k}</dt><dd id="{i}">{v}</dd></div>' for i, k, v in items) + "</dl>"


def machine(kind, preset, fields, head, headid, headval, split, dl, turn, chart_title, legend, cols, start, note):
    """The calculator itself, then a pane where every rib of glass is one year."""
    return f"""<section class="mach" data-full-calc="{kind}"><div class="wrap">
<div class="pane big-calc">{preset}
<div class="calc2"><div class="fields2">{"".join(fields)}</div>
<p class="total"><span>{head}</span><strong id="{headid}">{headval}</strong></p>
<div class="rest"><div class="split" aria-hidden="true"><i id="bar"></i></div>{dl}</div></div></div>
<div class="years {kind}"><div class="years-top"><h2>{chart_title}</h2><p id="turn">{turn}</p></div>
<div class="glasspane"><div id="ribs" aria-hidden="true"></div><input id="year-pick" type="range" min="1" max="{start}" value="{start // 2}" aria-label="Pick a year"></div>
<p class="axis" aria-hidden="true"><span>Year 1</span><span class="key">{"".join(f'<i class="k{n}"></i>{t} ' for n, t in enumerate(legend, 1))}</span><span id="last-year">Year {start}</span></p>
<p id="year-say" class="say"></p>
<details class="sched"><summary>Every year in a table</summary><div class="scroll" tabindex="0" role="region" aria-label="Every year in a table"><table><thead><tr><th scope="col">Year</th>{"".join(f'<th scope="col">{c}</th>' for c in cols)}</tr></thead><tbody id="schedule"></tbody></table></div></details></div>
<p class="fine">{note}</p></div></section>
"""


def how(title, intro, formula, terms, title2, steps):
    t = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in terms)
    s = "".join(f"<li><span>{k}</span><b>{v}</b></li>" for k, v in steps)
    return f"""<section class="how"><div class="wrap duo"><div><h2 class="big">{title}</h2><p class="lede">{intro}</p><p class="formula">{formula}</p><dl class="terms">{t}</dl></div>
<div class="sum"><h3>{title2}</h3><ol>{s}</ol></div></div></section>
"""


def tail(kind, faqs):
    more = [("emi-calculator.html", "EMI calculator", "Home, car and personal loans"), ("sip-calculator.html", "SIP calculator", "What a monthly investment could grow to"),
            ("income-tax-calculator-fy-2026-27.html", "Income tax, FY 2026-27", "New regime or Old, side by side")]
    links = "".join(f'<a href="/{h}"><span><b>{nb(t)}</b><small>{s}</small></span></a>' for h, t, s in more if not h.startswith(kind))
    n = sum(len(g["tools"]) for g in FIN["page"]["groups"])
    app = FIN["page"]
    return f"""<section class="qa" id="faq"><div class="wrap narrow"><h2 class="big">Good to know</h2>{faq(faqs)}</div></section>
<section class="more-calc"><div class="wrap duo" style="{app_vars(FIN)}"><div>{icon(FIN, 88)}<h2 class="big">74 calculators, one app</h2><p class="lede">{e(FIN["summary"])}</p><p class="cta">{play_button(FIN, kind.replace("-", "_") + "_calculator_page")}<a class="btn" href="/{page_file(FIN)}">See the app</a></p></div>
<div class="rows">{links}</div></div></section>
"""


def shell(path, title, desc, h1, lede, body, faqs, kind, name):
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": name, "url": SITE + path, "applicationCategory": "FinanceApplication", "operatingSystem": "Any", "browserRequirements": "Requires JavaScript",
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"}, "description": desc, "publisher": {"@type": "Organization", "name": "VeeBee Code Apps", "url": SITE}},
          ld_faq(faqs), {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE}, {"@type": "ListItem", "position": 2, "name": h1, "item": SITE + path}]}]
    meta = {"path": path, "title": title, "description": desc, "share": f"assets/share/{kind}.jpg", "share_alt": name, "body": "calcpage", "jsonld": ld}
    top = f"""<main id="main"><section class="chead"><div class="wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">{nb(h1)}</span></nav>
<h1>{nb(h1)}</h1><p class="intro">{lede}</p></div></section>
"""
    return meta, head(meta) + header() + top + body + tail(kind, faqs) + "</main>" + footer().replace('<script src="/vb.js" defer></script>', '<script src="/vb.js" defer></script>\n<script src="/vb-calc.js" defer></script>')


# ---------------------------------------------------------------- EMI
def emi():
    faqs = [
        {"q": "What happens to my EMI if my home loan rate changes?", "a": "On a floating-rate home loan, when the benchmark rate goes up or down, lenders usually keep your EMI the same and change how long you pay. You can also ask the bank to keep the tenure and work out a new EMI."},
        {"q": "Does a longer tenure cost more?", "a": "Yes. A longer tenure lowers the EMI, but you borrow the money for more years, so the total interest is much higher. Move the tenure slider and compare the two totals."},
        {"q": "How much can I save by paying a little extra each year?", "a": "Extra payments come straight off the loan, so early ones save the most. Paying one extra EMI a year on a 20-year home loan can shorten it by 3 to 4 years."},
        {"q": "What is the difference between a flat rate and a reducing rate?", "a": "With a flat rate, interest is charged on the full loan for the whole tenure, so the real cost is much higher. With a reducing rate, interest is charged only on what you still owe each month. This calculator uses the reducing rate."},
        {"q": "Why is my bank's EMI slightly different?", "a": "Processing fees, interest for a part month and the way a bank rounds can change it a little."}]
    body = machine("emi", chips([("2500000,8.5,20", "Home loan", "₹25 lakh, 20 years", True), ("1000000,9.2,5", "Car loan", "₹10 lakh, 5 years", False), ("500000,12.5,3", "Personal loan", "₹5 lakh, 3 years", False)], "Examples"),
        [pair("input-amount-val", "slider-amount", "Loan amount", "₹25,00,000", 50000, 10000000, 25000, 2500000, ("₹50,000", "₹1 crore")),
         pair("input-rate-val", "slider-rate", "Interest rate, per year", "8.5%", "1.0", "30.0", 0.1, 8.5, ("1%", "30%")),
         pair("input-tenure-val", "slider-tenure", "Tenure", "20 years", 1, 30, 1, 20, ("1 year", "30 years"))],
        "Your EMI, every month", "res-emi", "₹21,696", True,
        rows([("res-principal", '<i class="k1"></i>The loan', "₹25,00,000"), ("res-interest", '<i class="k2"></i>Interest on top', "₹27,06,939"), ("res-total", "All you pay", "₹52,06,939"), ("res-share", "Interest share", "52.0% of all you pay")]),
        "Until year 13, more of each year goes to interest than to the loan itself.", "Where each year's money goes", ("Loan repaid", "Interest"), ("Loan repaid", "Interest", "Still to repay"), 20,
        "Worked out on a monthly reducing balance. An estimate for planning only, not financial advice.")
    body += how("How an EMI is worked out", "An EMI is one fixed amount every month. Part of it pays the month's interest and the rest comes off the loan. Banks in India use this formula:",
        "EMI = P × r × (1 + r)<sup>n</sup> ÷ ((1 + r)<sup>n</sup> − 1)",
        [("P", "The loan amount"), ("r", "The yearly rate, divided by 12 and by 100"), ("n", "The number of months")], "₹25 lakh at 8.5% for 20 years",
        [("r = 8.5 ÷ 12 ÷ 100", "0.00708333"), ("(1 + r)<sup>240</sup>", "5.4412"), ("Top line: 25,00,000 × r × 5.4412", "96,355"), ("Bottom line: 5.4412 − 1", "4.4412"), ("EMI", "₹21,696"), ("240 months of EMI", "₹52,06,939"), ("Interest: ₹52,06,939 − ₹25,00,000", "₹27,06,939")])
    return shell("emi-calculator.html", "EMI Calculator for Home, Car and Personal Loans | VeeBee", "Work out the monthly EMI and total interest on a home, car or personal loan in India, and see how much of every year goes to interest. Free, no sign-up.",
                 "EMI calculator", "For home, car and personal loans. Slide, or type your own numbers.", body, faqs, "emi", "EMI calculator")


# ---------------------------------------------------------------- SIP
def sip():
    faqs = [
        {"q": "How does a SIP work?", "a": "You invest a fixed amount in a mutual fund on a set date every month. You buy more units when the market is down and fewer when it is up, and the returns stay invested and grow too."},
        {"q": "What return should I assume?", "a": "Over holding periods of 10 to 15 years, the Nifty 50 and Sensex have returned about 11% to 14% a year. For large-cap and diversified equity funds, 10% to 12% is the more careful figure to plan with."},
        {"q": "Are SIP returns guaranteed?", "a": "No. Mutual fund investments are subject to market risks. This is a projection that assumes the same return every year, and real returns go up and down."},
        {"q": "Can I pause or stop a SIP?", "a": "Yes. In open-ended funds you can pause or stop at any time, or redeem your units, subject to any exit load or the ELSS lock-in."},
        {"q": "How are the gains taxed?", "a": "For equity funds, gains on units held for more than 12 months are taxed at 12.5% on the part above ₹1.25 lakh a year. Gains on units held for 12 months or less are taxed at 20%."},
        {"q": "Is a SIP better than a lump sum?", "a": "A SIP takes the timing out of it and builds a habit. A lump sum can do better in a steadily rising market, but it is exposed to all of a fall."},
        {"q": "What is a step-up SIP?", "a": "A SIP that goes up by a set percentage every year, for example 10%, usually as your salary does. Finance Calculator has a step-up SIP calculator."}]
    body = machine("sip", chips([("5000,12,10", "Starter", "₹5,000 for 10 years", False), ("10000,12,10", "Balanced", "₹10,000 for 10 years", True), ("25000,14,15", "Wealth builder", "₹25,000 for 15 years", False)], "Examples"),
        [pair("input-monthly-val", "slider-monthly", "Monthly investment", "₹10,000", 500, 100000, 500, 10000, ("₹500", "₹1 lakh")),
         pair("input-return-val", "slider-return", "Expected return, per year", "12.0%", "1.0", "30.0", 0.1, 12, ("1%", "30%")),
         pair("input-tenure-val", "slider-tenure", "Time", "10 years", 1, 40, 1, 10, ("1 year", "40 years"))],
        "Could grow to", "res-corpus", "₹23,23,391", True,
        rows([("res-invested", '<i class="k1"></i>You put in', "₹12,00,000"), ("res-gain", '<i class="k2"></i>Growth', "₹11,23,391"), ("res-multiplier", "Your money, multiplied", "1.94 times"), ("res-share", "Growth share", "48.4% of the total")]),
        "At this rate, what you put in is still the larger part after 10 years.", "How it builds, year by year", ("You put in", "Growth"), ("You put in", "Growth", "Value"), 10,
        "Assumes you invest at the start of each month and earn the same return every month. Mutual fund investments are subject to market risks. An estimate for planning only, not financial advice.")
    body += how("How SIP growth is worked out", "Every instalment is invested at the start of its month and earns returns from then until the end, so the early ones grow the longest.",
        "M = P × (1 + i) × ((1 + i)<sup>n</sup> − 1) ÷ i",
        [("M", "The value at the end"), ("P", "What you invest every month"), ("i", "The yearly return, divided by 12 and by 100"), ("n", "The number of months")], "₹10,000 a month at 12% for 10 years",
        [("i = 12 ÷ 12 ÷ 100", "0.01"), ("Months: 10 × 12", "120"), ("You put in: 10,000 × 120", "₹12,00,000"), ("1.01<sup>120</sup>", "3.300387"), ("(3.300387 − 1) ÷ 0.01", "230.0387"), ("10,000 × 1.01 × 230.0387", "₹23,23,391"), ("Growth", "₹11,23,391")])
    return shell("sip-calculator.html", "SIP Calculator: What Your Monthly SIP Could Grow To | VeeBee", "See what a monthly mutual fund SIP could grow to, how much of it is your own money and how much is growth, year by year. Free, no sign-up.",
                 "SIP calculator", "What a monthly investment could grow to. Slide, or type your own numbers.", body, faqs, "sip", "SIP calculator")


# ---------------------------------------------------------------- income tax
def tax():
    faqs = [
        {"q": "How much salary is tax free in 2026-27?", "a": "Up to ₹12,75,000 for a salaried person in the New regime. The ₹75,000 standard deduction brings it down to ₹12,00,000 of taxable income, and the Section 87A rebate of up to ₹60,000 clears the tax on that."},
        {"q": "What if my taxable income is just over ₹12 lakh?", "a": "Marginal relief protects you. Your tax before cess cannot be more than the amount you earned above ₹12 lakh. With a taxable income of ₹12,10,000, it is capped at ₹10,000 instead of the ₹61,500 the slabs would give."},
        {"q": "When is the Old regime still better?", "a": "Usually only when your deductions add up to more than about ₹3.75 lakh to ₹4.25 lakh, for example the full 80C, health insurance, NPS and home loan interest together. Type yours in and compare."},
        {"q": "Which deductions does the New regime allow?", "a": "Not 80C, 80D or home loan interest on a house you live in. A salaried person still gets the ₹75,000 standard deduction, and the employer's NPS contribution under Section 80CCD(2) counts."},
        {"q": "Can I switch between the two regimes?", "a": "If you have no business income, you can choose every year when you file your return. With business or professional income, you can switch to the Old regime only once."},
        {"q": "What does this calculator leave out?", "a": "HRA, education loan interest (80E), capital gains and other deductions are not included here. Finance Calculator has separate calculators for HRA exemption and capital gains tax."},
        {"q": "Why do you use the old section numbers?", "a": "The Income-tax Act, 2025 gives the sections new numbers. We use the familiar 1961 numbers, such as 87A, 80C and 80D, because most people know them."}]
    ded = lambda i, t, m, v: f'<div class="ded"><label for="{i}">{t}<small>up to {m}</small></label><input class="type" id="{i}" type="text" inputmode="decimal" autocomplete="off" value="{v}"></div>'
    body = f"""<section class="mach" data-full-calc="tax"><div class="wrap">
<div class="pane big-calc"><div class="picks"><div class="tabs" role="group" aria-label="Tax year"><button type="button" data-fy="2026-27" aria-pressed="true">2026-27</button><button type="button" data-fy="2025-26" aria-pressed="false">2025-26</button><button type="button" data-fy="2024-25" aria-pressed="false">2024-25</button></div>
<div class="tabs" role="group" aria-label="Your work"><button type="button" data-work="salaried" aria-pressed="true">Salaried</button><button type="button" data-work="other" aria-pressed="false">Not salaried</button></div></div>
<div class="calc2 taxcalc"><div class="fields2">{pair("input-gross-val", "slider-gross", "Yearly income, before tax", "₹15,00,000", 300000, 5000000, 25000, 1500000, ("₹3 lakh", "₹50 lakh"))}
<fieldset class="deds"><legend>Your deductions, for the Old regime</legend>{ded("input-80c-val", "80C", "₹1,50,000", "₹1,50,000")}{ded("input-80d-val", "80D, health insurance", "₹1,00,000", "₹25,000")}{ded("input-24b-val", "24(b), home loan interest", "₹2,00,000", "₹0")}{ded("input-nps-val", "80CCD(1B), NPS", "₹50,000", "₹0")}</fieldset></div>
<p class="total"><span id="verdict">The New regime costs you less, by</span><strong id="verdict-by">₹1,05,300</strong></p>
<div class="rest duel"><div class="reg wins" id="card-new"><h2>New regime</h2><strong id="tax-new-display">₹97,500</strong><small id="tax-new-sub">6.5% of income, ₹8,125 a month</small></div><div class="reg" id="card-old"><h2>Old regime</h2><strong id="tax-old-display">₹2,02,800</strong><small id="tax-old-sub">13.5% of income, ₹16,900 a month</small></div></div></div></div>
<div class="years slabs"><div class="years-top"><h2>How the tax adds up</h2><div class="tabs" role="group" aria-label="Regime"><button type="button" data-side="new" aria-pressed="true">New regime</button><button type="button" data-side="old" aria-pressed="false">Old regime</button></div></div>
<p id="slab-title" class="slab-title">New regime, tax year 2026-27</p>
<ul id="steps" class="steps"></ul>
<dl class="bill"><div><dt>Yearly income</dt><dd id="res-gross">₹15,00,000</dd></div><div><dt>Standard deduction</dt><dd id="res-std-ded">₹75,000</dd></div><div id="other-ded" hidden><dt>Your deductions</dt><dd id="res-other-ded">₹0</dd></div><div><dt>Taxable income</dt><dd id="res-taxable">₹14,25,000</dd></div><div><dt>Tax on the slabs</dt><dd id="res-base">₹93,750</dd></div><div><dt>Rebate and relief, Section 87A</dt><dd id="res-rebate">₹0</dd></div><div id="surcharge" hidden><dt>Surcharge</dt><dd id="res-surcharge">₹0</dd></div><div><dt>Cess, 4%</dt><dd id="res-cess">₹3,750</dd></div><div class="sumline"><dt>Tax for the year</dt><dd id="res-total">₹97,500</dd></div></dl>
<details class="sched"><summary>Every slab in a table</summary><div class="scroll" tabindex="0" role="region" aria-label="Every slab in a table"><table><thead><tr><th scope="col">Taxable income</th><th scope="col">Rate</th><th scope="col">Yours in this slab</th><th scope="col">Tax</th></tr></thead><tbody id="slab-table-body"></tbody></table></div></details></div>
<p class="fine">Based on the Income-tax Act, 2025 and the Finance Acts. An estimate for planning only, not tax advice. Please check with a tax professional before you file.</p></div></section>
"""
    body += how("How the New regime works", "Your income is cut into slabs and each slab has its own rate, so a higher rate only touches the money inside that slab. A salaried person takes off a ₹75,000 standard deduction first.",
        "Tax = (slab tax − 87A rebate + surcharge) × 1.04",
        [("Rebate", "Clears the tax when taxable income is ₹12 lakh or less"), ("Surcharge", "Only above ₹50 lakh of taxable income"), ("1.04", "The tax, plus 4% health and education cess")], "A salary of ₹15 lakh in 2026-27",
        [("Taxable: ₹15,00,000 − ₹75,000", "₹14,25,000"), ("First ₹4 lakh at 0%", "₹0"), ("Next ₹4 lakh at 5%", "₹20,000"), ("Next ₹4 lakh at 10%", "₹40,000"), ("Last ₹2,25,000 at 15%", "₹33,750"), ("Tax on the slabs", "₹93,750"), ("Cess, 4%", "₹3,750"), ("Tax for the year", "₹97,500")])
    return shell("income-tax-calculator-fy-2026-27.html", "Income Tax Calculator FY 2026-27: New vs Old Regime | VeeBee", "Compare your income tax in the New and Old regimes for FY 2026-27, with the standard deduction, 87A rebate, marginal relief and 4% cess worked out slab by slab. Free, no sign-up.",
                 "Income tax calculator, FY 2026-27", "New regime or Old: see which one costs you less, and why.", body, faqs, "income-tax", "Income tax calculator, FY 2026-27")


PAGES = [emi, sip, tax]
