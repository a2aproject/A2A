"""Reference validator for the Timotheia settlement skill extension."""

from decimal import Decimal


EXTENSION_URI = 'https://api.timotheia.com/a2a/extensions/settlement-skill/v1'
CHAIN_ASSETS = {
    'base': {'usdc'},
    'robinhood': {'usdg'},
    'arc': {'usdc'},
    'elysium': {'usdc'},
    'solana': {'usdc'},
}
BLOCKS = {
    'arbiter_escrow',
    'milestones',
    'two_of_three',
    'optimistic',
    'scheduled_payment',
}
PARAM_KEYS = {'provider', 'version', 'apiBase', 'skills'}
SKILL_KEYS = {'chain', 'asset', 'price', 'block', 'expiryHours', 'milestones'}
MAX_DECIMALS = 6
MAX_EXPIRY_HOURS = 720
MAX_BPS = 10000
MIN_MILESTONES = 2


def _check_price(price: object) -> list[str]:
    if not isinstance(price, str) or not price.isascii():
        return ['price must be a decimal string']
    if price.startswith('-') or (
        '.' in price and len(price.split('.', 1)[1]) > MAX_DECIMALS
    ):
        return ['price must be positive with at most 6 decimal places']
    try:
        amount = Decimal(price)
    except ArithmeticError:
        return ['price must be a decimal string']
    if 'e' in price.lower() or amount <= 0:
        return ['price must be a positive decimal string']
    return []


def validate_params(params: object) -> list[str]:
    """Validate extension params and return a list of error messages.

    Args:
        params: The value of the extension entry's params field.

    Returns:
        A list of errors. An empty list means the params are valid.
    """
    errors: list[str] = []
    if not isinstance(params, dict):
        return ['params must be an object']
    unknown = set(params) - PARAM_KEYS
    if unknown:
        errors.append(f'unknown params fields: {sorted(unknown)}')
    if params.get('provider') != 'timotheia':
        errors.append('provider must be timotheia')
    if params.get('version') != '1':
        errors.append('version must be 1')
    api_base = params.get('apiBase')
    if api_base is not None and (
        not isinstance(api_base, str) or not api_base.startswith('https://')
    ):
        errors.append('apiBase must be an https URL')
    skills = params.get('skills')
    if not isinstance(skills, dict) or not skills:
        errors.append('skills must be a non-empty object')
        return errors
    for skill_id, terms in skills.items():
        errors.extend(_check_skill(skill_id, terms))
    return errors


def _check_skill(skill_id: object, terms: object) -> list[str]:
    errors: list[str] = []
    prefix = f'skills[{skill_id}]'
    if not isinstance(terms, dict):
        return [f'{prefix} must be an object']
    unknown = set(terms) - SKILL_KEYS
    if unknown:
        errors.append(f'{prefix} unknown fields: {sorted(unknown)}')
    chain = terms.get('chain')
    asset = terms.get('asset')
    if chain not in CHAIN_ASSETS:
        errors.append(f'{prefix} unknown chain')
    elif asset not in CHAIN_ASSETS[chain]:
        errors.append(f'{prefix} asset is not accepted on chain {chain}')
    errors.extend(f'{prefix} {e}' for e in _check_price(terms.get('price')))
    block = terms.get('block')
    if block not in BLOCKS:
        errors.append(f'{prefix} unknown block')
    expiry = terms.get('expiryHours')
    bool_int = isinstance(expiry, bool)
    if expiry is not None and (
        not isinstance(expiry, int)
        or bool_int
        or not 1 <= expiry <= MAX_EXPIRY_HOURS
    ):
        errors.append(f'{prefix} expiryHours must be an integer from 1 to 720')
    errors.extend(_check_milestones(prefix, block, terms.get('milestones')))
    return errors


def _check_milestones(
    prefix: str, block: object, milestones: object
) -> list[str]:
    if block != 'milestones':
        if milestones is not None:
            return [
                f'{prefix} milestones are only allowed with milestones block'
            ]
        return []
    if not isinstance(milestones, list) or len(milestones) < MIN_MILESTONES:
        return [f'{prefix} milestones block needs at least 2 milestones']
    total = 0
    errors: list[str] = []
    for item in milestones:
        if not isinstance(item, dict):
            errors.append(f'{prefix} milestone must be an object')
            continue
        unknown = set(item) - {'shareBps', 'description'}
        if unknown:
            errors.append(
                f'{prefix} milestone unknown fields: {sorted(unknown)}'
            )
        share = item.get('shareBps')
        share_bool = isinstance(share, bool)
        if (
            not isinstance(share, int)
            or share_bool
            or not 1 <= share <= MAX_BPS
        ):
            errors.append(f'{prefix} milestone shareBps must be 1 to 10000')
        else:
            total += share
        desc = item.get('description')
        if desc is not None and (not isinstance(desc, str) or not desc):
            errors.append(f'{prefix} milestone description must be text')
    if total != MAX_BPS:
        errors.append(f'{prefix} milestone shares must sum to 10000')
    return errors


def validate_agent_card(card: object) -> list[str]:
    """Validate an Agent Card that declares the settlement skill extension.

    Args:
        card: A parsed Agent Card object.

    Returns:
        A list of errors. An empty list means the card is valid.
    """
    if not isinstance(card, dict):
        return ['agent card must be an object']
    caps = card.get('capabilities')
    extensions = (
        (caps or {}).get('extensions') or [] if isinstance(caps, dict) else []
    )
    entry = next(
        (
            item
            for item in extensions
            if isinstance(item, dict) and item.get('uri') == EXTENSION_URI
        ),
        None,
    )
    if entry is None:
        return ['extension entry is missing']
    errors = validate_params(entry.get('params'))
    raw_skills = card.get('skills')
    skill_items = raw_skills if isinstance(raw_skills, list) else []
    skill_ids = {
        item.get('id') for item in skill_items if isinstance(item, dict)
    }
    params = entry.get('params')
    if isinstance(params, dict) and isinstance(params.get('skills'), dict):
        for skill_id in params['skills']:
            if skill_id not in skill_ids:
                errors.append(f'skills[{skill_id}] is not declared in skills')
    return errors
