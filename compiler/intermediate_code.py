"""
intermediate_code.py - Three Address Code (TAC) Generator for MiniLang

TAC instructions produced:
  t1 = a + b          (BinOp)
  t2 = -a             (UnaryOp)
  x = t1              (Copy)
  if t2 goto L1       (CondJump — condition already evaluated)
  ifFalse t2 goto L2  (CondJumpFalse)
  goto L3             (Jump)
  label L1:           (Label)
  print t3            (Print)
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional
from parser import (ASTNode, Program, DeclStmt, AssignStmt, IfStmt,
                    WhileStmt, PrintStmt, BinOp, UnaryOp,
                    IntLiteral, FloatLiteral, Identifier)
from symbol_table import SymbolTable


# ──────────────────────────────────────────────────────────────
# Instruction dataclasses
# ──────────────────────────────────────────────────────────────

@dataclass
class TACInstr:
    """Base class for all TAC instructions."""
    def __str__(self):
        return repr(self)


@dataclass
class Assign(TACInstr):
    dest: str
    src: str
    def __str__(self):
        return f"{self.dest} = {self.src}"


@dataclass
class BinOpInstr(TACInstr):
    dest: str
    left: str
    op: str
    right: str
    def __str__(self):
        return f"{self.dest} = {self.left} {self.op} {self.right}"


@dataclass
class UnaryInstr(TACInstr):
    dest: str
    op: str
    src: str
    def __str__(self):
        return f"{self.dest} = {self.op}{self.src}"


@dataclass
class LabelInstr(TACInstr):
    name: str
    def __str__(self):
        return f"{self.name}:"


@dataclass
class GotoInstr(TACInstr):
    label: str
    def __str__(self):
        return f"goto {self.label}"


@dataclass
class IfGotoInstr(TACInstr):
    cond: str
    label: str
    def __str__(self):
        return f"if {self.cond} goto {self.label}"


@dataclass
class IfFalseGotoInstr(TACInstr):
    cond: str
    label: str
    def __str__(self):
        return f"ifFalse {self.cond} goto {self.label}"


@dataclass
class PrintInstr(TACInstr):
    src: str
    def __str__(self):
        return f"print {self.src}"


@dataclass
class DeclareInstr(TACInstr):
    name: str
    type_: str
    def __str__(self):
        return f"declare {self.type_} {self.name}"


# ──────────────────────────────────────────────────────────────
# Generator
# ──────────────────────────────────────────────────────────────

class CodeGenerator:
    def __init__(self, symbol_table: SymbolTable):
        self.st = symbol_table
        self.code: List[TACInstr] = []
        self._label_counter = 0

    # ── helpers ────────────────────────────────────────────

    def _new_label(self) -> str:
        self._label_counter += 1
        return f"L{self._label_counter}"

    def _emit(self, instr: TACInstr):
        self.code.append(instr)

    # ── entry ──────────────────────────────────────────────

    def generate(self, tree: Program):
        for stmt in tree.statements:
            self._gen_stmt(stmt)

    # ── statements ─────────────────────────────────────────

    def _gen_stmt(self, node: ASTNode):
        if isinstance(node, DeclStmt):
            self._gen_decl(node)
        elif isinstance(node, AssignStmt):
            self._gen_assign(node)
        elif isinstance(node, IfStmt):
            self._gen_if(node)
        elif isinstance(node, WhileStmt):
            self._gen_while(node)
        elif isinstance(node, PrintStmt):
            self._gen_print(node)

    def _gen_decl(self, node: DeclStmt):
        self._emit(DeclareInstr(name=node.name, type_=node.var_type))
        if node.init_expr:
            val = self._gen_expr(node.init_expr)
            self._emit(Assign(dest=node.name, src=val))

    def _gen_assign(self, node: AssignStmt):
        val = self._gen_expr(node.expr)
        self._emit(Assign(dest=node.name, src=val))

    def _gen_if(self, node: IfStmt):
        cond = self._gen_expr(node.condition)
        if node.else_block:
            else_label = self._new_label()
            end_label = self._new_label()
            self._emit(IfFalseGotoInstr(cond=cond, label=else_label))
            for s in node.then_block:
                self._gen_stmt(s)
            self._emit(GotoInstr(label=end_label))
            self._emit(LabelInstr(name=else_label))
            for s in node.else_block:
                self._gen_stmt(s)
            self._emit(LabelInstr(name=end_label))
        else:
            end_label = self._new_label()
            self._emit(IfFalseGotoInstr(cond=cond, label=end_label))
            for s in node.then_block:
                self._gen_stmt(s)
            self._emit(LabelInstr(name=end_label))

    def _gen_while(self, node: WhileStmt):
        start_label = self._new_label()
        end_label = self._new_label()
        self._emit(LabelInstr(name=start_label))
        cond = self._gen_expr(node.condition)
        self._emit(IfFalseGotoInstr(cond=cond, label=end_label))
        for s in node.body:
            self._gen_stmt(s)
        self._emit(GotoInstr(label=start_label))
        self._emit(LabelInstr(name=end_label))

    def _gen_print(self, node: PrintStmt):
        val = self._gen_expr(node.expr)
        self._emit(PrintInstr(src=val))

    # ── expressions (return the name/temp holding the result) ──

    def _gen_expr(self, node: ASTNode) -> str:
        if isinstance(node, IntLiteral):
            return str(node.value)
        elif isinstance(node, FloatLiteral):
            return str(node.value)
        elif isinstance(node, Identifier):
            return node.name
        elif isinstance(node, UnaryOp):
            src = self._gen_expr(node.operand)
            result_type = getattr(node, 'result_type', 'int') or 'int'
            temp = self.st.new_temp(result_type)
            self._emit(UnaryInstr(dest=temp, op=node.op, src=src))
            return temp
        elif isinstance(node, BinOp):
            left = self._gen_expr(node.left)
            right = self._gen_expr(node.right)
            result_type = getattr(node, 'result_type', 'int') or 'int'
            temp = self.st.new_temp(result_type)
            self._emit(BinOpInstr(dest=temp, left=left, op=node.op, right=right))
            return temp
        return '0'   # fallback

    # ── display ────────────────────────────────────────────

    def print_code(self):
        print("\n" + "=" * 55)
        print("  THREE ADDRESS CODE (TAC)")
        print("=" * 55)
        for i, instr in enumerate(self.code, 1):
            s = str(instr)
            if isinstance(instr, LabelInstr):
                print(f"\n{s}")
            else:
                print(f"  {i:>3}.  {s}")
        print()
