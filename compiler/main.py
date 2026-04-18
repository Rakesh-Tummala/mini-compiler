"""
main.py - MiniLang Compiler Driver

Usage:
    python main.py <source_file>
    python main.py --demo          # run built-in demo programs
"""

import sys
import os

from lexer import Lexer
from parser import Parser, display_ast
from semantic import SemanticAnalyzer
from intermediate_code import CodeGenerator
from symbol_table import SymbolTable


BANNER = r"""
  __  __ _       _ _                      
 |  \/  (_)_ __ (_) |   __ _ _ __   __ _ 
 | |\/| | | '_ \| | |  / _` | '_ \ / _` |
 | |  | | | | | | | | | (_| | | | | (_| |
 |_|  |_|_|_| |_|_|_|  \__,_|_| |_|\__, |
   C o m p i l e r  v 1 . 0         |___/ 
"""


def compile_source(source: str, filename: str = "<stdin>", verbose: bool = True) -> bool:
    """
    Run all compiler phases on `source`.
    Returns True if compilation succeeded without errors.
    """
    if verbose:
        print(BANNER)
        print(f"  Compiling: {filename}")
        print(f"  {'─' * 40}")
        print("\n  Source Code:")
        print("  " + "─" * 40)
        for i, line in enumerate(source.strip().splitlines(), 1):
            print(f"  {i:>3} │ {line}")
        print()

    # ── Phase 1: Lexical Analysis ──────────────────────────
    lexer = Lexer(source)
    tokens = lexer.tokenize()

    if lexer.errors:
        print("\n[LEXER ERRORS]")
        for e in lexer.errors:
            print(f"  ✗ {e}")
        return False

    if verbose:
        lexer.print_tokens()

    # ── Phase 2: Syntax Analysis (Parsing) ────────────────
    parser = Parser(tokens)
    ast = parser.parse()

    if parser.errors:
        print("\n[PARSE ERRORS]")
        for e in parser.errors:
            print(f"  ✗ {e}")
        # still try to continue if partial AST exists
        if not ast.statements:
            return False

    if verbose:
        display_ast(ast)

    # ── Phase 3: Semantic Analysis ─────────────────────────
    symbol_table = SymbolTable()
    sem = SemanticAnalyzer(symbol_table)
    sem.analyze(ast)

    if sem.has_errors:
        print("\n[SEMANTIC ERRORS — halting compilation]")
        return False

    # ── Phase 4: Intermediate Code Generation ─────────────
    codegen = CodeGenerator(symbol_table)
    codegen.generate(ast)

    if verbose:
        symbol_table.print_table()
        codegen.print_code()

    print("\n  ✓ Compilation completed successfully.\n")
    return True


# ──────────────────────────────────────────────────────────────
# Built-in demo programs
# ──────────────────────────────────────────────────────────────

DEMO_PROGRAMS = {
    "demo1_basic": (
        "Basic declarations and assignment",
        """\
int a = 5;
int b = 10;
int c;
c = a + b;
if (c > 10) {
    print(c);
}
"""
    ),

    "demo2_while": (
        "While loop with counter",
        """\
int i = 0;
int sum = 0;
while (i < 5) {
    sum = sum + i;
    i = i + 1;
}
print(sum);
"""
    ),

    "demo3_float": (
        "Float arithmetic and if-else",
        """\
float x = 3.14;
float y = 2.0;
float z;
z = x * y;
if (z > 6.0) {
    print(z);
} else {
    print(x);
}
"""
    ),

    "demo4_nested": (
        "Nested if-else with comparisons",
        """\
int a = 15;
int b = 20;
int max;
if (a > b) {
    max = a;
} else {
    max = b;
}
print(max);
if (max >= 20) {
    print(max);
}
"""
    ),

    "demo5_complex": (
        "Complex: multiple loops and conditions",
        """\
int n = 10;
int i = 1;
int total = 0;
while (i <= n) {
    if (i == 5) {
        total = total + 100;
    } else {
        total = total + i;
    }
    i = i + 1;
}
print(total);
"""
    ),
}


def run_demos():
    for key, (desc, src) in DEMO_PROGRAMS.items():
        print("\n" + "╔" + "═" * 60 + "╗")
        print(f"║  TEST: {key}")
        print(f"║  {desc}")
        print("╚" + "═" * 60 + "╝")
        compile_source(src, filename=key, verbose=True)
        input("  [Press Enter for next test…]\n")


# ──────────────────────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────────────────────

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python main.py <source_file.ml>")
        print("  python main.py --demo")
        sys.exit(1)

    if sys.argv[1] == '--demo':
        run_demos()
    else:
        path = sys.argv[1]
        if not os.path.exists(path):
            print(f"Error: File not found: {path}")
            sys.exit(1)
        with open(path) as f:
            source = f.read()
        ok = compile_source(source, filename=path, verbose=True)
        sys.exit(0 if ok else 1)
