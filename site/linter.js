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

  /*
   * Python's str regexes and string methods are Unicode-aware in ways that
   * JavaScript's are not, even with the u flag. These classes reproduce
   * CPython's definitions so both engines read the same text the same way:
   *   \w  str.isalnum() or "_": letters and numbers, but not combining marks
   *   \d  str.isdecimal(): Unicode category Nd, not only ASCII 0-9
   *   \s  str.isspace(): includes \x1c-\x1f and \x85, excludes U+FEFF
   */
  var PY_WORD = "\\p{L}\\p{N}_";
  var PY_DIGIT = "\\p{Nd}";
  var PY_SPACE = "\\t\\n\\v\\f\\r\\x1c-\\x1f \\x85\\xa0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000";
  // str.splitlines() boundaries.
  var LINE_SPLIT_RE = /\r\n|[\n\v\f\r\x1c-\x1e\x85\u2028\u2029]/;
  var LEADING_SPACE_RE = new RegExp("^[" + PY_SPACE + "]+", "u");
  var STRIP_RE = new RegExp("^[" + PY_SPACE + "]+|[" + PY_SPACE + "]+$", "gu");

  var FENCE_RE = new RegExp("^[" + PY_SPACE + "]*(`{3,}|~{3,})", "u");
  var INLINE_CODE_RE = /`[^`\n]*`/g;
  var HTML_COMMENT_RE = /<!--.*?-->/g;

  var BOUNDARY = "(?:(?<=[" + PY_WORD + "])(?![" + PY_WORD + "])|(?<![" + PY_WORD + "])(?=[" + PY_WORD + "]))";
  var NON_BOUNDARY = "(?:(?<=[" + PY_WORD + "])(?=[" + PY_WORD + "])|(?<![" + PY_WORD + "])(?![" + PY_WORD + "]))";
  var OUTSIDE_CLASS = {
    d: "[" + PY_DIGIT + "]", D: "[^" + PY_DIGIT + "]",
    w: "[" + PY_WORD + "]", W: "[^" + PY_WORD + "]",
    s: "[" + PY_SPACE + "]", S: "[^" + PY_SPACE + "]",
    b: BOUNDARY, B: NON_BOUNDARY
  };
  var INSIDE_CLASS = { d: PY_DIGIT, w: PY_WORD, s: PY_SPACE };

  // Rewrite the Unicode-sensitive escapes of an exported Python pattern.
  function translate(pattern) {
    var out = "";
    var inClass = false;
    for (var i = 0; i < pattern.length; i++) {
      var ch = pattern.charAt(i);
      if (ch === "\\" && i + 1 < pattern.length) {
        var esc = pattern.charAt(++i);
        if (!inClass && OUTSIDE_CLASS[esc]) out += OUTSIDE_CLASS[esc];
        else if (inClass && INSIDE_CLASS[esc]) out += INSIDE_CLASS[esc];
        else if (inClass && "DWS".indexOf(esc) !== -1) throw new Error("Unsupported \\" + esc + " inside a character class: " + pattern);
        else out += "\\" + esc;
        continue;
      }
      if (ch === "[" && !inClass) inClass = true;
      else if (ch === "]" && inClass) inClass = false;
      out += ch;
    }
    return out;
  }

  function wordRegex(pattern) {
    return new RegExp("(?<![" + PY_WORD + "-])" + translate(pattern) + "(?![" + PY_WORD + "-])", "giu");
  }

  function compile(rules) {
    return {
      errors: rules.errors.map(wordRegex),
      warnings: rules.warnings.map(wordRegex),
      social: rules.social.map(function (p) { return new RegExp(translate(p), "giu"); }),
      legacy: rules.legacy_exclusions.map(function (p) { return new RegExp(translate(p), "u"); }),
      hype: rules.hype_emojis,
      dashes: rules.long_dashes,
      pictograph: new RegExp(rules.pictograph, "gu"),
      allow: {}
    };
  }

  var SURROGATE_RE = /[\uD800-\uDFFF]/;

  /*
   * Python reports columns in code points; JS strings index UTF-16 units.
   * Returns a function mapping a unit index to a 1-based column. Lines
   * without surrogate pairs map 1:1; others get one prefix table per line,
   * so the cost stays linear however many findings a line has.
   */
  function columnMapper(line) {
    if (!SURROGATE_RE.test(line)) return function (unitIndex) { return unitIndex + 1; };
    var cols = new Uint32Array(line.length + 1);
    var col = 0;
    for (var i = 0; i < line.length; i++) {
      cols[i] = col;
      var code = line.charCodeAt(i);
      if (code >= 0xD800 && code <= 0xDBFF && i + 1 < line.length) {
        var next = line.charCodeAt(i + 1);
        if (next >= 0xDC00 && next <= 0xDFFF) { cols[++i] = col; }
      }
      col++;
    }
    cols[line.length] = col;
    return function (unitIndex) { return cols[unitIndex] + 1; };
  }

  function scan(text, rules) {
    var c = rules._compiled || (rules._compiled = compile(rules));
    var findings = [];
    var fence = null;
    var disabled = false;
    var skipNext = false;
    var lines = text.split(LINE_SPLIT_RE);
    if (lines.length && lines[lines.length - 1] === "") lines.pop();
    var colOf = null;

    function add(line, unitIndex, lineText, severity, rule, message) {
      findings.push({ line: line, col: colOf(unitIndex), severity: severity, rule: rule, message: message });
    }

    for (var i = 0; i < lines.length; i++) {
      var raw = lines[i];
      var n = i + 1;
      var m = FENCE_RE.exec(raw);
      if (fence === null && m) { fence = m[1].charAt(0).repeat(3); continue; }
      if (fence !== null) {
        if (raw.replace(STRIP_RE, "").indexOf(fence) === 0) fence = null;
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
      var isHeading = line.replace(LEADING_SPACE_RE, "").charAt(0) === "#";
      colOf = columnMapper(line);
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
