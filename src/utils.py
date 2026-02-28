"""
Utility functions for cross-platform compatibility.
"""

import sys


def safe_print(text: str) -> None:
    """
    Print text safely, replacing Unicode characters that may not be supported
    on Windows console with ASCII equivalents.

    Args:
        text: Text to print
    """
    # Common Unicode characters and their ASCII replacements
    replacements = {
        '✓': '[OK]',
        '✗': '[X]',
        '→': '->',
        '←': '<-',
        '↑': '^',
        '↓': 'v',
        '•': '*',
        '─': '-',
        '│': '|',
        '┌': '+',
        '┐': '+',
        '└': '+',
        '┘': '+',
        '├': '+',
        '┤': '+',
        '┬': '+',
        '┴': '+',
        '┼': '+',
        '═': '=',
        '║': '|',
        '╔': '+',
        '╗': '+',
        '╚': '+',
        '╝': '+',
        '╠': '+',
        '╣': '+',
        '╦': '+',
        '╩': '+',
        '╬': '+',
        '▶': '>',
        '◀': '<',
        '▲': '^',
        '▼': 'v',
    }

    # Try to encode with the console's encoding
    # If it fails, replace problematic characters
    try:
        # Try to print normally first
        print(text)
    except UnicodeEncodeError:
        # Replace Unicode characters with ASCII equivalents
        safe_text = text
        for unicode_char, ascii_char in replacements.items():
            safe_text = safe_text.replace(unicode_char, ascii_char)
        print(safe_text)


def check_mark() -> str:
    """Return a checkmark symbol or ASCII equivalent."""
    try:
        # Try to encode checkmark
        '✓'.encode(sys.stdout.encoding or 'utf-8')
        return '✓'
    except (UnicodeEncodeError, AttributeError):
        return '[OK]'


def x_mark() -> str:
    """Return an X mark symbol or ASCII equivalent."""
    try:
        '✗'.encode(sys.stdout.encoding or 'utf-8')
        return '✗'
    except (UnicodeEncodeError, AttributeError):
        return '[X]'
