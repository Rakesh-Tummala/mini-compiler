"""
semantic.py - Semantic Analyzer for MiniLang Compiler

Checks:
  1. Undeclared variable usage
  2. Re-declaration of variables
  3. Use before initialization (warning, not error)
  4. Type compatibility (int op float → float, etc.)
  5. Annotates AST nodes with resolved types
"""

from typing import List
from parser import (ASTNode, Program, DeclStmt, AssignStmt, IfStmt,
                    WhileStmt, PrintStmt, BinOp, UnaryOp,
                    IntLiteral, FloatLiteral, Identifier)
from symbol_table import SymbolTable


class SemanticError(Exception):
    def __init__(self, message: str, line: int):
        super().__init__(message)
        self.line = line


class SemanticAnalyzer:
    def __init__(self, symbol_table: SymbolTable):
        self.st = symbol_table
        self.errors: List[str] = []
        self.warnings: List[str] = []

    # ── entry point ────────────────────────────────────────

    def analyze(self, tree: Program):
        for stmt in tree.statements:
            self._check_stmt(stmt)
        self._report()

    # ── statement dispatch ─────────────────────────────────

    def _check_stmt(self, node: ASTNode):
        if isinstance(node, DeclStmt):
            self._decl(node)
        elif isinstance(node, AssignStmt):
            self._assign(node)
        elif isinstance(node, IfStmt):
            self._if(node)
        elif isinstance(node, WhileStmt):
            self._while(node)
        elif isinstance(node, PrintStmt):
            self._print(node)

    def _decl(self, node: DeclStmt):
        if self.st.lookup(node.name):
            self.errors.append(
                f"SemanticError [line {node.line}]: Variable '{node.name}' already declared.")
            return
        self.st.insert(node.name, node.var_type, 'global', node.line)
        if node.init_expr:
            expr_type = self._check_expr(node.init_expr)
            # coerce: int literal → float is fine
            if not self._compatible(node.var_type, expr_type):
                self.errors.append(
                    f"SemanticError [line {node.line}]: Cannot assign {expr_type} "
                    f"to variable '{node.name}' of type {node.var_type}.")
            self.st.mark_initialized(node.name)

    def _assign(self, node: AssignStmt):
        sym = self.st.lookup(node.name)
        if not sym:
            self.errors.append(
                f"SemanticError [line {node.line}]: Undeclared variable '{node.name}'.")
            return
        expr_type = self._check_expr(node.expr)
        if not self._compatible(sym.type, expr_type):
            self.errors.append(
                f"SemanticError [line {node.line}]: Cannot assign {expr_type} "
                f"to variable '{node.name}' of type {sym.type}.")
        self.st.mark_initialized(node.name)

    def _if(self, node: IfStmt):
        self._check_expr(node.condition)
        for s in node.then_block:
            self._check_stmt(s)
        if node.else_block:
            for s in node.else_block:
                self._check_stmt(s)

    def _while(self, node: WhileStmt):
        self._check_expr(node.condition)
        for s in node.body:
            self._check_stmt(s)

    def _print(self, node: PrintStmt):
        self._check_expr(node.expr)

    # ── expression type inference ──────────────────────────

    def _check_expr(self, node: ASTNode) -> str:
        if isinstance(node, IntLiteral):
            return 'int'
        elif isinstance(node, FloatLiteral):
            return 'float'
        elif isinstance(node, Identifier):
            sym = self.st.lookup(node.name)
            if not sym:
                self.errors.append(
                    f"SemanticError [line {node.line}]: Undeclared variable '{node.name}'.")
                node.inferred_type = 'int'   # fallback
                return 'int'
            if not sym.initialized:
                self.warnings.append(
                    f"Warning [line {node.line}]: Variable '{node.name}' used before initialization.")
            node.inferred_type = sym.type
            return sym.type
        elif isinstance(node, UnaryOp):
            t = self._check_expr(node.operand)
            node.result_type = t
            return t
        elif isinstance(node, BinOp):
            lt = self._check_expr(node.left)
            rt = self._check_expr(node.right)
            result = self._result_type(lt, rt, node.op)
            node.result_type = result
            return result
        return 'int'

    # ── type rules ─────────────────────────────────────────

    @staticmethod
    def _compatible(declared: str, assigned: str) -> bool:
        """float can hold int; int cannot hold float (strict downcast)."""
        if declared == assigned:
            return True
        if declared == 'float' and assigned == 'int':
            return True
        return False

    @staticmethod
    def _result_type(lt: str, rt: str, op: str) -> str:
        """Comparison ops always produce int (0/1). Others promote to float if needed."""
        if op in ('>', '<', '>=', '<=', '==', '!='):
            return 'int'
        if lt == 'float' or rt == 'float':
            return 'float'
        return 'int'

    # ── reporting ──────────────────────────────────────────

    def _report(self):
        print("\n" + "=" * 55)
        print("  SEMANTIC ANALYSIS")
        print("=" * 55)
        if not self.errors and not self.warnings:
            print("  ✓ No semantic errors or warnings found.")
        for w in self.warnings:
            print(f"  ⚠  {w}")
        for e in self.errors:
            print(f"  ✗  {e}")

    @property
    def has_errors(self):
        return len(self.errors) > 0
