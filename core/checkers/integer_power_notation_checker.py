"""Structural checking for signed integer base and integer exponent notation."""
import re
import unicodedata

_SUPER_EXPONENT = str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹","-+0123456789")
_POWER_PATTERN = re.compile(r"^([(][+-]?[0-9]+[)]|[+]?[0-9]+)[\^](?:[{]([+-]?[0-9]+)[}]|([(][+-]?[0-9]+[)])|([+-]?[0-9]+))$")


def parse_integer_power_notation(value):
    if not isinstance(value,str) or len(value)>100:
        return None
    text=value.strip().replace("−","-")
    trailing=re.search("[⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹]+$",text)
    if trailing:
        text=text[:trailing.start()]+"^"+trailing.group(0).translate(_SUPER_EXPONENT)
    text=unicodedata.normalize("NFKC",text).replace(r"\left","").replace(r"\right","")
    text=text.replace(r"\(","").replace(r"\)","").replace("$","")
    text="".join(text.split())
    match=_POWER_PATTERN.fullmatch(text)
    if not match:
        return None
    return int(match.group(1).strip("()")),int(next(v for v in match.groups()[1:] if v is not None).strip("()"))


def same_integer_power_notation(student, expected):
    exact=parse_integer_power_notation(expected)
    return exact is not None and parse_integer_power_notation(student)==exact
