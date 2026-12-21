"""Reference validator for the proposed Settlement Skill extension.

Dependency-free (standard library only) so the reference tests can run
in CI without installing anything. The normative shape is described in
README.md and settlement-params.schema.json; this module checks the
same rules plus the cross-field constraints JSON Schema cannot easily
express (milestone shares summing to 10000, mode-specific blocks).
"""

from decimal import Decimal, InvalidOperation

EXTENSION_URI = "https://a2a-protocol.org/extensions/settlement-skill/v1"
MODES = ("arbiter", "milestone", "two-of-three")
ARBITER_SELECTIONS = ("mutual", "payer", "payee", "provider")

AGENT_CARD_REQUIRED = (
    "name",
    "description",
    "supportedInterfaces",
    "version",
    "capabilities",
    "defaultInputModes",
    "defaultOutputModes",
    "skills",
)
SKILL_REQUIRED = ("id", "name", "description", "tags")


class SettlementSkillError(ValueError):
    """Raised when a settlement-skill declaration is invalid."""


def _require(condition, message):
    if not condition:
        raise SettlementSkillError(message)


def validate_params(params):
    """Validate the AgentExtension params object. Returns settlement."""
    _require(isinstance(params, dict), "params must be an object")
    settlement = params.get("settlement")
    _require(isinstance(settlement, dict), "params.settlement is required")

    modes = settlement.get("modes")
    _require(
        isinstance(modes, list) and len(modes) > 0,
        "settlement.modes must be a non-empty array",
    )
    _require(len(set(modes)) == len(modes), "settlement.modes must be unique")
    for mode in modes:
        _require(mode in MODES, f"unknown settlement mode: {mode!r}")

    chains = settlement.get("chains")
    _require(
        isinstance(chains, list) and len(chains) > 0,
        "settlement.chains must be a non-empty array",
    )
    for chain in chains:
        _require(isinstance(chain, dict), "each chain must be an object")
        _require(
            isinstance(chain.get("id"), str) and chain["id"],
            "each chain needs a non-empty id",
        )
        assets = chain.get("assets")
        _require(
            isinstance(assets, list) and len(assets) > 0,
            "each chain needs a non-empty assets array",
        )
        for asset in assets:
            _require(
                isinstance(asset, str) and asset,
                "each asset must be a non-empty string",
            )

    price = settlement.get("price")
    _require(isinstance(price, dict), "settlement.price is required")
    _require(
        isinstance(price.get("asset"), str) and price["asset"],
        "settlement.price.asset is required",
    )
    try:
        amount = Decimal(str(price.get("amount")))
    except InvalidOperation:
        raise SettlementSkillError(
            "settlement.price.amount must be a decimal string"
        ) from None
    _require(amount > 0, "settlement.price.amount must be positive")

    refund = settlement.get("refundWindowSeconds")
    _require(
        isinstance(refund, int) and not isinstance(refund, bool) and refund >= 0,
        "settlement.refundWindowSeconds must be an integer >= 0",
    )

    proof = settlement.get("proof")
    _require(isinstance(proof, dict), "settlement.proof is required")
    _require(
        isinstance(proof.get("type"), str) and proof["type"],
        "settlement.proof.type is required",
    )
    _require(
        isinstance(proof.get("uriTemplate"), str) and proof["uriTemplate"],
        "settlement.proof.uriTemplate is required",
    )

    if "arbiter" in modes:
        arbiter = settlement.get("arbiter")
        _require(
            isinstance(arbiter, dict),
            "arbiter mode requires settlement.arbiter",
        )
        _require(
            arbiter.get("selection") in ARBITER_SELECTIONS,
            "settlement.arbiter.selection is invalid",
        )

    if "milestone" in modes:
        milestones = settlement.get("milestones")
        _require(
            isinstance(milestones, list) and len(milestones) > 0,
            "milestone mode requires settlement.milestones",
        )
        total = 0
        for milestone in milestones:
            _require(
                isinstance(milestone, dict),
                "each milestone must be an object",
            )
            _require(
                isinstance(milestone.get("id"), str) and milestone["id"],
                "each milestone needs a non-empty id",
            )
            share = milestone.get("shareBps")
            _require(
                isinstance(share, int)
                and not isinstance(share, bool)
                and 1 <= share <= 10000,
                "each milestone shareBps must be an integer in 1..10000",
            )
            total += share
        _require(
            total == 10000,
            f"milestone shareBps must sum to 10000, got {total}",
        )

    if "two-of-three" in modes:
        quorum = settlement.get("quorum")
        _require(
            isinstance(quorum, dict),
            "two-of-three mode requires settlement.quorum",
        )
        _require(
            quorum.get("threshold") == 2 and quorum.get("parties") == 3,
            "two-of-three quorum must be threshold 2 of 3 parties",
        )

    return settlement


def validate_agent_card(card):
    """Validate an Agent Card declaring the settlement-skill extension."""
    _require(isinstance(card, dict), "agent card must be an object")
    for field in AGENT_CARD_REQUIRED:
        _require(field in card, f"agent card is missing {field}")

    skills = card["skills"]
    _require(
        isinstance(skills, list) and len(skills) > 0,
        "agent card skills must be a non-empty array",
    )
    for skill in skills:
        _require(isinstance(skill, dict), "each skill must be an object")
        for field in SKILL_REQUIRED:
            _require(field in skill, f"skill is missing {field}")

    capabilities = card["capabilities"]
    _require(isinstance(capabilities, dict), "capabilities must be an object")
    extensions = capabilities.get("extensions") or []
    matches = [
        ext
        for ext in extensions
        if isinstance(ext, dict) and ext.get("uri") == EXTENSION_URI
    ]
    _require(
        len(matches) == 1,
        f"agent card must declare {EXTENSION_URI} exactly once",
    )
    return validate_params(matches[0].get("params"))
