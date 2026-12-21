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

(function () {
  const MAX_RESULTS = 20;
  const MAX_ORA_A2A_RESULTS = 50;
  const DEFAULT_SEARCH_QUERY = "a2a";
  const MAX_NAME_LEN = 120;
  const MAX_TYPE_LEN = 80;
  const MAX_DESC_LEN = 220;
  const MAX_CLI_URL_LEN = 2048;
  const UNSAFE_URL_CHARS_RE = /[\s\u0000-\u001f\u007f-\u009f]/;
  const UNSAFE_SHELL_CHARS_RE = /[&|<>^%!$`'"\\]/;
  const FETCH_TIMEOUT_MS = 12000;
  const localCatalogCache = new Map();
  const activeControllers = new Map();

  function createEl(tag, className, text) {
    const el = document.createElement(tag);
    if (className) {
      el.className = className;
    }
    if (typeof text === "string") {
      el.textContent = text;
    }
    return el;
  }

  function parseSafeHttpUrl(rawUrl) {
    if (typeof rawUrl !== "string") {
      return null;
    }
    const trimmed = rawUrl.trim();
    if (!trimmed || UNSAFE_URL_CHARS_RE.test(trimmed)) {
      return null;
    }
    try {
      const parsed = new URL(trimmed);
      if (
        (parsed.protocol !== "https:" && parsed.protocol !== "http:") ||
        parsed.username ||
        parsed.password
      ) {
        return null;
      }
      return parsed.href;
    } catch {
      return null;
    }
  }

  function firstSafeHttpUrl(candidates) {
    for (const candidate of candidates) {
      const safe = parseSafeHttpUrl(candidate);
      if (safe) {
        return safe;
      }
    }
    return "";
  }

  function buildCliCommand(rawUrl) {
    const safeHref = parseSafeHttpUrl(rawUrl);
    if (
      !safeHref ||
      !safeHref.startsWith("https://") ||
      safeHref.length > MAX_CLI_URL_LEN ||
      UNSAFE_SHELL_CHARS_RE.test(safeHref)
    ) {
      return null;
    }
    return 'a2a card get "' + safeHref + '"';
  }

  function safeString(val, fallback) {
    return typeof val === "string" ? val : fallback || "";
  }

  function firstString(candidates, fallback) {
    for (const candidate of candidates) {
      if (typeof candidate === "string" && candidate.trim()) {
        return candidate;
      }
    }
    return fallback || "";
  }

  function truncateText(val, maxLen) {
    if (maxLen <= 0) {
      return "";
    }
    const trimmed = typeof val === "string" ? val.trim() : "";
    const chars = Array.from(trimmed);
    if (chars.length <= maxLen) {
      return trimmed;
    }
    if (maxLen <= 3) {
      return chars.slice(0, maxLen).join("");
    }
    return chars.slice(0, maxLen - 3).join("") + "...";
  }

  function joinStrings(arr) {
    if (!Array.isArray(arr)) {
      return "";
    }
    return arr.filter((v) => typeof v === "string").join(" ");
  }

  function formatScoreBadge(score, fallbackBadge) {
    if (typeof score !== "number" || !Number.isFinite(score)) {
      return fallbackBadge;
    }
    const rounded = Math.round(score);
    if (rounded < 2 || rounded > 100) {
      return fallbackBadge;
    }
    return "Score " + rounded;
  }

  function matchesNeedle(item, needle) {
    const tokens = safeString(needle).toLowerCase().split(/\s+/).filter(Boolean);
    if (!tokens.length) {
      return true;
    }
    const hay = [
      safeString(item.displayName),
      safeString(item.description),
      safeString(item.url),
      safeString(item.identifier),
      safeString(item.type),
      joinStrings(item.tags),
      joinStrings(item.capabilities),
      joinStrings(item.representativeQueries),
    ]
      .join(" ")
      .toLowerCase();
    return tokens.every((token) => hay.includes(token));
  }

  function onlyObjects(arr) {
    return Array.isArray(arr)
      ? arr.filter(
          (item) => item && typeof item === "object" && !Array.isArray(item),
        )
      : [];
  }

  async function fetchJsonWithTimeout(url, options, externalSignal) {
    const controller = new AbortController();
    const timeoutSecs = Math.round(FETCH_TIMEOUT_MS / 1000);
    const timer = setTimeout(() => {
      controller.abort(
        new Error("Request timed out after " + timeoutSecs + "s"),
      );
    }, FETCH_TIMEOUT_MS);

    const onExternalAbort = () => {
      controller.abort(externalSignal.reason);
    };
    if (externalSignal) {
      if (externalSignal.aborted) {
        clearTimeout(timer);
        throw externalSignal.reason || new DOMException("Aborted", "AbortError");
      }
      externalSignal.addEventListener("abort", onExternalAbort, { once: true });
    }

    try {
      const resp = await fetch(url, {
        referrerPolicy: "no-referrer",
        ...options,
        signal: controller.signal,
      });
      if (!resp.ok) {
        throw new Error("HTTP " + resp.status);
      }
      let parsed;
      try {
        parsed = await resp.json();
      } catch (parseErr) {
        if (controller.signal.aborted) {
          throw controller.signal.reason || parseErr;
        }
        if (parseErr && parseErr.name === "AbortError") {
          throw parseErr;
        }
        throw new Error("Unexpected JSON response");
      }
      if (!parsed || typeof parsed !== "object") {
        throw new Error("Unexpected JSON response");
      }
      return parsed;
    } finally {
      clearTimeout(timer);
      if (externalSignal) {
        externalSignal.removeEventListener("abort", onExternalAbort);
      }
    }
  }

  async function fetchLocalArdCatalog(
    ardUrls,
    filterQuery,
    typeFilter,
    signal,
  ) {
    const resolvedUrls = ardUrls.map(
      (candidate) => new URL(candidate, window.location.href).href,
    );
    let entries = null;
    for (const resolvedUrl of resolvedUrls) {
      if (localCatalogCache.has(resolvedUrl)) {
        entries = localCatalogCache.get(resolvedUrl);
        break;
      }
    }
    let lastErr = null;
    if (!entries) {
      for (const resolvedUrl of resolvedUrls) {
        try {
          const data = await fetchJsonWithTimeout(
            resolvedUrl,
            { method: "GET", headers: { Accept: "application/json" } },
            signal,
          );
          if (!Array.isArray(data.entries)) {
            throw new Error("ARD manifest missing entries array");
          }
          entries = onlyObjects(data.entries);
          localCatalogCache.set(resolvedUrl, entries);
          break;
        } catch (err) {
          if (signal && signal.aborted) {
            throw err;
          }
          lastErr = err;
        }
      }
    }
    if (!entries) {
      throw lastErr || new Error("Unable to load ARD catalog");
    }

    const needle = filterQuery.trim().toLowerCase();
    const typeEntries = typeFilter
      ? entries.filter((entry) => entry.type === typeFilter)
      : entries;
    const filtered = typeEntries.filter((entry) => matchesNeedle(entry, needle));

    return {
      totalMatches: filtered.length,
      totalReturned: typeEntries.length,
      effectiveQuery: "",
      filteredWithinSource: Boolean(needle),
      completeSource: true,
      items: filtered.slice(0, MAX_RESULTS).map((entry) => {
        const entryType = firstString([entry.type], "ard-resource");
        const isCurated = Boolean(
          entry.metadata && entry.metadata.curatedListing === true,
        );
        let badge = isCurated ? "Curated Resource" : "Official Resource";
        if (entryType === "application/a2a-agent-card+json") {
          badge = isCurated ? "Curated Agent Card" : "Official Agent Card";
        } else if (entryType === "application/agent-skills+md") {
          badge = isCurated
            ? "Coding Skill (SKILL.md)"
            : "Official Coding Skill";
        }
        return {
          name: firstString(
            [entry.displayName, entry.identifier],
            "Unnamed Resource",
          ),
          description: safeString(entry.description),
          displayUrl: firstSafeHttpUrl([entry.url]),
          cardUrl:
            entryType === "application/a2a-agent-card+json"
              ? firstSafeHttpUrl([entry.url])
              : "",
          publisherUrl: firstSafeHttpUrl([
            entry.metadata && entry.metadata.publisherUrl,
          ]),
          type: entryType,
          badge,
        };
      }),
    };
  }

  async function fetchOraA2aCards(filterQuery, signal) {
    const filterExpr = "type = 'application/a2a-agent-card+json'";
    const url =
      "https://ora.ai/api/ard/agents?filter=" +
      encodeURIComponent(filterExpr) +
      "&pageSize=" +
      MAX_ORA_A2A_RESULTS;
    const data = await fetchJsonWithTimeout(
      url,
      { method: "GET", headers: { Accept: "application/json" } },
      signal,
    );
    if (!Array.isArray(data.items)) {
      throw new Error("Unexpected registry response");
    }
    const items = onlyObjects(data.items);
    const needle = filterQuery.trim().toLowerCase();
    const filtered = items.filter((item) => matchesNeedle(item, needle));
    const sourceTotal =
      typeof data.total === "number" &&
      Number.isInteger(data.total) &&
      data.total > items.length
        ? data.total
        : 0;

    return {
      totalMatches: filtered.length,
      totalReturned: items.length,
      sourceTotal,
      effectiveQuery: "",
      filteredWithinSource: Boolean(needle),
      items: filtered.slice(0, MAX_ORA_A2A_RESULTS).map((item) => {
        let badge = "Ora: binding unknown";
        if (item.oraPublisherBinding === "verified") {
          badge = "Ora: verified domain";
        } else if (item.oraPublisherBinding === "unverified") {
          badge = "Ora: unverified";
        }
        const isCard = item.type === "application/a2a-agent-card+json";
        const entryType = firstString([item.type], "ard-resource");
        const safeUrl = firstSafeHttpUrl([item.url]);
        return {
          name: firstString(
            [item.displayName, item.identifier],
            isCard ? "Unnamed A2A Agent" : "Unnamed Resource",
          ),
          description: firstString(
            [item.description],
            isCard ? "A2A Agent Card." : "",
          ),
          displayUrl: safeUrl,
          cardUrl: isCard ? safeUrl : "",
          publisherUrl: firstSafeHttpUrl([
            item.metadata && item.metadata.publisherUrl,
          ]),
          type: entryType,
          badge,
        };
      }),
    };
  }

  async function postArdSearch(
    endpoint,
    query,
    includePageSize,
    fallbackBadge,
    resolveDisplayUrl,
    signal,
  ) {
    const trimmed = query.trim();
    const q = trimmed || DEFAULT_SEARCH_QUERY;
    const payload = includePageSize
      ? { query: { text: q }, pageSize: MAX_RESULTS }
      : { query: { text: q } };
    const data = await fetchJsonWithTimeout(
      endpoint,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify(payload),
      },
      signal,
    );
    if (!Array.isArray(data.results)) {
      throw new Error("Unexpected registry response");
    }
    const results = onlyObjects(data.results);
    return {
      totalMatches: results.length,
      totalReturned: results.length,
      effectiveQuery: trimmed ? "" : q,
      items: results.slice(0, MAX_RESULTS).map((item) => ({
        name: firstString(
          [item.displayName, item.identifier],
          "Unnamed Resource",
        ),
        description: safeString(item.description),
        displayUrl: resolveDisplayUrl(item),
        cardUrl:
          item.type === "application/a2a-agent-card+json"
            ? firstSafeHttpUrl([item.url])
            : "",
        publisherUrl: firstSafeHttpUrl([
          item.metadata && item.metadata.publisherUrl,
        ]),
        type: firstString([item.type], "ard-resource"),
        badge: formatScoreBadge(item.score, fallbackBadge),
      })),
    };
  }

  function resolveHfDisplayUrl(item) {
    const meta =
      item.metadata && typeof item.metadata === "object" ? item.metadata : null;
    return firstSafeHttpUrl([
      meta && meta.hubUrl,
      meta && meta.appUrl,
      item.url,
    ]);
  }

  function createCopyButton(cliCmd, safeName, setCopyStatus, restoreCopyStatus) {
    const copyButton = createEl(
      "button",
      "ard-result-card-copy",
      "Copy a2a card get",
    );
    copyButton.type = "button";
    copyButton.title = cliCmd;
    const defaultCopyAria = "Copy a2a card get command for " + safeName;
    copyButton.setAttribute("aria-label", defaultCopyAria);
    let resetTimer = null;

    const scheduleReset = (delayMs, restoreStatus, token) => {
      if (resetTimer !== null) {
        window.clearTimeout(resetTimer);
      }
      resetTimer = window.setTimeout(() => {
        resetTimer = null;
        if (!copyButton.isConnected) {
          return;
        }
        copyButton.textContent = "Copy a2a card get";
        copyButton.setAttribute("aria-label", defaultCopyAria);
        if (restoreStatus) {
          restoreCopyStatus(token);
        }
      }, delayMs);
    };

    const showFeedback = (label, ariaLabel, visualMsg, liveMsg, delayMs, restore) => {
      copyButton.textContent = label;
      copyButton.setAttribute("aria-label", ariaLabel);
      const token = setCopyStatus(visualMsg, liveMsg);
      scheduleReset(delayMs, restore, token);
    };

    copyButton.addEventListener("click", () => {
      if (!navigator.clipboard || !navigator.clipboard.writeText) {
        showFeedback(
          "Unavailable",
          "Clipboard unavailable for " + safeName,
          "Clipboard unavailable. Command: " + cliCmd,
          "Clipboard unavailable.",
          2200,
          false,
        );
        return;
      }
      navigator.clipboard
        .writeText(cliCmd)
        .then(() => {
          if (!copyButton.isConnected) {
            return;
          }
          showFeedback(
            "Copied!",
            "Copied! Command for " + safeName,
            "Copied command for " + safeName + " to clipboard.",
            "Copied CLI command for " + safeName + ".",
            1600,
            true,
          );
        })
        .catch(() => {
          if (!copyButton.isConnected) {
            return;
          }
          showFeedback(
            "Copy failed",
            "Copy failed for " + safeName,
            "Clipboard access denied. Command: " + cliCmd,
            "Clipboard access denied.",
            2200,
            false,
          );
        });
    });

    return copyButton;
  }

  function buildResultCard(item, setCopyStatus, restoreCopyStatus) {
    const card = createEl("article", "ard-result-card");
    const safeName = truncateText(item.name, MAX_NAME_LEN) || "Unnamed Resource";
    const safeType = truncateText(item.type, MAX_TYPE_LEN) || "ard-resource";

    const header = createEl("div", "ard-result-card-header");
    const safeDisplayUrl = parseSafeHttpUrl(item.displayUrl);
    if (safeDisplayUrl) {
      const titleLink = createEl("a", "ard-result-card-title", safeName);
      titleLink.href = safeDisplayUrl;
      titleLink.target = "_blank";
      titleLink.rel = "noopener noreferrer";
      titleLink.setAttribute("aria-label", safeName + " (opens in new tab)");
      header.appendChild(titleLink);
    } else {
      header.appendChild(createEl("span", "ard-result-card-title", safeName));
    }

    if (item.badge) {
      header.appendChild(
        createEl("span", "ard-result-card-badge", item.badge),
      );
    }
    card.appendChild(header);

    const desc = truncateText(item.description, MAX_DESC_LEN);
    if (desc) {
      card.appendChild(createEl("p", "ard-result-card-desc", desc));
    }

    const meta = createEl("div", "ard-result-card-meta");
    meta.appendChild(createEl("code", "ard-result-card-type", safeType));

    const actions = createEl("div", "ard-result-card-actions");
    const safePublisherUrl = parseSafeHttpUrl(item.publisherUrl);
    if (safePublisherUrl) {
      const publisherLink = createEl("a", "ard-result-card-link", "Publisher");
      publisherLink.href = safePublisherUrl;
      publisherLink.target = "_blank";
      publisherLink.rel = "noopener noreferrer";
      publisherLink.setAttribute(
        "aria-label",
        "Publisher website for " + safeName + " (opens in new tab)",
      );
      actions.appendChild(publisherLink);
    }

    const cliCmd = buildCliCommand(item.cardUrl);
    if (cliCmd) {
      actions.appendChild(
        createCopyButton(cliCmd, safeName, setCopyStatus, restoreCopyStatus),
      );
    }
    if (actions.children.length) {
      meta.appendChild(actions);
    }

    card.appendChild(meta);
    return card;
  }

  function renderResults(container, items, statusEl, liveEl) {
    container.textContent = "";
    const baseSummary = statusEl ? statusEl.textContent || "" : "";
    let copyStatusSeq = 0;
    if (!items.length) {
      container.appendChild(
        createEl(
          "p",
          "ard-finder-empty",
          "No matching resources were returned for this query.",
        ),
      );
      return;
    }

    const setCopyStatus = (visualMsg, liveMsg) => {
      copyStatusSeq += 1;
      if (statusEl) {
        statusEl.textContent = visualMsg;
      }
      if (liveEl) {
        liveEl.textContent = liveMsg || "";
      }
      return copyStatusSeq;
    };
    const restoreCopyStatus = (token) => {
      if (statusEl && statusEl.isConnected && token === copyStatusSeq) {
        statusEl.textContent = baseSummary;
        if (liveEl && liveEl.isConnected) {
          liveEl.textContent = "";
        }
      }
    };

    const grid = createEl("div", "ard-finder-grid");
    items.forEach((item) => {
      grid.appendChild(buildResultCard(item, setCopyStatus, restoreCopyStatus));
    });

    container.appendChild(grid);
  }

  function cleanupDetachedControllers() {
    activeControllers.forEach((controller, root) => {
      if (!root.isConnected) {
        controller.abort();
        activeControllers.delete(root);
      }
    });
  }

  function resolveSameOriginUrl(rawUrl) {
    if (typeof rawUrl !== "string" || !rawUrl.trim()) {
      return null;
    }
    const trimmed = rawUrl.trim();
    if (!trimmed || UNSAFE_URL_CHARS_RE.test(trimmed)) {
      return null;
    }
    try {
      const resolved = new URL(trimmed, window.location.href);
      if (
        (resolved.protocol !== "https:" && resolved.protocol !== "http:") ||
        resolved.origin !== window.location.origin ||
        resolved.username ||
        resolved.password
      ) {
        return null;
      }
      return resolved.href;
    } catch {
      return null;
    }
  }

  function resolveLocalArdUrls(root) {
    const seen = new Set();
    const urls = [];
    const addCandidate = (raw) => {
      const href = resolveSameOriginUrl(raw);
      if (href && !seen.has(href)) {
        seen.add(href);
        urls.push(href);
      }
    };

    if (root.dataset.ardUrl) {
      addCandidate(root.dataset.ardUrl);
    }
    const article = root.closest("article") || document;
    const manifestLink = article.querySelector("a[data-ard-manifest]");
    if (manifestLink && manifestLink.getAttribute("href")) {
      addCandidate(manifestLink.getAttribute("href"));
    }
    return urls;
  }

  const REGISTRY_HANDLERS = Object.freeze({
    "a2a-curated": ({ ardUrls, query, signal }) =>
      fetchLocalArdCatalog(ardUrls, query, null, signal),
    "a2a-curated-cards": ({ ardUrls, query, signal }) =>
      fetchLocalArdCatalog(
        ardUrls,
        query,
        "application/a2a-agent-card+json",
        signal,
      ),
    "a2a-curated-skills": ({ ardUrls, query, signal }) =>
      fetchLocalArdCatalog(ardUrls, query, "application/agent-skills+md", signal),
    "ora-a2a": ({ query, signal }) => fetchOraA2aCards(query, signal),
    "ora-search": ({ query, signal }) =>
      postArdSearch(
        "https://ora.ai/api/ard/search",
        query,
        true,
        "ARD match",
        (item) => firstSafeHttpUrl([item.url]),
        signal,
      ),
    "hf-discover": ({ query, signal }) =>
      postArdSearch(
        "https://huggingface-hf-discover.hf.space/search",
        query,
        false,
        "HF match",
        resolveHfDisplayUrl,
        signal,
      ),
  });
  const REGISTRY_IDS = Object.freeze(Object.keys(REGISTRY_HANDLERS));

  function isCuratedRegistry(registryId) {
    return (
      typeof registryId === "string" &&
      (registryId === "a2a-curated" || registryId.startsWith("a2a-curated-"))
    );
  }

  function formatSearchSummary(payload) {
    const shown = payload.items.length;
    const totalMatches =
      typeof payload.totalMatches === "number" ? payload.totalMatches : shown;
    const countPhrase =
      totalMatches > shown
        ? "Showing " +
          shown +
          " of " +
          totalMatches +
          (payload.filteredWithinSource ? " matching result(s)" : " result(s)")
        : "Showing " + shown + " result(s)";
    const queryNote = payload.effectiveQuery
      ? ' for default query "' + payload.effectiveQuery + '"'
      : "";
    const hasSourceTotal =
      typeof payload.sourceTotal === "number" &&
      payload.sourceTotal > payload.totalReturned;
    const sourceSpan = hasSourceTotal
      ? "first " + payload.totalReturned + " of " + payload.sourceTotal
      : String(payload.totalReturned);

    let sourceNote =
      " (from " +
      (hasSourceTotal ? sourceSpan : payload.totalReturned) +
      " returned by source).";
    if (payload.filteredWithinSource) {
      sourceNote = payload.completeSource
        ? " (filtered from " + payload.totalReturned + " entries in catalog)."
        : " (filtered within " +
          (hasSourceTotal
            ? sourceSpan + " in source"
            : "first " + payload.totalReturned + " returned by source") +
          ").";
    }
    return countPhrase + queryNote + sourceNote;
  }

  function initArdFinder() {
    cleanupDetachedControllers();
    const roots = document.querySelectorAll(
      "[data-ard-finder]:not([data-ard-ready])",
    );

    roots.forEach((root) => {
      const form = root.querySelector("[data-ard-form]");
      const registrySelect = root.querySelector("[data-ard-registry]");
      const queryInput = root.querySelector("[data-ard-query]");
      const statusEl = root.querySelector("[data-ard-status]");
      const liveEl = root.querySelector("[data-ard-live]");
      const resultsEl = root.querySelector("[data-ard-results]");
      if (
        !form ||
        !registrySelect ||
        !queryInput ||
        !statusEl ||
        !resultsEl
      ) {
        return;
      }

      root.dataset.ardReady = "true";
      registrySelect.value = "a2a-curated";
      const ardUrls = resolveLocalArdUrls(root);
      const presetButtons = Array.from(
        root.querySelectorAll("[data-ard-preset-registry]"),
      );

      let requestSeq = 0;
      let lastSubmittedQuery = "";

      function setStatus(visualMsg, announceLive) {
        statusEl.textContent = visualMsg;
        if (liveEl && announceLive) {
          liveEl.textContent = visualMsg;
        }
      }

      async function runSearch(searchOpts) {
        const announceLive = Boolean(searchOpts && searchOpts.announce);
        const prev = activeControllers.get(root);
        if (prev) {
          prev.abort();
        }
        const controller = new AbortController();
        activeControllers.set(root, controller);
        requestSeq += 1;
        const seq = requestSeq;

        const registry = registrySelect.value;
        const query = queryInput.value || "";
        lastSubmittedQuery = query.trim();
        resultsEl.setAttribute("aria-busy", "true");
        if (announceLive && liveEl) {
          liveEl.textContent = "";
        }
        setStatus("Querying ARD source...", false);
        resultsEl.textContent = "";

        try {
          const handler = Object.prototype.hasOwnProperty.call(
            REGISTRY_HANDLERS,
            registry,
          )
            ? REGISTRY_HANDLERS[registry]
            : null;
          if (!handler) {
            throw new Error("Unknown ARD registry: " + registry);
          }
          const payload = await handler({
            ardUrls,
            query,
            signal: controller.signal,
          });

          if (seq !== requestSeq || !root.isConnected) {
            return;
          }
          const summary = formatSearchSummary(payload);
          setStatus(summary, announceLive);
          renderResults(resultsEl, payload.items, statusEl, liveEl);
        } catch (err) {
          if (seq !== requestSeq || !root.isConnected) {
            return;
          }
          const rawMsg =
            err && typeof err.message === "string" ? err.message : String(err);
          const msg = rawMsg.trim().replace(/[\s.]+$/, "") || "Unknown error";
          const hint = registry.startsWith("a2a-curated")
            ? "Open the ARD catalog linked above or browse the tables below."
            : "You can still query registries directly using the CLI commands below.";
          setStatus(
            "Registry request failed: " + msg + ". " + hint,
            announceLive,
          );
        } finally {
          if (activeControllers.get(root) === controller) {
            activeControllers.delete(root);
          }
          if (seq === requestSeq && root.isConnected) {
            resultsEl.setAttribute("aria-busy", "false");
          }
        }
      }

      form.addEventListener("submit", (event) => {
        event.preventDefault();
        runSearch({ announce: true });
      });

      registrySelect.addEventListener("change", () => {
        if (isCuratedRegistry(registrySelect.value)) {
          runSearch({ announce: true });
        }
      });

      queryInput.addEventListener("input", () => {
        if (
          !queryInput.value &&
          lastSubmittedQuery &&
          isCuratedRegistry(registrySelect.value)
        ) {
          runSearch({ announce: true });
        }
      });

      presetButtons.forEach((button) => {
        button.addEventListener("click", () => {
          const targetRegistry =
            button.dataset.ardPresetRegistry || "a2a-curated";
          const hasOption = Array.from(registrySelect.options).some(
            (opt) => opt.value === targetRegistry,
          );
          if (!hasOption) {
            const prev = activeControllers.get(root);
            if (prev) {
              prev.abort();
              activeControllers.delete(root);
            }
            requestSeq += 1;
            resultsEl.setAttribute("aria-busy", "false");
            resultsEl.textContent = "";
            setStatus(
              "Registry request failed: Unknown ARD registry: " +
                targetRegistry +
                ".",
              true,
            );
            return;
          }
          registrySelect.value = targetRegistry;
          queryInput.value = button.dataset.ardPresetQuery || "";
          runSearch({ announce: true });
        });
      });

      runSearch({ announce: false });
    });
  }

  if (typeof document !== "undefined") {
    initArdFinder();

    if (typeof window !== "undefined" && typeof window.document$ !== "undefined") {
      window.document$.subscribe(initArdFinder);
    }
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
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
    };
  }
})();
