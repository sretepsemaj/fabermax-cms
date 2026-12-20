"""Strict saved word colours (unlike legacy palette input, no shorthand or trimming)."""
import re


def story_hex(value: object) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("words_color must be a six-digit hex colour")
    return value.lower()


def story_color_list(value: object) -> list[str]:
    if not isinstance(value, list) or len(value) > 12:
        raise ValueError("story_words_colors must be a list of at most 12 colours")
    colors = [story_hex(entry) for entry in value]
    if len(set(colors)) != len(colors):
        raise ValueError("story_words_colors must not contain duplicates")
    return colors
