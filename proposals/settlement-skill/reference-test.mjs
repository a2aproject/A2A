// Reference tests for the draft settlement-skill schema.
// No dependencies: node --test reference-test.mjs
//
// The validator below implements the subset of JSON Schema rules used by
// settlement-skill.schema.json (required, additionalProperties, enum,
// pattern, minItems/uniqueItems, integer bounds, uri format) so the examples
// can be checked without pulling in a validator library.

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const schema = JSON.parse(
    readFileSync(new URL("./settlement-skill.schema.json", import.meta.url), "utf8"),
);

const NETWORKS = schema.properties.networks.items.enum;
const TEMPLATE_ID = new RegExp(schema.$defs.template.properties.id.pattern);

function validate(settlement) {
    const errors = [];
    const fail = (msg) => errors.push(msg);

    if (typeof settlement !== "object" || settlement === null) {
        return ["settlement must be an object"];
    }
    for (const key of schema.required) {
        if (!(key in settlement)) fail(`missing required property: ${key}`);
    }
    for (const key of Object.keys(settlement)) {
        if (!(key in schema.properties)) fail(`additional property not allowed: ${key}`);
    }
    if (Array.isArray(settlement.networks)) {
        if (settlement.networks.length < 1) fail("networks must not be empty");
        if (new Set(settlement.networks).size !== settlement.networks.length) {
            fail("networks must be unique");
        }
        for (const network of settlement.networks) {
            if (!NETWORKS.includes(network)) fail(`unknown network: ${network}`);
        }
    }
    if (settlement.feeBps !== undefined) {
        if (!Number.isInteger(settlement.feeBps)) fail("feeBps must be an integer");
        if (settlement.feeBps < 0 || settlement.feeBps > 10000) {
            fail("feeBps must be between 0 and 10000");
        }
    }
    if (Array.isArray(settlement.templates)) {
        if (settlement.templates.length < 1) fail("templates must not be empty");
        for (const template of settlement.templates) {
            if (!TEMPLATE_ID.test(template.id ?? "")) {
                fail(`template id must be kebab-case: ${template.id}`);
            }
            if (!Array.isArray(template.fields) || template.fields.length < 1) {
                fail(`template ${template.id} must declare at least one field`);
            }
        }
    }
    if (settlement.discovery !== undefined) {
        try {
            new URL(settlement.discovery);
        } catch {
            fail("discovery must be a valid URI");
        }
    }
    return errors;
}

const minimal = {
    networks: ["base"],
    templates: [{ id: "arbiter-escrow", fields: ["buyer", "seller", "arbiter", "amount"] }],
    discovery: "https://api.timotheia.com/llms.txt",
};

const full = {
    networks: ["robinhood", "base", "arc", "elysium", "solana"],
    currencies: ["USDC", "ETH"],
    feeBps: 0,
    templates: [
        {
            id: "arbiter-escrow",
            description: "Release on arbiter confirmation; buyer may object within a window.",
            fields: ["buyer", "seller", "arbiter", "amount", "currency", "objectionWindowHours"],
        },
        { id: "milestones", fields: ["buyer", "seller", "milestones"] },
        { id: "price-trigger", fields: ["buyer", "seller", "condition"] },
        { id: "split-payment", fields: ["buyer", "recipients"] },
        { id: "streaming", fields: ["buyer", "seller", "rate", "duration"] },
    ],
    discovery: "https://api.timotheia.com/llms.txt",
};

test("minimal settlement skill entry is valid", () => {
    assert.deepEqual(validate(minimal), []);
});

test("full multi-template entry is valid", () => {
    assert.deepEqual(validate(full), []);
});

test("unknown network is rejected", () => {
    const errors = validate({ ...minimal, networks: ["bitcoin"] });
    assert.match(errors.join("\n"), /unknown network: bitcoin/);
});

test("negative or fractional fee is rejected", () => {
    assert.match(validate({ ...minimal, feeBps: -1 }).join("\n"), /between 0 and 10000/);
    assert.match(validate({ ...minimal, feeBps: 1.5 }).join("\n"), /must be an integer/);
});

test("template without fields is rejected", () => {
    const errors = validate({ ...minimal, templates: [{ id: "escrow", fields: [] }] });
    assert.match(errors.join("\n"), /at least one field/);
});

test("missing discovery URL is rejected", () => {
    const withoutDiscovery = { ...minimal };
    delete withoutDiscovery.discovery;
    assert.match(validate(withoutDiscovery).join("\n"), /missing required property: discovery/);
});
