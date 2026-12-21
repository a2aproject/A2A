/**
 * Copyright 2026 The Linux Foundation
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

import assert from "node:assert/strict";
import fs from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const {
  REGISTRY_IDS,
  isCuratedRegistry,
  formatSearchSummary,
  parseSafeHttpUrl,
  buildCliCommand,
  truncateText,
  onlyObjects,
  formatScoreBadge,
  matchesNeedle,
  fetchJsonWithTimeout,
  resolveSameOriginUrl,
  resolveLocalArdUrls,
  fetchLocalArdCatalog,
  fetchOraA2aCards,
  postArdSearch,
  resolveHfDisplayUrl,
  renderResults,
  initArdFinder,
} = require("../docs/javascripts/ard-finder.js");

const ROOT_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

function makeMockElement(tag) {
  let textVal = "";
  return {
    tagName: tag.toUpperCase(),
    className: "",
    value: "",
    dataset: {},
    children: [],
    textWrites: [],
    attrs: {},
    listeners: {},
    isConnected: true,
    get textContent() {
      return textVal;
    },
    set textContent(v) {
      textVal = String(v);
      this.textWrites.push(textVal);
      if (!textVal) {
        this.children = [];
      }
    },
    appendChild(child) {
      this.children.push(child);
      return child;
    },
    setAttribute(k, v) {
      this.attrs[k] = v;
    },
    getAttribute(k) {
      return this.attrs[k] ?? null;
    },
    addEventListener(evt, fn) {
      this.listeners[evt] = fn;
    },
  };
}

function findByClass(node, cls, acc = []) {
  if (node.className === cls) acc.push(node);
  for (const child of node.children || []) findByClass(child, cls, acc);
  return acc;
}

function createMockFinderRoot(optionValues, ardUrl, extraPresets = []) {
  const form = makeMockElement("form");
  const select = makeMockElement("select");
  select.options = optionValues.map((value) => ({ value }));
  const queryInput = makeMockElement("input");
  const statusEl = makeMockElement("span");
  const liveEl = makeMockElement("span");
  const resultsEl = makeMockElement("div");
  const root = makeMockElement("div");
  root.dataset.ardUrl = ardUrl;
  root.closest = () => ({ querySelector: () => null });
  root.querySelector = (sel) =>
    ({
      "[data-ard-form]": form,
      "[data-ard-registry]": select,
      "[data-ard-query]": queryInput,
      "[data-ard-status]": statusEl,
      "[data-ard-live]": liveEl,
      "[data-ard-results]": resultsEl,
    })[sel] || null;
  root.querySelectorAll = (sel) =>
    sel === "[data-ard-preset-registry]" ? extraPresets : [];
  return { root, form, select, queryInput, statusEl, liveEl, resultsEl };
}

async function flushMicrotasks() {
  for (let i = 0; i < 10; i += 1) {
    await Promise.resolve();
  }
}

async function withFinderDomGlobals(root, fetchImpl, run) {
  const origDoc = globalThis.document;
  const origWin = globalThis.window;
  const origFetch = globalThis.fetch;
  try {
    globalThis.window = {
      location: {
        href: "https://a2a-protocol.org/latest/topics/agent-directory/",
        origin: "https://a2a-protocol.org",
      },
      setTimeout: globalThis.setTimeout,
      clearTimeout: globalThis.clearTimeout,
    };
    globalThis.document = {
      createElement: makeMockElement,
      querySelectorAll: () => [root],
    };
    globalThis.fetch = fetchImpl;
    return await run();
  } finally {
    globalThis.document = origDoc;
    globalThis.window = origWin;
    globalThis.fetch = origFetch;
  }
}

test("parseSafeHttpUrl allows http/https and rejects unsafe or userinfo URLs", () => {
  assert.equal(
    parseSafeHttpUrl("https://a2a.atlassian.com/.well-known/agent.json"),
    "https://a2a.atlassian.com/.well-known/agent.json",
  );
  assert.equal(parseSafeHttpUrl("http://example.org/card.json"), "http://example.org/card.json");
  for (const bad of [
    "javascript:alert(1)",
    "data:text/html,hi",
    "https://user@evil.example/card.json",
    "https://user:pass@evil.example/card.json",
    "https://example.org/has space",
    "https://example.org/has\n" + "newline",
    "",
    null,
  ]) {
    assert.equal(parseSafeHttpUrl(bad), null, `expected null for ${String(bad)}`);
  }
});

test("buildCliCommand emits cross-shell double-quoted command and rejects unsafe URLs", () => {
  assert.equal(
    buildCliCommand("https://a2a.atlassian.com/.well-known/agent.json"),
    'a2a card get "https://a2a.atlassian.com/.well-known/agent.json"',
  );
  for (const bad of [
    "http://example.org/card.json",
    "https://example.org/card.json?x&calc",
    "https://example.org/card.json?a=1|id",
    "https://example.org/card.json?a=%PATH%",
    "https://example.org/card.json?a=$HOME",
    "https://example.org/card.json?a=a^b",
    "https://example.org/{id}/card.json",
    "https://example.org/agent-\u00e9/card.json",
    "https://user@example.org/card.json",
    "https://example.org/" + "a".repeat(2050),
  ]) {
    assert.equal(buildCliCommand(bad), null, `expected null for ${bad.slice(0, 60)}`);
  }
});

test("every curated Agent Card in docs/ard.json produces a valid CLI copy command", () => {
  const manifest = JSON.parse(
    fs.readFileSync(path.join(ROOT_DIR, "docs", "ard.json"), "utf8"),
  );
  const cards = manifest.entries.filter(
    (e) => e.type === "application/a2a-agent-card+json",
  );
  assert.ok(cards.length > 0);
  for (const card of cards) {
    assert.equal(parseSafeHttpUrl(card.url), card.url);
    const cmd = buildCliCommand(card.url);
    assert.ok(
      cmd && /^a2a card get "https:\/\/[^"]+"$/.test(cmd),
      `expected valid CLI command for ${card.url}, got ${String(cmd)}`,
    );
  }
});

test("truncateText enforces small bounds and avoids splitting UTF-16 surrogates", () => {
  assert.equal(truncateText("  hello  ", 10), "hello");
  for (const n of [0, 1, 2, 3]) {
    const out = truncateText("hello", n);
    assert.ok(Array.from(out).length <= n, `length exceeded for maxLen=${n}: ${out}`);
  }
  const samples = "\u{1F600}".repeat(200);
  const out = truncateText(samples, 120);
  assert.equal(Array.from(out).length, 120);
  assert.ok(out.endsWith("..."));
  assert.doesNotThrow(() => encodeURIComponent(out));
});

test("onlyObjects keeps plain objects and drops arrays, null, and primitives", () => {
  const obj = { displayName: "A" };
  assert.deepEqual(onlyObjects([obj, [], [1, 2], null, "str", 42]), [obj]);
  assert.deepEqual(onlyObjects(null), []);
});

test("matchesNeedle handles mixed-case, multi-word AND tokens, and null input", () => {
  const item = {
    displayName: "AgentBin Echo Agent",
    tags: ["testing", "v1.0"],
  };
  assert.equal(matchesNeedle(item, "Echo Testing"), true);
  assert.equal(matchesNeedle(item, "echo jira"), false);
  assert.equal(matchesNeedle(item, null), true);
  assert.equal(matchesNeedle(item, "   "), true);
});

test("formatScoreBadge handles 2-100 scores and falls back on 0-1 or invalid inputs", () => {
  assert.equal(formatScoreBadge(0.94, "fallback"), "fallback");
  assert.equal(formatScoreBadge(1, "fallback"), "fallback");
  assert.equal(formatScoreBadge(1.1, "fallback"), "fallback");
  assert.equal(formatScoreBadge(1.6, "fallback"), "Score 2");
  assert.equal(formatScoreBadge(0, "fallback"), "fallback");
  assert.equal(formatScoreBadge(2, "fallback"), "Score 2");
  assert.equal(formatScoreBadge(59.4, "fallback"), "Score 59");
  assert.equal(formatScoreBadge(100, "fallback"), "Score 100");
  assert.equal(formatScoreBadge(101, "fallback"), "fallback");
  assert.equal(formatScoreBadge(-0.4, "fallback"), "fallback");
  assert.equal(formatScoreBadge(Number.NaN, "fallback"), "fallback");
  assert.equal(formatScoreBadge(Number.POSITIVE_INFINITY, "fallback"), "fallback");
  assert.equal(formatScoreBadge("50", "fallback"), "fallback");
});

test("fetchOraA2aCards and postArdSearch fail closed on schema drift and untyped items", async () => {
  const origFetch = globalThis.fetch;
  try {
    globalThis.fetch = async () => ({
      ok: true,
      json: async () => ({ error: "schema drift" }),
    });
    await assert.rejects(
      () => fetchOraA2aCards("", new AbortController().signal),
      /Unexpected registry response/,
    );
    await assert.rejects(
      () =>
        postArdSearch(
          "https://ora.ai/api/ard/search",
          "a2a",
          true,
          "ARD match",
          () => "",
          new AbortController().signal,
        ),
      /Unexpected registry response/,
    );

    globalThis.fetch = async () => ({
      ok: true,
      json: async () => ({
        items: [[], { url: "https://example.org/untyped.json" }],
      }),
    });
    const res = await fetchOraA2aCards("", new AbortController().signal);
    assert.equal(res.items.length, 1);
    assert.equal(res.items[0].name, "Unnamed Resource");
    assert.equal(res.items[0].type, "ard-resource");
    assert.equal(res.items[0].cardUrl, "");
  } finally {
    globalThis.fetch = origFetch;
  }
});

test("resolveSameOriginUrl enforces same-origin manifest URLs", () => {
  const origWindow = globalThis.window;
  try {
    globalThis.window = {
      location: {
        href: "https://a2a-protocol.org/latest/topics/agent-directory/",
        origin: "https://a2a-protocol.org",
      },
    };
    assert.equal(
      resolveSameOriginUrl("../../ard.json"),
      "https://a2a-protocol.org/latest/ard.json",
    );
    assert.equal(
      resolveSameOriginUrl("/.well-known/ard.json"),
      "https://a2a-protocol.org/.well-known/ard.json",
    );
    assert.equal(resolveSameOriginUrl("https://evil.example/ard.json"), null);
    assert.equal(resolveSameOriginUrl("https://user@a2a-protocol.org/ard.json"), null);
    assert.equal(resolveSameOriginUrl("javascript:alert(1)"), null);
    assert.equal(resolveSameOriginUrl("data:application/json,{}"), null);

    // resolveLocalArdUrls fails closed (empty list) on missing or cross-origin manifest link
    globalThis.window = {
      location: {
        href: "https://a2a-protocol.org/latest/topics/agent-directory/",
        origin: "https://a2a-protocol.org",
      },
    };
    const crossRoot = {
      dataset: { ardUrl: "https://evil.example/ard.json" },
      closest: () => ({
        querySelector: () => ({ getAttribute: () => "https://evil.example/ard.json" }),
      }),
    };
    assert.deepEqual(resolveLocalArdUrls(crossRoot), []);
  } finally {
    globalThis.window = origWindow;
  }
});

test("fetchLocalArdCatalog filters by type and fails closed when entries is missing", async () => {
  const origWindow = globalThis.window;
  const origFetch = globalThis.fetch;
  try {
    globalThis.window = {
      location: {
        href: "https://a2a-protocol.org/latest/topics/agent-directory/",
        origin: "https://a2a-protocol.org",
      },
    };
    globalThis.fetch = async () => ({
      ok: true,
      json: async () => ({ unexpected: true }),
    });
    await assert.rejects(
      () =>
        fetchLocalArdCatalog(
          ["https://a2a-protocol.org/missing-entries.json"],
          "",
          null,
          new AbortController().signal,
        ),
      /missing entries array/,
    );

    globalThis.fetch = async () => ({
      ok: true,
      json: async () => ({
        entries: [
          {
            displayName: "Echo Card",
            type: "application/a2a-agent-card+json",
            url: "https://example.org/card.json",
            metadata: { curatedListing: true, publisherUrl: "https://example.org" },
          },
          {
            displayName: "CLI Skill",
            type: "application/agent-skills+md",
            url: "https://raw.githubusercontent.com/a2aproject/a2a-cli/main/SKILL.md",
          },
        ],
      }),
    });
    const cardsOnly = await fetchLocalArdCatalog(
      ["https://a2a-protocol.org/ok-catalog.json"],
      "",
      "application/a2a-agent-card+json",
      new AbortController().signal,
    );
    assert.equal(cardsOnly.totalReturned, 1);
    assert.equal(cardsOnly.items.length, 1);
    assert.equal(cardsOnly.items[0].name, "Echo Card");
    assert.equal(cardsOnly.items[0].badge, "Curated Agent Card");
    assert.equal(cardsOnly.items[0].publisherUrl, "https://example.org/");

    const skillsOnly = await fetchLocalArdCatalog(
      ["https://a2a-protocol.org/ok-catalog.json"],
      "",
      "application/agent-skills+md",
      new AbortController().signal,
    );
    assert.equal(skillsOnly.totalReturned, 1);
    assert.equal(skillsOnly.items[0].badge, "Official Coding Skill");
    assert.equal(skillsOnly.items[0].publisherUrl, "");
  } finally {
    globalThis.fetch = origFetch;
    globalThis.window = origWindow;
  }
});

test("renderResults handles safe DOM links, identical-name copy timers, live region, detach, and clipboard failure", async () => {
  const origDoc = globalThis.document;
  const origWin = globalThis.window;
  const origNav = Object.getOwnPropertyDescriptor(globalThis, "navigator");
  const timers = [];
  let nextId = 1;
  try {
    globalThis.document = { createElement: makeMockElement };
    globalThis.window = {
      setTimeout(fn) {
        const id = nextId++;
        timers.push({ id, fn, cancelled: false });
        return id;
      },
      clearTimeout(id) {
        const t = timers.find((x) => x.id === id);
        if (t) t.cancelled = true;
      },
    };
    let shouldReject = false;
    Object.defineProperty(globalThis, "navigator", {
      configurable: true,
      value: {
        clipboard: {
          writeText: () =>
            shouldReject ? Promise.reject(new Error("denied")) : Promise.resolve(),
        },
      },
    });

    const container = makeMockElement("div");
    const statusEl = makeMockElement("span");
    const liveEl = makeMockElement("span");
    statusEl.textContent = "Showing 2 result(s) (from 2 returned by source).";

    renderResults(
      container,
      [
        {
          name: "Unnamed A2A Agent",
          description: "Card 1",
          displayUrl: "https://example.org/a.json",
          cardUrl: "https://example.org/a.json",
          publisherUrl: "https://publisher.example.org",
          type: "application/a2a-agent-card+json",
          badge: "Ora: unverified",
        },
        {
          name: "Unnamed A2A Agent",
          description: "Card 2",
          displayUrl: "https://example.org/b.json",
          cardUrl: "https://example.org/b.json",
          publisherUrl: "javascript:alert(1)",
          type: "application/a2a-agent-card+json",
          badge: "Ora: unverified",
        },
      ],
      statusEl,
      liveEl,
    );

    const links = findByClass(container, "ard-result-card-title");
    assert.equal(links.length, 2);
    assert.equal(links[0].rel, "noopener noreferrer");
    assert.match(links[0].attrs["aria-label"], /\(opens in new tab\)$/);

    const publisherLinks = findByClass(container, "ard-result-card-link");
    assert.equal(publisherLinks.length, 1);
    assert.equal(publisherLinks[0].href, "https://publisher.example.org/");
    assert.equal(publisherLinks[0].rel, "noopener noreferrer");

    const buttons = findByClass(container, "ard-result-card-copy");
    assert.equal(buttons.length, 2);

    // Click card 1, then card 2 before card 1's timer fires
    buttons[0].listeners.click();
    await Promise.resolve();
    buttons[1].listeners.click();
    await Promise.resolve();
    assert.equal(buttons[0].textContent, "Copied!");
    assert.equal(buttons[1].textContent, "Copied!");

    // Card 1 timer fires first: must NOT prematurely restore baseSummary
    timers[0].fn();
    assert.equal(buttons[0].textContent, "Copy a2a card get");
    assert.equal(
      statusEl.textContent,
      "Copied command for Unnamed A2A Agent to clipboard.",
    );

    // Card 2 timer fires: restores baseSummary visually and clears live region instead of re-reading Showing...
    timers[1].fn();
    assert.equal(
      statusEl.textContent,
      "Showing 2 result(s) (from 2 returned by source).",
    );
    assert.equal(liveEl.textContent, "");
    assert.equal(
      liveEl.textWrites.some((msg) => msg.startsWith("Showing 2")),
      false,
    );

    // Clipboard failure keeps fallback command in statusEl after button resets
    shouldReject = true;
    buttons[0].listeners.click();
    await Promise.resolve();
    await Promise.resolve();
    assert.equal(buttons[0].textContent, "Copy failed");
    assert.match(statusEl.textContent, /Clipboard access denied\. Command: a2a card get/);
    timers[2].fn();
    assert.equal(buttons[0].textContent, "Copy a2a card get");
    assert.match(statusEl.textContent, /Clipboard access denied\. Command: a2a card get/);

    // Detached card timer does not clobber a newer search summary
    shouldReject = false;
    statusEl.textContent = "Showing 1 result(s) (from 1 returned by source).";
    buttons[1].listeners.click();
    await Promise.resolve();
    buttons[1].isConnected = false;
    statusEl.textContent = "Showing 6 result(s) (from 6 returned by source).";
    timers[3].fn();
    assert.equal(
      statusEl.textContent,
      "Showing 6 result(s) (from 6 returned by source).",
    );
  } finally {
    globalThis.document = origDoc;
    globalThis.window = origWin;
    if (origNav) {
      Object.defineProperty(globalThis, "navigator", origNav);
    } else {
      delete globalThis.navigator;
    }
  }
});

test("fetchJsonWithTimeout reports timeout error and honors external abort", async () => {
  const origFetch = globalThis.fetch;
  const origSetTimeout = globalThis.setTimeout;
  const origClearTimeout = globalThis.clearTimeout;
  try {
    // 1. Pre-aborted external signal rejects immediately
    const pre = new AbortController();
    pre.abort(new Error("cancelled-early"));
    await assert.rejects(
      () => fetchJsonWithTimeout("https://example.org/x", {}, pre.signal),
      /cancelled-early/,
    );

    // 2. Internal timeout aborts fetch with readable 12s message (pre-headers and mid-body)
    globalThis.setTimeout = (fn) => {
      fn();
      return 1;
    };
    globalThis.clearTimeout = () => {};
    globalThis.fetch = (_url, opts) =>
      new Promise((_resolve, reject) => {
        if (opts.signal.aborted) {
          reject(opts.signal.reason);
        }
      });
    await assert.rejects(
      () => fetchJsonWithTimeout("https://example.org/slow", {}, null),
      /Request timed out after 12s/,
    );

    // 2b. Mid-body timeout after HTTP 200 headers must still surface timeout, not Unexpected JSON response
    let triggerBodyTimeout = null;
    globalThis.setTimeout = (fn) => {
      triggerBodyTimeout = fn;
      return 2;
    };
    globalThis.fetch = async (_url, opts) => ({
      ok: true,
      json: () =>
        new Promise((_resolve, reject) => {
          opts.signal.addEventListener("abort", () => reject(opts.signal.reason));
          triggerBodyTimeout();
        }),
    });
    await assert.rejects(
      () => fetchJsonWithTimeout("https://example.org/slow-body", {}, null),
      /Request timed out after 12s/,
    );
    globalThis.setTimeout = origSetTimeout;
    globalThis.clearTimeout = origClearTimeout;
    // 3. Non-JSON 200 HTML/SyntaxError is normalized cleanly across callers
    globalThis.fetch = async () => ({
      ok: true,
      json: async () => {
        throw new SyntaxError("Unexpected token '<', \"<!DOCTYPE \" is not valid JSON");
      },
    });
    await assert.rejects(
      () => fetchOraA2aCards("", new AbortController().signal),
      /Unexpected JSON response/,
    );
    await assert.rejects(
      () =>
        postArdSearch(
          "https://ora.ai/api/ard/search",
          "a2a",
          true,
          "ARD match",
          () => "",
          new AbortController().signal,
        ),
      /Unexpected JSON response/,
    );
    const origWin = globalThis.window;
    try {
      globalThis.window = {
        location: {
          href: "https://a2a-protocol.org/latest/topics/agent-directory/",
          origin: "https://a2a-protocol.org",
        },
        setTimeout: origSetTimeout,
        clearTimeout: origClearTimeout,
      };
      await assert.rejects(
        () =>
          fetchLocalArdCatalog(
            ["https://a2a-protocol.org/html-error.json"],
            "",
            null,
            new AbortController().signal,
          ),
        /Unexpected JSON response/,
      );
    } finally {
      globalThis.window = origWin;
    }
  } finally {
    globalThis.fetch = origFetch;
    globalThis.setTimeout = origSetTimeout;
    globalThis.clearTimeout = origClearTimeout;
  }
});

test("initArdFinder handles dispatch, silent bootstrap, stale-response suppression, invalid preset abort, and error formatting", async () => {
  const badPreset = makeMockElement("button");
  badPreset.dataset.ardPresetRegistry = "nonexistent";
  const { root, form, select, statusEl, liveEl, resultsEl } =
    createMockFinderRoot(
      ["a2a-curated", "ora-a2a", "ora-search"],
      "https://a2a-protocol.org/init-test-ard.json",
      [badPreset],
    );

  // First initial load hangs until we resolve it manually (to test stale-response suppression)
  let resolveFirst;
  let firstAborted = false;
  let fetchCall = 0;
  const fetchImpl = (_url, opts) => {
    fetchCall += 1;
    if (fetchCall === 1) {
      opts.signal.addEventListener("abort", () => {
        firstAborted = true;
      });
      return new Promise((res) => {
        resolveFirst = () =>
          res({
            ok: true,
            json: async () => ({
              entries: [
                {
                  displayName: "Stale Entry",
                  type: "application/agent-skills+md",
                  url: "https://a2a-protocol.org/stale",
                },
              ],
            }),
          });
      });
    }
    if (fetchCall === 2) {
      return Promise.reject(
        new Error("NetworkError when attempting to fetch resource . "),
      );
    }
    return Promise.resolve({
      ok: true,
      json: async () => ({ items: [] }),
    });
  };

  await withFinderDomGlobals(root, fetchImpl, async () => {
    initArdFinder();
    assert.equal(resultsEl.getAttribute("aria-busy"), "true");
    assert.deepEqual(liveEl.textWrites, []);

    // Trigger a second search (ora-a2a) that fails with a trailing-space-dot error; first request must abort
    select.value = "ora-a2a";
    form.listeners.submit({ preventDefault() {} });
    assert.equal(firstAborted, true);
    await flushMicrotasks();
    assert.equal(resultsEl.getAttribute("aria-busy"), "false");
    assert.equal(statusEl.textContent.includes(" ."), false);
    assert.match(statusEl.textContent, /Registry request failed: NetworkError/);
    assert.equal(liveEl.textContent, statusEl.textContent);

    // Resolving the stale first request must NOT overwrite statusEl
    resolveFirst();
    await flushMicrotasks();
    assert.match(statusEl.textContent, /Registry request failed: NetworkError/);

    // Invalid preset fails closed, preserves select.value, clears resultsEl, sets aria-busy=false
    badPreset.listeners.click();
    assert.equal(select.value, "ora-a2a");
    assert.equal(resultsEl.getAttribute("aria-busy"), "false");
    assert.match(statusEl.textContent, /Unknown ARD registry: nonexistent/);
  });
});

test("agent-directory.md widget options and presets match REGISTRY_IDS", () => {
  const md = fs.readFileSync(
    path.join(ROOT_DIR, "docs", "topics", "agent-directory.md"),
    "utf8",
  );
  const options = Array.from(
    md.matchAll(/<option value="([^"]+)">/g),
    (m) => m[1],
  );
  const presets = Array.from(
    md.matchAll(/data-ard-preset-registry="([^"]+)"/g),
    (m) => m[1],
  );
  assert.deepEqual(options, Array.from(REGISTRY_IDS));
  assert.ok(presets.length > 0);
  for (const preset of presets) {
    assert.ok(
      REGISTRY_IDS.includes(preset),
      `preset ${preset} not in REGISTRY_IDS`,
    );
  }
});

test("resolveHfDisplayUrl prefers hubUrl > appUrl > url and all REGISTRY_IDS dispatch cleanly", async () => {
  assert.equal(
    resolveHfDisplayUrl({
      url: "https://example.org/u",
      metadata: {
        hubUrl: "https://huggingface.co/spaces/a/b",
        appUrl: "https://a-b.hf.space",
      },
    }),
    "https://huggingface.co/spaces/a/b",
  );
  assert.equal(
    resolveHfDisplayUrl({
      url: "https://example.org/u",
      metadata: { appUrl: "https://a-b.hf.space" },
    }),
    "https://a-b.hf.space/",
  );
  assert.equal(
    resolveHfDisplayUrl({ url: "https://example.org/u" }),
    "https://example.org/u",
  );

  const { root, form, select, queryInput, statusEl, liveEl, resultsEl } =
    createMockFinderRoot(
      REGISTRY_IDS,
      "https://a2a-protocol.org/dispatch-all-ard.json",
    );

  const requests = [];
  const fetchImpl = async (url, opts) => {
    requests.push({
      url,
      method: opts.method,
      body: opts.body,
      referrerPolicy: opts.referrerPolicy,
    });
    if (url.endsWith("dispatch-all-ard.json")) {
      return {
        ok: true,
        json: async () => ({
          entries: [
            {
              displayName: "Card",
              type: "application/a2a-agent-card+json",
              url: "https://example.org/card.json",
              metadata: {
                curatedListing: true,
                publisherUrl: "https://example.org",
              },
            },
            {
              displayName: "Skill",
              type: "application/agent-skills+md",
              url: "https://raw.githubusercontent.com/a2aproject/a2a-cli/main/SKILL.md",
            },
          ],
        }),
      };
    }
    if (url.startsWith("https://ora.ai/api/ard/agents")) {
      return {
        ok: true,
        json: async () => ({
          items: [
            {
              displayName: "Ora Card",
              type: "application/a2a-agent-card+json",
              url: "https://example.org/ora.json",
              oraPublisherBinding: "verified",
            },
          ],
        }),
      };
    }
    return {
      ok: true,
      json: async () => ({
        results: [
          {
            displayName: "Hit",
            type: "application/a2a-agent-card+json",
            url: "https://example.org/hit.json",
            score: 59,
          },
        ],
      }),
    };
  };

  const expectedBadges = {
    "a2a-curated": ["Curated Agent Card", "Official Coding Skill"],
    "a2a-curated-cards": ["Curated Agent Card"],
    "a2a-curated-skills": ["Official Coding Skill"],
    "ora-a2a": ["Ora: verified domain"],
    "ora-search": ["Score 59"],
    "hf-discover": ["Score 59"],
  };

  await withFinderDomGlobals(root, fetchImpl, async () => {
    initArdFinder();
    await flushMicrotasks();
    assert.equal(liveEl.textContent, "");

    for (const regId of REGISTRY_IDS) {
      select.value = regId;
      queryInput.value = "";
      form.listeners.submit({ preventDefault() {} });
      await flushMicrotasks();
      assert.doesNotMatch(statusEl.textContent, /Registry request failed/);
      const badges = findByClass(resultsEl, "ard-result-card-badge").map(
        (b) => b.textContent,
      );
      assert.deepEqual(
        badges,
        expectedBadges[regId],
        `bad badges for ${regId}`,
      );
      assert.match(
        statusEl.textContent,
        new RegExp(`^Showing ${expectedBadges[regId].length} result`),
      );
    }

    // Consecutive announced searches clearing liveEl even when summary matches, plus filtered complete-catalog wording
    select.value = "a2a-curated-cards";
    queryInput.value = "card";
    liveEl.textWrites.length = 0;
    form.listeners.submit({ preventDefault() {} });
    await flushMicrotasks();
    assert.match(
      statusEl.textContent,
      /^Showing 1 result\(s\) \(filtered from 1 entries in catalog\)\.$/,
    );

    select.value = "ora-search";
    queryInput.value = "";
    liveEl.textWrites.length = 0;
    form.listeners.submit({ preventDefault() {} });
    await flushMicrotasks();
    form.listeners.submit({ preventDefault() {} });
    await flushMicrotasks();
    assert.deepEqual(liveEl.textWrites, [
      "",
      'Showing 1 result(s) for default query "a2a" (from 1 returned by source).',
      "",
      'Showing 1 result(s) for default query "a2a" (from 1 returned by source).',
    ]);

    const oraPost = requests.find(
      (r) => r.url === "https://ora.ai/api/ard/search",
    );
    const hfPost = requests.find(
      (r) => r.url === "https://huggingface-hf-discover.hf.space/search",
    );
    assert.ok(oraPost && oraPost.method === "POST");
    assert.equal(oraPost.referrerPolicy, "no-referrer");
    assert.deepEqual(JSON.parse(oraPost.body), {
      query: { text: "a2a" },
      pageSize: 20,
    });
    assert.ok(hfPost && hfPost.method === "POST");
    assert.deepEqual(JSON.parse(hfPost.body), { query: { text: "a2a" } });
  });
});

test("formatSearchSummary, select-change local auto-filter, and missing clipboard handling work cleanly", async () => {
  assert.equal(isCuratedRegistry("a2a-curated"), true);
  assert.equal(isCuratedRegistry("a2a-curated-skills"), true);
  assert.equal(isCuratedRegistry("ora-a2a"), false);

  assert.equal(
    formatSearchSummary({
      items: new Array(20),
      totalMatches: 25,
      totalReturned: 30,
      filteredWithinSource: true,
      completeSource: true,
    }),
    "Showing 20 of 25 matching result(s) (filtered from 30 entries in catalog).",
  );
  assert.equal(
    formatSearchSummary({
      items: new Array(50),
      totalMatches: 50,
      totalReturned: 50,
      sourceTotal: 53,
      filteredWithinSource: false,
    }),
    "Showing 50 result(s) (from first 50 of 53 returned by source).",
  );
  assert.equal(
    formatSearchSummary({
      items: new Array(2),
      totalMatches: 2,
      totalReturned: 50,
      sourceTotal: 53,
      filteredWithinSource: true,
    }),
    "Showing 2 result(s) (filtered within first 50 of 53 in source).",
  );

  const { root, form, select, queryInput, statusEl, liveEl, resultsEl } =
    createMockFinderRoot(
      REGISTRY_IDS,
      "https://a2a-protocol.org/change-test-ard.json",
    );

  const fetchedUrls = [];
  const fetchImpl = async (url) => {
    fetchedUrls.push(url);
    return {
      ok: true,
      json: async () => ({
        entries: [
          {
            displayName: "Agent Card One",
            type: "application/a2a-agent-card+json",
            url: "https://example.org/one.json",
            metadata: { curatedListing: true, publisherUrl: "https://example.org" },
          },
          {
            displayName: "Skill One",
            type: "application/agent-skills+md",
            url: "https://raw.githubusercontent.com/a2aproject/agentbridge/main/skills/agentbridge/SKILL.md",
          },
        ],
      }),
    };
  };

  await withFinderDomGlobals(root, fetchImpl, async () => {
    initArdFinder();
    await flushMicrotasks();
    assert.equal(fetchedUrls.length, 1);

    // Switching local curated select immediately filters cached manifest without extra network call
    select.value = "a2a-curated-skills";
    queryInput.value = "";
    select.listeners.change();
    await flushMicrotasks();
    assert.equal(fetchedUrls.length, 1);
    assert.equal(findByClass(resultsEl, "ard-result-card-title")[0].textContent, "Skill One");
    assert.match(liveEl.textContent, /^Showing 1 result\(s\)/);

    // Clearing the query input restores unfiltered local results when a query was active
    select.value = "a2a-curated";
    queryInput.value = "Agent Card One";
    form.listeners.submit({ preventDefault() {} });
    await flushMicrotasks();
    assert.equal(findByClass(resultsEl, "ard-result-card-title").length, 1);

    queryInput.value = "";
    queryInput.listeners.input();
    await flushMicrotasks();
    assert.equal(fetchedUrls.length, 1);
    assert.equal(findByClass(resultsEl, "ard-result-card-title").length, 2);

    // Switching to an external registry does NOT auto-fire a remote request until submit/preset
    const priorStatus = statusEl.textContent;
    select.value = "ora-a2a";
    select.listeners.change();
    await flushMicrotasks();
    assert.equal(fetchedUrls.length, 1);
    assert.equal(statusEl.textContent, priorStatus);

    // Clearing input on external registry does NOT trigger a remote request either
    queryInput.value = "";
    queryInput.listeners.input();
    await flushMicrotasks();
    assert.equal(fetchedUrls.length, 1);
  });

  // Missing navigator.clipboard marks button Unavailable and exposes fallback CLI command
  const origDoc = globalThis.document;
  const origWin = globalThis.window;
  const origNav = Object.getOwnPropertyDescriptor(globalThis, "navigator");
  const timers = [];
  try {
    globalThis.document = { createElement: makeMockElement };
    globalThis.window = {
      setTimeout(fn) {
        timers.push(fn);
        return timers.length;
      },
      clearTimeout() {},
    };
    Object.defineProperty(globalThis, "navigator", {
      configurable: true,
      value: {},
    });
    const container = makeMockElement("div");
    const status = makeMockElement("span");
    const live = makeMockElement("span");
    renderResults(
      container,
      [
        {
          name: "Agent Missing Clipboard",
          displayUrl: "https://example.org/c.json",
          cardUrl: "https://example.org/c.json",
          type: "application/a2a-agent-card+json",
          badge: "Curated Agent Card",
        },
      ],
      status,
      live,
    );
    const copyButton = findByClass(container, "ard-result-card-copy")[0];
    copyButton.listeners.click();
    assert.equal(copyButton.textContent, "Unavailable");
    assert.match(status.textContent, /Clipboard unavailable\. Command: a2a card get/);
    timers[0]();
    assert.equal(copyButton.textContent, "Copy a2a card get");
  } finally {
    globalThis.document = origDoc;
    globalThis.window = origWin;
    if (origNav) {
      Object.defineProperty(globalThis, "navigator", origNav);
    } else {
      delete globalThis.navigator;
    }
  }
});
