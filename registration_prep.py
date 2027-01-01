"""Local, single-account credential suggestions; never interacts with a website."""
import secrets
import string

WORDS = ("Cedar", "Maple", "Willow", "River", "Harbor", "Meadow", "Clover", "Orchid")


def suggest_username():
    """A candidate only; availability is not checked."""
    return secrets.choice(WORDS) + str(1000 + secrets.randbelow(9000))


def suggest_password():
    """Twenty secure random characters with mixed character classes."""
    symbols = "!@#$%&*"
    groups = (string.ascii_lowercase, string.ascii_uppercase, string.digits, symbols)
    alphabet = "".join(groups)
    chars = [secrets.choice(group) for group in groups]
    chars.extend(secrets.choice(alphabet) for _ in range(16))
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)
