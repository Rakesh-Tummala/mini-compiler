"""
parser.py - Recursive Descent Parser for MiniLang
Produces an Abstract Syntax Tree (AST).
"""

from __future__ import annotations
from typing import List, Optional
from lexer import Token


# ── AST Node classes ──────────────────────────────────────────

class ASTNode:
    line: int = 0
    def children(self) -> List['ASTNode']: return []
    def node_label(self) -> str: return self.__class__.__name__


class Program(ASTNode):
    def __init__(self, statements, line=0):
        self.statements = statements; self.line = line
    def children(self): return self.statements
    def node_label(self): return "Program"


class DeclStmt(ASTNode):
    def __init__(self, var_type, name, init_expr, line):
        self.var_type = var_type; self.name = name
        self.init_expr = init_expr; self.line = line
    def children(self): return [self.init_expr] if self.init_expr else []
    def node_label(self): return f"Decl({self.var_type} {self.name})"


class AssignStmt(ASTNode):
    def __init__(self, name, expr, line):
        self.name = name; self.expr = expr; self.line = line
    def children(self): return [self.expr]
    def node_label(self): return f"Assign({self.name})"


class IfStmt(ASTNode):
    def __init__(self, condition, then_block, else_block, line):
        self.condition = condition; self.then_block = then_block
        self.else_block = else_block; self.line = line
    def children(self):
        kids = [self.condition] + self.then_block
        if self.else_block: kids += self.else_block
        return kids
    def node_label(self): return "IfStmt"


class WhileStmt(ASTNode):
    def __init__(self, condition, body, line):
        self.condition = condition; self.body = body; self.line = line
    def children(self): return [self.condition] + self.body
    def node_label(self): return "WhileStmt"


class PrintStmt(ASTNode):
    def __init__(self, expr, line):
        self.expr = expr; self.line = line
    def children(self): return [self.expr]
    def node_label(self): return "PrintStmt"


class BinOp(ASTNode):
    def __init__(self, op, left, right, line):
        self.op = op; self.left = left; self.right = right
        self.line = line; self.result_type = ''
    def children(self): return [self.left, self.right]
    def node_label(self): return f"BinOp({self.op})"


class UnaryOp(ASTNode):
    def __init__(self, op, operand, line):
        self.op = op; self.operand = operand
        self.line = line; self.result_type = ''
    def children(self): return [self.operand]
    def node_label(self): return f"UnaryOp({self.op})"


class IntLiteral(ASTNode):
    def __init__(self, value, line):
        self.value = value; self.line = line
    def node_label(self): return f"IntLit({self.value})"


class FloatLiteral(ASTNode):
    def __init__(self, value, line):
        self.value = value; self.line = line
    def node_label(self): return f"FloatLit({self.value})"


class Identifier(ASTNode):
    def __init__(self, name, line):
        self.name = name; self.line = line; self.inferred_type = ''
    def node_label(self): return f"ID({self.name})"


# ── Parser ────────────────────────────────────────────────────

