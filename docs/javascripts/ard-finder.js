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

/* eslint-env browser */

(function () {
  const MAX_RESULTS = 20;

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

  function isSafeHttpUrl(url) {
    if (typeof url !== "string") {
      return false;
    }
    try {
      const parsed = new URL(url);
      return parsed.protocol === "https:" || parsed.protocol === "http:";
    } catch {
      return false;
    }
  }

  async function fetchLocalArdCatalog(ardUrl, filterQuery, typeFilter) {
    const resp = await fetch(ardUrl, {
      method: "GET",
      headers: { Accept: "application/json" },
    });
    if (!resp.ok) {
      throw new Error("Local ARD catalog returned HTTP " + resp.status);
    }
    const data = await resp.json();
    const entries = Array.isArray(data.entries) ? data.entries : [];
    const needle = filterQuery.trim().toLowerCase();

    const filtered = entries.filter((entry) => {
      if (typeFilter && entry.type !== typeFilter) {
        return false;
      }
      if (!needle) {
        return true;
      }
      const hay = [
        entry.displayName || "",
        entry.description || "",
        entry.url || "",
        entry.identifier || "",
        entry.type || "",
        Array.isArray(entry.tags) ? entry.tags.join(" ") : "",
        Array.isArray(entry.capabilities) ? entry.capabilities.join(" ") : "",
        Array.isArray(entry.representativeQueries)
          ? entry.representativeQueries.join(" ")
          : "",
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(needle);
    });

    return {
      totalFetched: entries.length,
      items: filtered.slice(0, MAX_RESULTS).map((entry) => ({
        name: entry.displayName || entry.identifier || "Unnamed Resource",
        description: entry.description || "",
        url: entry.url || "",
        type: entry.type || "application/a2a-agent-card+json",
        badge:
          entry.type === "application/agent-skills+md"
            ? "A2A Skill"
            : "Curated Agent Card",
        identifier: entry.identifier || "",
        isA2aCard: entry.type === "application/a2a-agent-card+json",
      })),
    };
  }

  async function fetchOraA2aCards(filterQuery) {
    const filterExpr = "type = 'application/a2a-agent-card+json'";
    const url =
      "https://ora.ai/api/ard/agents?filter=" +
      encodeURIComponent(filterExpr) +
      "&pageSize=50";
    const resp = await fetch(url, {
      method: "GET",
      headers: { Accept: "application/json" },
    });
    if (!resp.ok) {
      throw new Error("Ora Directory returned HTTP " + resp.status);
    }
    const data = await resp.json();
    const items = Array.isArray(data.items) ? data.items : [];
    const needle = filterQuery.trim().toLowerCase();
    const filtered = needle
      ? items.filter((item) => {
          const hay = [
            item.displayName || "",
            item.description || "",
            item.url || "",
            item.identifier || "",
            Array.isArray(item.tags) ? item.tags.join(" ") : "",
          ]
            .join(" ")
            .toLowerCase();
          return hay.includes(needle);
        })
      : items;

    return {
      totalFetched: items.length,
      items: filtered.slice(0, MAX_RESULTS).map((item) => ({
        name: item.displayName || item.identifier || "Unnamed A2A Agent",
        description: item.description || "Verified A2A Agent Card.",
        url: item.url || "",
        type: item.type || "application/a2a-agent-card+json",
        badge:
          item.oraPublisherBinding === "verified"
            ? "Verified domain"
            : "Unverified",
        identifier: item.identifier || "",
        isA2aCard: true,
      })),
    };
  }

  async function fetchOraSearch(query) {
    const q = query.trim() || "a2a agent";
    const resp = await fetch("https://ora.ai/api/ard/search", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify({ query: { text: q }, pageSize: MAX_RESULTS }),
    });
    if (!resp.ok) {
      throw new Error("Ora ARD search returned HTTP " + resp.status);
    }
    const data = await resp.json();
    const results = Array.isArray(data.results) ? data.results : [];
    return {
      totalFetched: results.length,
      items: results.slice(0, MAX_RESULTS).map((item) => ({
        name: item.displayName || item.identifier || "Unnamed Resource",
        description: item.description || "",
        url: item.url || "",
        type: item.type || "ard-resource",
        badge:
          typeof item.score === "number" ? "Score " + item.score : "ARD match",
        identifier: item.identifier || "",
        isA2aCard: item.type === "application/a2a-agent-card+json",
      })),
    };
  }

  async function fetchHfDiscover(query) {
    const q = query.trim() || "a2a agent";
    const resp = await fetch(
      "https://huggingface-hf-discover.hf.space/search",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify({ query: { text: q } }),
      },
    );
    if (!resp.ok) {
      throw new Error("Hugging Face Discover returned HTTP " + resp.status);
    }
    const data = await resp.json();
    const results = Array.isArray(data.results) ? data.results : [];
    return {
      totalFetched: results.length,
      items: results.slice(0, MAX_RESULTS).map((item) => ({
        name: item.displayName || item.identifier || "Unnamed Resource",
        description: item.description || "",
        url:
          (item.metadata && (item.metadata.hubUrl || item.metadata.appUrl)) ||
          item.url ||
          "",
        type: item.type || "ard-resource",
        badge:
          typeof item.score === "number" ? "Score " + item.score : "HF match",
        identifier: item.identifier || "",
        isA2aCard: item.type === "application/a2a-agent-card+json",
      })),
    };
  }

  function renderResults(container, items) {
    container.textContent = "";
    if (!items.length) {
      container.appendChild(
        createEl(
          "p",
          "ard-finder__empty",
          "No matching resources were returned for this query.",
        ),
      );
      return;
    }

    const grid = createEl("div", "ard-finder__grid");
    items.forEach((item) => {
      const card = createEl("article", "ard-result-card");

      const header = createEl("div", "ard-result-card__header");
      if (isSafeHttpUrl(item.url)) {
        const titleLink = createEl("a", "ard-result-card__title", item.name);
        titleLink.href = item.url;
        titleLink.target = "_blank";
        titleLink.rel = "noopener noreferrer";
        header.appendChild(titleLink);
      } else {
        header.appendChild(createEl("span", "ard-result-card__title", item.name));
      }

      if (item.badge) {
        header.appendChild(createEl("span", "ard-result-card__badge", item.badge));
      }
      card.appendChild(header);

      if (item.description) {
        const desc =
          item.description.length > 220
            ? item.description.slice(0, 217) + "..."
            : item.description;
        card.appendChild(createEl("p", "ard-result-card__desc", desc));
      }

      const meta = createEl("div", "ard-result-card__meta");
      meta.appendChild(createEl("code", "ard-result-card__type", item.type));

      if (isSafeHttpUrl(item.url) && item.isA2aCard) {
        const copyBtn = createEl(
          "button",
          "ard-result-card__copy",
          "Copy a2a card cmd",
        );
        copyBtn.type = "button";
        const cliCmd = "a2a card " + item.url;
        copyBtn.title = cliCmd;
        copyBtn.addEventListener("click", () => {
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(cliCmd).then(() => {
              copyBtn.textContent = "Copied!";
              window.setTimeout(() => {
                copyBtn.textContent = "Copy a2a card cmd";
              }, 1600);
            });
          }
        });
        meta.appendChild(copyBtn);
      }

      card.appendChild(meta);
      grid.appendChild(card);
    });

    container.appendChild(grid);
  }

  function initArdFinder() {
    const roots = document.querySelectorAll(
      "[data-ard-finder]:not([data-ard-ready])",
    );

    roots.forEach((root) => {
      root.dataset.ardReady = "true";
      const ardUrl = root.dataset.ardUrl || "../../ard.json";
      const form = root.querySelector("[data-ard-form]");
      const registrySelect = root.querySelector("[data-ard-registry]");
      const queryInput = root.querySelector("[data-ard-query]");
      const submitBtn = root.querySelector("[data-ard-submit]");
      const statusEl = root.querySelector("[data-ard-status]");
      const resultsEl = root.querySelector("[data-ard-results]");
      const presetBtns = root.querySelectorAll("[data-ard-preset-registry]");

      async function runSearch() {
        const registry = registrySelect.value;
        const query = queryInput.value || "";
        submitBtn.disabled = true;
        statusEl.textContent = "Querying ARD source...";
        resultsEl.textContent = "";

        try {
          let payload;
          if (registry === "a2a-curated") {
            payload = await fetchLocalArdCatalog(ardUrl, query, null);
          } else if (registry === "a2a-curated-cards") {
            payload = await fetchLocalArdCatalog(
              ardUrl,
              query,
              "application/a2a-agent-card+json",
            );
          } else if (registry === "a2a-curated-skills") {
            payload = await fetchLocalArdCatalog(
              ardUrl,
              query,
              "application/agent-skills+md",
            );
          } else if (registry === "ora-a2a") {
            payload = await fetchOraA2aCards(query);
          } else if (registry === "ora-search") {
            payload = await fetchOraSearch(query);
          } else {
            payload = await fetchHfDiscover(query);
          }

          statusEl.textContent =
            "Showing " +
            payload.items.length +
            " result(s) (from " +
            payload.totalFetched +
            " indexed entries).";
          renderResults(resultsEl, payload.items);
        } catch (err) {
          const msg = err instanceof Error ? err.message : String(err);
          statusEl.textContent =
            "Registry request failed: " +
            msg +
            ". You can still query registries directly using the CLI commands below.";
        } finally {
          submitBtn.disabled = false;
        }
      }

      form.addEventListener("submit", (event) => {
        event.preventDefault();
        runSearch();
      });

      presetBtns.forEach((btn) => {
        btn.addEventListener("click", () => {
          registrySelect.value = btn.dataset.ardPresetRegistry || "a2a-curated";
          queryInput.value = btn.dataset.ardPresetQuery || "";
          runSearch();
        });
      });

      // Populate initial results from the local A2A ARD manifest on load.
      runSearch();
    });
  }

  initArdFinder();

  if (typeof window.document$ !== "undefined") {
    window.document$.subscribe(initArdFinder);
  }
})();
