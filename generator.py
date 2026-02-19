"""
generator.py — Cryptographically secure password generator.
"""

import secrets
import string

# ---------------------------------------------------------------------------
# Character pools
# ---------------------------------------------------------------------------
LOWERCASE = string.ascii_lowercase
UPPERCASE = string.ascii_uppercase
DIGITS = string.digits
SYMBOLS = "!@#$%^&*()-_=+[]{}|;:',.<>?/`~"

# ---------------------------------------------------------------------------
# Generator
# ---------------------------------------------------------------------------

def generate_password(
    length: int = 20,
    use_uppercase: bool = True,
    use_lowercase: bool = True,
    use_digits: bool = True,
    use_symbols: bool = True,
) -> str:
    """Generate a random password of *length* characters.

    At least one character from each enabled category is guaranteed.
    Raises ``ValueError`` if no category is enabled or length is too short.
    """
    pools: list[str] = []
    if use_lowercase:
        pools.append(LOWERCASE)
    if use_uppercase:
        pools.append(UPPERCASE)
    if use_digits:
        pools.append(DIGITS)
    if use_symbols:
        pools.append(SYMBOLS)

    if not pools:
        raise ValueError("At least one character category must be enabled.")
    if length < len(pools):
        raise ValueError(
            f"Length must be at least {len(pools)} to include one char from each category."
        )

    # Guarantee at least one character from each pool
    mandatory = [secrets.choice(pool) for pool in pools]

    # Fill the rest from the combined alphabet
    alphabet = "".join(pools)
    remaining = [secrets.choice(alphabet) for _ in range(length - len(mandatory))]

    # Combine and shuffle
    result = mandatory + remaining
    # Fisher-Yates shuffle using secrets for randomness
    for i in range(len(result) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        result[i], result[j] = result[j], result[i]

    return "".join(result)
