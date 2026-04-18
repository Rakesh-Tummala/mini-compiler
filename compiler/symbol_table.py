"""
symbol_table.py - Symbol Table for MiniLang Compiler
Tracks variables, their types, scope, and assigned values.
"""

from dataclasses import dataclass, field
from typing import Optional, Any, Dict, List


@dataclass
class Symbol:
    name: str
    type: str                        # 'int' | 'float'
    scope: str                       # 'global' | function name
    line_declared: int
    value: Optional[Any] = None      # known at compile time (optional)
    initialized: bool = False
    temp: bool = False               # True for compiler-generated temps

    def __repr__(self):
        val_str = str(self.value) if self.value is not None else '—'
        init_str = '✓' if self.initialized else '✗'
        return (f"Symbol(name={self.name!r}, type={self.type}, "
                f"scope={self.scope!r}, line={self.line_declared}, "
                f"init={init_str}, value={val_str})")


class SymbolTable:
    def __init__(self):
        self._table: Dict[str, Symbol] = {}
        self._temp_counter: int = 0

    # ── core operations ────────────────────────────────────

    def insert(self, name: str, type_: str, scope: str, line: int,
               temp: bool = False) -> Symbol:
        sym = Symbol(name=name, type=type_, scope=scope,
                     line_declared=line, temp=temp)
        self._table[name] = sym
        return sym

    def lookup(self, name: str) -> Optional[Symbol]:
        return self._table.get(name)

    def update_value(self, name: str, value: Any):
        if name in self._table:
            self._table[name].value = value
            self._table[name].initialized = True

    def mark_initialized(self, name: str):
        if name in self._table:
            self._table[name].initialized = True

    # ── temporaries ────────────────────────────────────────

    def new_temp(self, type_: str) -> str:
        self._temp_counter += 1
        name = f"t{self._temp_counter}"
        self.insert(name, type_, scope='temp', line=0, temp=True)
        return name

    # ── display ────────────────────────────────────────────

    def print_table(self):
        print("\n" + "=" * 70)
        print("  SYMBOL TABLE")
        print("=" * 70)
        user_syms = [s for s in self._table.values() if not s.temp]
        temp_syms = [s for s in self._table.values() if s.temp]

        def _print_section(syms: List[Symbol], title: str):
            if not syms:
                return
            print(f"\n  {title}")
            print(f"  {'NAME':<14} {'TYPE':<8} {'SCOPE':<10} {'LINE':<6} {'INIT':<6} {'VALUE'}")
            print("  " + "-" * 58)
            for s in syms:
                val_str = str(s.value) if s.value is not None else '—'
                init_str = '✓' if s.initialized else '✗'
                print(f"  {s.name:<14} {s.type:<8} {s.scope:<10} "
                      f"{s.line_declared:<6} {init_str:<6} {val_str}")

        _print_section(user_syms, "User-defined Variables")
        _print_section(temp_syms, "Compiler Temporaries")
        print()

    def all_symbols(self) -> List[Symbol]:
        return list(self._table.values())
