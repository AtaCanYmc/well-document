/*
 * linter.js - Browser port of scripts/verify-anti-slop.py scan_text().
 *
 * The rule lists are not duplicated here. site/build.py exports them from the
 * Python linter into rules.json, and tests/test_site.py checks that both
 * engines report identical findings on the same corpus.
 *
 * Works as a browser global (window.WellDocumentLinter) and as a CommonJS
 * module for the Node-based parity test.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.WellDocumentLinter = factory();
  }
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  var IGNORE_LINE = "well-document-ignore-line";
  var IGNORE_NEXT = "well-document-ignore-next-line";
  var DISABLE = "well-document-disable";
  var ENABLE = "well-document-enable";

  var FENCE_RE = /^\s*(`{3,}|~{3,})/;
  var INLINE_CODE_RE = /`[^`\n]*`/g;
  var HTML_COMMENT_RE = /<!--.*?-->/g;

  // Python's \w is Unicode-aware; this class matches it for word boundaries.
  var WORD = "\\p{L}\\p{N}\\p{M}_";

  function wordRegex(pattern) {
    return new RegExp("(?<![" + WORD + "-])" + pattern + "(?![" + WORD + "-])", "giu");
  }

  function compile(rules) {
    return {
      errors: rules.errors.map(wordRegex),
      warnings: rules.warnings.map(wordRegex),
      social: rules.social.map(function (p) { return new RegExp(p, "giu"); }),
      legacy: rules.legacy_exclusions.map(function (p) { return new RegExp(p, "u"); }),
      hype: rules.hype_emojis,
      dashes: rules.long_dashes,
      pictograph: new RegExp(rules.pictograph, "gu"),
      allow: {}
    };
  }

  // Python reports columns in code points; JS strings index UTF-16 units.
  function codePointColumn(line, unitIndex) {
    return Array.from(line.slice(0, unitIndex)).length + 1;
  }

  function scan(text, rules) {
    var c = rules._compiled || (rules._compiled = compile(rules));
    var findings = [];
    var fence = null;
    var disabled = false;
    var skipNext = false;
    var lines = text.split(/\r\n|\r|\n/);
    if (lines.length && lines[lines.length - 1] === "") lines.pop();

    function add(line, unitIndex, lineText, severity, rule, message) {
      findings.push({ line: line, col: codePointColumn(lineText, unitIndex), severity: severity, rule: rule, message: message });
    }

    for (var i = 0; i < lines.length; i++) {
      var raw = lines[i];
      var n = i + 1;
      var m = FENCE_RE.exec(raw);
      if (fence === null && m) { fence = m[1].charAt(0).repeat(3); continue; }
      if (fence !== null) {
        if (raw.trim().indexOf(fence) === 0) fence = null;
        continue;
      }
      if (raw.indexOf(DISABLE) !== -1 && raw.indexOf(ENABLE) === -1) { disabled = true; continue; }
      if (raw.indexOf(ENABLE) !== -1) { disabled = false; continue; }
      if (disabled) continue;
      if (skipNext) { skipNext = false; continue; }
      if (raw.indexOf(IGNORE_NEXT) !== -1) { skipNext = true; continue; }
      var lower = raw.toLowerCase();
      if (raw.indexOf(IGNORE_LINE) !== -1 || c.legacy.some(function (rx) { return rx.test(lower); })) continue;

      var line = raw.replace(INLINE_CODE_RE, "").replace(HTML_COMMENT_RE, "");
      var isHeading = line.replace(/^\s+/, "").charAt(0) === "#";
      var hit;

      c.errors.forEach(function (rx) {
        rx.lastIndex = 0;
        while ((hit = rx.exec(line)) !== null) {
          add(n, hit.index, line, "error", "buzzword", "Banned buzzword '" + hit[0] + "'. State the mechanism instead.");
        }
      });
      c.warnings.forEach(function (rx) {
        rx.lastIndex = 0;
        while ((hit = rx.exec(line)) !== null) {
          add(n, hit.index, line, "warning", "filler", "Filler word '" + hit[0] + "'. Replace with a concrete, verifiable property.");
        }
      });
      c.social.forEach(function (rx) {
        rx.lastIndex = 0;
        while ((hit = rx.exec(line)) !== null) {
          add(n, hit.index, line, "warning", "social-proof", "Unverified claim '" + hit[0] + "'. Link the benchmark or remove it.");
        }
      });
      c.dashes.forEach(function (dash) {
        var at = line.indexOf(dash);
        if (at !== -1) add(n, at, line, "error", "long-dash", "Long dash detected. Split into declarative sentences.");
      });
      var hypeAt = {};
      c.hype.forEach(function (emoji) {
        var at = line.indexOf(emoji);
        if (at !== -1) {
          hypeAt[at] = true;
          add(n, at, line, "error", "hype-emoji", "Hype emoji '" + emoji + "' detected.");
        }
      });
      if (!isHeading) {
        c.pictograph.lastIndex = 0;
        while ((hit = c.pictograph.exec(line)) !== null) {
          if (hypeAt[hit.index]) continue;
          add(n, hit.index, line, "warning", "body-emoji", "Emoji '" + hit[0] + "' in body text. Emojis are allowed only on top-level headings.");
          break;
        }
      }
    }
    return findings;
  }

  return { scan: scan };
});
