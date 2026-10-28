"""Slot layouts: a section's HTML, checked and compiled into a tree with named slots.

A slot section is a layout (HTML with slots, written by a person or an
agent), CSS for it, and the values people put in the slots. Nothing here
is ever pasted into a page as HTML: the layout is compiled into a tree of
allowed elements and classes, and the site draws that tree, filling the
slots with escaped text and checked images and links. See
orion/workflows/agent-sections-plan.md (S3).
"""
from __future__ import annotations