class ParseError(Exception):
    def __init__(self, message, line):
        super().__init__(message); self.line = line


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens; self.pos = 0; self.errors = []

    def _current(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _advance(self):
        tok = self.tokens[self.pos]; self.pos += 1; return tok

    def _expect(self, type_):
        tok = self._current()
        if tok is None:
            raise ParseError(f"Expected '{type_}' but reached end of input", 0)
        if tok.type != type_:
            raise ParseError(
                f"Expected '{type_}' but got '{tok.type}' ('{tok.value}') at line {tok.line}",
                tok.line)
        return self._advance()

    def _match(self, *types):
        tok = self._current()
        return tok is not None and tok.type in types

    def parse(self):
        stmts = []
        while self._current() is not None:
            try:
                stmts.append(self._statement())
            except ParseError as e:
                self.errors.append(f"ParseError: {e}")
                self._synchronize()
        return Program(statements=stmts, line=0)

    def _synchronize(self):
        while self._current() is not None:
            if self._current().type in ('SEMICOLON', 'RBRACE'):
                self._advance(); return
            if self._current().type in ('INT', 'FLOAT', 'IF', 'WHILE', 'PRINT'):
                return
            self._advance()

    def _statement(self):
        tok = self._current()
        if tok is None: raise ParseError("Unexpected end of input", 0)
        if tok.type in ('INT', 'FLOAT'): return self._decl_stmt()
        elif tok.type == 'ID':           return self._assign_stmt()
        elif tok.type == 'IF':           return self._if_stmt()
        elif tok.type == 'WHILE':        return self._while_stmt()
        elif tok.type == 'PRINT':        return self._print_stmt()
        else:
            raise ParseError(f"Unexpected token '{tok.value}' at line {tok.line}", tok.line)

    def _decl_stmt(self):
        type_tok = self._advance()
        name_tok = self._expect('ID')
        init_expr = None
        if self._match('ASSIGN'):
            self._advance(); init_expr = self._expr()
        self._expect('SEMICOLON')
        return DeclStmt(var_type=type_tok.value, name=name_tok.value,
                        init_expr=init_expr, line=type_tok.line)

    def _assign_stmt(self):
        name_tok = self._advance()
        self._expect('ASSIGN')
        expr = self._expr()
        self._expect('SEMICOLON')
        return AssignStmt(name=name_tok.value, expr=expr, line=name_tok.line)

    def _if_stmt(self):
        if_tok = self._advance()
        self._expect('LPAREN'); cond = self._expr(); self._expect('RPAREN')
        then_block = self._block()
        else_block = None
        if self._match('ELSE'):
            self._advance(); else_block = self._block()
        return IfStmt(condition=cond, then_block=then_block,
                      else_block=else_block, line=if_tok.line)

    def _while_stmt(self):
        while_tok = self._advance()
        self._expect('LPAREN'); cond = self._expr(); self._expect('RPAREN')
        body = self._block()
        return WhileStmt(condition=cond, body=body, line=while_tok.line)

    def _print_stmt(self):
        print_tok = self._advance()
        self._expect('LPAREN'); expr = self._expr(); self._expect('RPAREN')
        self._expect('SEMICOLON')
        return PrintStmt(expr=expr, line=print_tok.line)

    def _block(self):
        self._expect('LBRACE')
        stmts = []
        while self._current() is not None and not self._match('RBRACE'):
            try:
                stmts.append(self._statement())
            except ParseError as e:
                self.errors.append(f"ParseError: {e}"); self._synchronize()
        self._expect('RBRACE')
        return stmts

    _CMP_OPS = ('GT', 'LT', 'GEQ', 'LEQ', 'EQ', 'NEQ')

    def _expr(self):      return self._comparison()

    def _comparison(self):
        left = self._addition()
        if self._match(*self._CMP_OPS):
            op_tok = self._advance()
            right = self._addition()
            return BinOp(op=op_tok.value, left=left, right=right, line=op_tok.line)
        return left

    def _addition(self):
        node = self._multiplication()
        while self._match('PLUS', 'MINUS'):
            op_tok = self._advance(); right = self._multiplication()
            node = BinOp(op=op_tok.value, left=node, right=right, line=op_tok.line)
        return node

    def _multiplication(self):
        node = self._unary()
        while self._match('MUL', 'DIV'):
            op_tok = self._advance(); right = self._unary()
            node = BinOp(op=op_tok.value, left=node, right=right, line=op_tok.line)
        return node

    def _unary(self):
        if self._match('MINUS'):
            op_tok = self._advance()
            return UnaryOp(op='-', operand=self._unary(), line=op_tok.line)
        return self._primary()

    def _primary(self):
        tok = self._current()
        if tok is None: raise ParseError("Unexpected end of input in expression", 0)
        if tok.type == 'INT_LIT':
            self._advance(); return IntLiteral(value=int(tok.value), line=tok.line)
        elif tok.type == 'FLOAT_LIT':
            self._advance(); return FloatLiteral(value=float(tok.value), line=tok.line)
        elif tok.type == 'ID':
            self._advance(); return Identifier(name=tok.value, line=tok.line)
        elif tok.type == 'LPAREN':
            self._advance(); expr = self._expr(); self._expect('RPAREN'); return expr
        else:
            raise ParseError(
                f"Unexpected token '{tok.value}' in expression at line {tok.line}", tok.line)


# ── AST pretty-printer ─────────────────────────────────────────

def print_ast(node, prefix='', is_last=True):
    connector = '└── ' if is_last else '├── '
    print(prefix + connector + node.node_label())
    child_prefix = prefix + ('    ' if is_last else '│   ')
    kids = node.children()
    for i, child in enumerate(kids):
        print_ast(child, child_prefix, i == len(kids) - 1)


def display_ast(tree):
    print("\n" + "=" * 55)
    print("  PARSE TREE (Abstract Syntax Tree)")
    print("=" * 55)
    print_ast(tree)
