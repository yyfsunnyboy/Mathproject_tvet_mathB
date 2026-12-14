"""Strict finite-outcome listings for reviewed B4 questions (no evaluation)."""
import re
import unicodedata


_TOKEN = re.compile(r"[A-Za-z0-9]+|[{}(),∅]")
_ATOM = re.compile(r"(?:[A-Z][0-9]*|[HT]{2,3}|[1-9][0-9]*)\Z")


def _tokens(value):
    if not isinstance(value, str) or not 0 < len(value) <= 2048:
        raise ValueError("listing length")
    value = unicodedata.normalize("NFKC", value).upper()
    value = (value.replace("正面", "H").replace("反面", "T")
             .replace("正", "H").replace("反", "T"))
    value = re.sub(r"[、;；\n\r]+", ",", value)
    tokens, end = [], 0
    for match in _TOKEN.finditer(value):
        if value[end:match.start()].strip():
            raise ValueError("unknown listing token")
        tokens.append(match.group())
        end = match.end()
    if value[end:].strip() or not tokens:
        raise ValueError("unknown listing suffix")
    return tokens


def _items(tokens, mode):
    def atom(token):
        if not _ATOM.fullmatch(token):
            raise ValueError("atom")
        return token

    entries, i = [], 0
    while i < len(tokens):
        ch = tokens[i]
        if mode == "set" and ch == "∅":
            key, i = (), i + 1
        elif mode in {"set", "tuple"}:
            start, end = ("{", "}") if mode == "set" else ("(", ")")
            if ch != start:
                raise ValueError("group")
            i += 1
            group = []
            if i < len(tokens) and tokens[i] != end:
                group.append(atom(tokens[i]))
                i += 1
                while i < len(tokens) and tokens[i] == ",":
                    group.append(atom(tokens[i+1]))
                    i += 2
            if i >= len(tokens) or tokens[i] != end or mode == "tuple" and len(group) < 2:
                raise ValueError("unfinished group")
            if mode == "set" and len(set(group)) != len(group):
                raise ValueError("duplicate within set")
            key = tuple(sorted(group) if mode == "set" else group)
            i += 1
        else:
            key, i = atom(ch), i + 1
        entries.append(key)
        if i < len(tokens):
            if tokens[i] != "," or i + 1 == len(tokens):
                raise ValueError("separator")
            i += 1
    if not entries or len(entries) > 64 or len(set(entries)) != len(entries):
        raise ValueError("empty, long or duplicate listing")
    return frozenset(entries)


def check_finite_listing(user_value, expected_string):
    """Ignore list order and set-member order, never tuple-member order."""
    try:
        expected = _tokens(expected_string)
        mode = {"∅": "set", "{": "set", "(": "tuple"}.get(expected[0], "atom")
        reference = _items(expected, mode)
        supplied = _tokens(user_value)
    except (ValueError, IndexError):
        return False
    variants = [supplied]
    if supplied[0] == "{" and supplied[-1] == "}":
        variants.append(supplied[1:-1])
    for tokens in variants:
        try:
            if _items(tokens, mode) == reference:
                return True
        except (ValueError, IndexError):
            continue
    return False
