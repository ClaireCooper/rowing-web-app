import re


def escape_special_characters(text: str) -> str:
    """Escape special LaTeX characters in `text`.
    Copied from https://stackoverflow.com/a/25875504"""
    conv = {
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\^{}",
        "\\": r"\textbackslash{}",
        "<": r"\textless{}",
        ">": r"\textgreater{}",
    }
    regex = re.compile(
        "|".join(re.escape(str(key)) for key in sorted(conv.keys(), key=lambda item: -len(item)))
    )
    return regex.sub(lambda match: conv[match.group()], text)
