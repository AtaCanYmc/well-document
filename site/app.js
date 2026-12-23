/* well-document site interactions: live linter demo, install tabs, copy buttons. */
(function () {
  "use strict";

  var SAMPLES = {
    slop: [
      "# Acme Queue",
      "",
      "Seamless, blazingly fast job processing \u2014 built for scale! \uD83D\uDE80",
      "",
      "Acme Queue is a robust and powerful solution that leverages cutting-edge tech.",
      "Trusted by 10,000 developers worldwide.",
      "",
      "```bash",
      "npm install acme-queue   # code blocks are never flagged: seamless",
      "```",
      "",
      "We avoid words like `seamless` when quoting them as code.",
      "Our style guide bans \"revolutionary\". <!-- well-document-ignore-line -->"
    ].join("\n"),
    clean: [
      "# Acme Queue",
      "",
      "A Redis-backed job queue for Node.js 20+. Retries use exponential backoff",
      "with jitter and move a job to the dead-letter list after 5 attempts.",
      "",
      "## Quick Start",
      "",
      "```bash",
      "npm install acme-queue",
      "REDIS_URL=redis://localhost:6379 npx acme-queue worker",
      "```",
      "",
      "Benchmarks and their reproduction steps are in `bench/README.md`."
    ].join("\n"),
    empty: ""
  };

  var input = document.getElementById("demo-input");
  var results = document.getElementById("demo-results");
  var status = document.getElementById("demo-status");
  var strict = document.getElementById("demo-strict");
  var rules = null;
  var timer = null;

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function render() {
    if (!rules) return;
    var findings = window.WellDocumentLinter.scan(input.value, rules);
    var errors = findings.filter(function (f) { return f.severity === "error"; }).length;
    var warnings = findings.length - errors;
    var failed = errors > 0 || (strict.checked && warnings > 0);

    status.className = "status " + (failed ? "fail" : "pass");
    status.textContent = (failed ? "FAILED" : "PASSED") + ": " + errors + " error(s), " + warnings + " warning(s)";

    results.replaceChildren();
    if (!findings.length) {
      results.appendChild(el("li", "empty", input.value.trim() ? "No findings. This text passes the anti-slop gate." : "Paste Markdown on the left to lint it."));
      return;
    }
    findings.forEach(function (f) {
      var li = el("li", f.severity);
      li.appendChild(el("span", "sev " + (f.severity === "error" ? "sev-err" : "sev-warn"), f.severity));
      li.appendChild(el("span", "rule", f.rule));
      li.appendChild(el("span", "loc", "line " + f.line + ", col " + f.col));
      li.appendChild(el("span", "msg", f.message));
      results.appendChild(li);
    });
  }

  function schedule() {
    clearTimeout(timer);
    timer = setTimeout(render, 120);
  }

  if (input) {
    input.value = SAMPLES.slop;
    input.addEventListener("input", schedule);
    strict.addEventListener("change", render);
    document.querySelectorAll("[data-sample]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        input.value = SAMPLES[btn.getAttribute("data-sample")];
        render();
        input.focus();
      });
    });
    fetch("rules.json")
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (data) { rules = data; render(); })
      .catch(function () {
        status.className = "status fail";
        status.textContent = "Rules unavailable. Build the site with python3 site/build.py and serve _site/ over HTTP.";
      });
  }

  /* Tabs: WAI-ARIA tab pattern with arrow, Home, and End keys. */
  document.querySelectorAll("[data-tabs]").forEach(function (root) {
    var tabs = Array.prototype.slice.call(root.querySelectorAll('[role="tab"]'));
    function select(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
      });
      if (focus) tab.focus();
    }
    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () { select(tab, false); });
      tab.addEventListener("keydown", function (e) {
        var next = null;
        if (e.key === "ArrowRight") next = tabs[(i + 1) % tabs.length];
        else if (e.key === "ArrowLeft") next = tabs[(i - 1 + tabs.length) % tabs.length];
        else if (e.key === "Home") next = tabs[0];
        else if (e.key === "End") next = tabs[tabs.length - 1];
        if (next) { e.preventDefault(); select(next, true); }
      });
    });
    select(tabs[0], false);
  });

  /* Copy buttons copy the visible text of the referenced element. */
  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var text = document.getElementById(btn.getAttribute("data-copy")).textContent.replace(/[ \t]+$/gm, "");
      var done = function () {
        btn.textContent = "Copied";
        btn.classList.add("done");
        setTimeout(function () { btn.textContent = "Copy"; btn.classList.remove("done"); }, 1600);
      };
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(done, function () {});
      } else {
        var ta = document.createElement("textarea");
        ta.value = text;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand("copy"); done(); } catch (err) { /* clipboard unavailable */ }
        document.body.removeChild(ta);
      }
    });
  });
})();
