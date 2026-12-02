// Unit tests for the pure helpers of extension/background.js, run with `node --test tests/`.
// background.js is loaded in a sandbox with a stub `messenger` object: no Thunderbird needed.
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

function loadBackground() {
  const noop = () => {};
  const listener = { addListener: noop, removeListener: noop };
  const messenger = {
    menus: { create: noop, onClicked: listener },
    runtime: { onMessage: listener, getURL: (p) => p },
    notifications: { create: noop },
    downloads: { onChanged: listener },
  };
  const sandbox = { messenger, console, URL, Blob, setTimeout };
  sandbox.globalThis = sandbox;
  vm.createContext(sandbox);
  const src = fs.readFileSync(path.join(__dirname, "..", "extension", "background.js"), "utf8");
  vm.runInContext(src, sandbox, { filename: "background.js" });
  return sandbox;
}

const bg = loadBackground();

test("normSubject strips stacked reply/forward prefixes in several languages", () => {
  assert.equal(bg.normSubject("Re: Fwd: TR: AW: Quarterly report"), "Quarterly report");
  assert.equal(bg.normSubject("RE : Budget"), "Budget");
  assert.equal(bg.normSubject("Report: Q3"), "Report: Q3");
  assert.equal(bg.normSubject(undefined), "");
});

test("slugify removes accents and punctuation and caps the length", () => {
  assert.equal(bg.slugify("Réunion d'équipe : ordre du jour"), "reunion-d-equipe-ordre-du-jour");
  assert.equal(bg.slugify("x".repeat(80)).length, 40);
  assert.equal(bg.slugify("!!!"), "");
});

test("sanitizeFilename keeps names safe on every OS", () => {
  assert.equal(bg.sanitizeFilename('a/b\\c:d*e?"f<g>h|i j.pdf'), "a_b_c_d_e__f_g_h_i_j.pdf");
  assert.equal(bg.sanitizeFilename(""), "file");
});

test("extractText prefers text/plain and falls back to stripped HTML", () => {
  const plain = { contentType: "multipart/alternative", parts: [
    { contentType: "text/plain", body: "plain body" },
    { contentType: "text/html", body: "<p>html body</p>" }] };
  assert.equal(bg.extractText(plain), "plain body");
  const html = { contentType: "text/html", body: "<style>p{}</style><p>One &amp; two</p><div>three</div>" };
  assert.equal(bg.extractText(html), "One & two\nthree");
  assert.equal(bg.extractText({ contentType: "image/png" }), "(no text body found)");
});
