"""
lexer.py - Lexical Analyzer for MiniLang Compiler
Tokenizes source code into a stream of tokens.
"""

import re
from dataclasses import dataclass
from typing import List, Optional


# ──────────────────────────────────────────────
# Token definitions
# ──────────────────────────────────────────────

TOKEN_TYPES = [
    # Keywords
    ('INT',      r'\bint\b'),
    ('FLOAT',    r'\bfloat\b'),
    ('IF',       r'\bif\b'),
    ('ELSE',     r'\belse\b'),
    ('WHILE',    r'\bwhile\b'),
    ('PRINT',    r'\bprint\b'),

    # Literals
    ('FLOAT_LIT', r'\d+\.\d+'),
    ('INT_LIT',   r'\d+'),

    # Identifiers
    ('ID',        r'[A-Za-z_][A-Za-z0-9_]*'),

    # Comparison operators (order matters: >= before >)
    ('GEQ',  r'>='),
    ('LEQ',  r'<='),
    ('EQ',   r'=='),
    ('NEQ',  r'!='),
    ('GT',   r'>'),
    ('LT',   r'<'),

    # Assignment
    ('ASSIGN', r'='),

    # Comments (must come before DIV so // is not split into two '/')
    ('COMMENT', r'//[^\n]*'),

    # Arithmetic
    ('PLUS',   r'\+'),
    ('MINUS',  r'-'),
    ('MUL',    r'\*'),
    ('DIV',    r'/'),

    # Delimiters
    ('LPAREN',    r'\('),
    ('RPAREN',    r'\)'),
    ('LBRACE',    r'\{'),
    ('RBRACE',    r'\}'),
    ('SEMICOLON', r';'),

    # Whitespace (skipped)
    ('NEWLINE',   r'\n'),
    ('SKIP',      r'[ \t]+'),
]

MASTER_PATTERN = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_TYPES)


@dataclass
class Token:
    type: str
    value: str
    line: int
    col: int

    def __repr__(self):
        return f'Token({self.type}, {self.value!r}, line={self.line}, col={self.col})'


class LexerError(Exception):
    def __init__(self, message: str, line: int, col: int):
        super().__init__(message)
        self.line = line
        self.col = col


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.tokens: List[Token] = []
        self.errors: List[str] = []

    def tokenize(self) -> List[Token]:
        line = 1
        line_start = 0
        self.tokens = []

        for mo in re.finditer(MASTER_PATTERN, self.source):
            kind = mo.lastgroup
            value = mo.group()
            col = mo.start() - line_start + 1

            if kind == 'NEWLINE':
                line += 1
                line_start = mo.end()
            elif kind in ('SKIP', 'COMMENT'):
                pass  # discard
            else:
                self.tokens.append(Token(kind, value, line, col))

        # Check for unrecognised characters
        tokenized_chars = sum(len(mo.group()) for mo in re.finditer(MASTER_PATTERN, self.source))
        if tokenized_chars < len(self.source):
            # Find first bad character
            pos = 0
            for mo in re.finditer(MASTER_PATTERN, self.source):
                if mo.start() > pos:
                    bad = self.source[pos]
                    line_no = self.source[:pos].count('\n') + 1
                    col_no = pos - self.source[:pos].rfind('\n')
                    self.errors.append(f"Unexpected character '{bad}' at line {line_no}, col {col_no}")
                pos = mo.end()

        return self.tokens

    def print_tokens(self):
        print("\n" + "=" * 55)
        print("  LEXICAL ANALYSIS — TOKEN STREAM")
        print("=" * 55)
        print(f"{'#':<5} {'TYPE':<14} {'VALUE':<20} {'LINE':<6} {'COL'}")
        print("-" * 55)
        for i, tok in enumerate(self.tokens, 1):
            print(f"{i:<5} {tok.type:<14} {tok.value:<20} {tok.line:<6} {tok.col}")
        print(f"\nTotal tokens: {len(self.tokens)}")
