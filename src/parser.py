import os
import re


VARIABLE = r"\$(?:([A-Za-z_]\w*)|\{([A-Za-z_]\w*)\})"
TOKEN = re.compile(
    r"""(?P<space>\s+)|'(?P<single>[^']*)'|"(?P<double>(?:\\.|[^"\\])*)"|"""
    r"""(?P<escape>\\.)|(?P<word>(?:[^\\'"\s])+)|(?P<invalid>.)"""
)
QUOTED = re.compile(r'\\(["\\$])|' + VARIABLE)
UNQUOTED = re.compile(VARIABLE)


def variable(match):
    return os.environ.get(match[1] or match[2], "")


def quoted(match):
    if match[1]:
        return match[1]
    return os.environ.get(match[2] or match[3], "")


def arguments(line):
    """Сохраняет пустые аргументы, одинарные кавычки и экранированный $."""
    words = []
    parts = []
    for token in TOKEN.finditer(line):
        kind = token.lastgroup
        value = token[kind]
        if kind == "space":
            if parts:
                words.append("".join(parts))
                parts.clear()
        elif kind == "invalid":
            raise ValueError("Незакрытые кавычки или неполное экранирование")
        elif kind == "double":
            parts.append(QUOTED.sub(quoted, value))
        elif kind == "word":
            parts.append(UNQUOTED.sub(variable, value))
        elif kind == "escape":
            parts.append(value[1:])
        else:
            parts.append(value)
    if parts:
        words.append("".join(parts))
    return words
