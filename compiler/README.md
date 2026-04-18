# MiniLang Compiler — Compiler Design Project

A complete, hand-written compiler for a small imperative language called **MiniLang**,
implemented in pure Python with no third-party dependencies.

---

## Folder Structure

```
minilang_compiler/
├── main.py              # Compiler driver / entry point
├── lexer.py             # Phase 1 – Lexical Analyzer (Tokenizer)
├── parser.py            # Phase 2 – Recursive Descent Parser + AST nodes
├── semantic.py          # Phase 3 – Semantic Analyzer
├── intermediate_code.py # Phase 4 – Three Address Code (TAC) Generator
├── symbol_table.py      # Symbol Table (used across phases)
├── README.md            # This file
└── tests/
    ├── test1_basic.ml   # Basic declarations, assignment, if
    ├── test2_while.ml   # While loop
    ├── test3_errors.ml  # Semantic error detection
    └── test4_float.ml   # Float arithmetic + if-else
```

---

## Requirements

- Python 3.8 or higher
- No external packages needed (pure stdlib)

---

## How to Run

### Compile a source file
```bash
python main.py tests/test1_basic.ml
```

### Run all built-in demo programs interactively
```bash
python main.py --demo
```

---

## MiniLang Language Reference

### Types
```
int    – 32-bit integer
float  – double-precision floating point
```

### Declarations
```
int x;
int y = 10;
float pi = 3.14;
```

### Assignment
```
x = y + 5;
```

### Arithmetic operators
```
+  -  *  /
```

### Comparison operators
```
>  <  >=  <=  ==  !=
```

### Control flow
```
if (condition) {
    ...
} else {
    ...
}

while (condition) {
    ...
}
```

### Print
```
print(expression);
```

### Comments
```
// single-line comment
```

---

## Compiler Phases

### Phase 1 — Lexical Analysis (`lexer.py`)
Converts raw source text into a stream of typed tokens using Python's `re` module
and a single compiled master regex pattern.

**Token types:** INT, FLOAT, IF, ELSE, WHILE, PRINT, ID, INT_LIT, FLOAT_LIT,
GT, LT, GEQ, LEQ, EQ, NEQ, ASSIGN, PLUS, MINUS, MUL, DIV, LPAREN, RPAREN,
LBRACE, RBRACE, SEMICOLON

Each token records: **type**, **value**, **line**, **col**.

### Phase 2 — Syntax Analysis (`parser.py`)
Implements a hand-written **Recursive Descent Parser** following this grammar:

```
program        → statement*
statement      → decl_stmt | assign_stmt | if_stmt | while_stmt | print_stmt
decl_stmt      → ('int'|'float') ID ('=' expr)? ';'
assign_stmt    → ID '=' expr ';'
if_stmt        → 'if' '(' expr ')' block ('else' block)?
while_stmt     → 'while' '(' expr ')' block
print_stmt     → 'print' '(' expr ')' ';'
block          → '{' statement* '}'
expr           → comparison
comparison     → addition (CMP_OP addition)?
addition       → multiplication (('+' | '-') multiplication)*
multiplication → unary (('*' | '/') unary)*
unary          → '-' unary | primary
primary        → INT_LIT | FLOAT_LIT | ID | '(' expr ')'
```

Produces an **Abstract Syntax Tree (AST)** with a printed tree view.
Includes **panic-mode error recovery** (skips to next `;` or `}` on error).

**AST Node types:** Program, DeclStmt, AssignStmt, IfStmt, WhileStmt,
PrintStmt, BinOp, UnaryOp, IntLiteral, FloatLiteral, Identifier

### Phase 3 — Semantic Analysis (`semantic.py`)
Walks the AST and enforces language rules:

| Check | Action |
|---|---|
| Variable declared twice | Error |
| Variable used without declaration | Error |
| Variable used before initialization | Warning |
| Type mismatch in assignment (e.g. float → int) | Error |
| Type promotion (int → float) | Allowed, annotated |

Annotates each `BinOp` and `Identifier` node with its resolved type.

### Symbol Table (`symbol_table.py`)
A flat hash-map of `Symbol` records with fields:
**name, type, scope, line_declared, value, initialized, temp**

Supports user variables and compiler-generated temporaries (`t1`, `t2`, …).

### Phase 4 — Intermediate Code Generation (`intermediate_code.py`)
Generates **Three Address Code (TAC)** — each instruction has at most one
operator and three operands.

**Instruction set:**

| Instruction | Example |
|---|---|
| Declare | `declare int x` |
| Copy | `x = t1` |
| BinOp | `t1 = a + b` |
| UnaryOp | `t1 = -x` |
| Label | `L1:` |
| CondJump | `ifFalse t2 goto L1` |
| UnconditionalJump | `goto L1` |
| Print | `print x` |

---

## Sample Test Cases

### Test 1 — Basic (`tests/test1_basic.ml`)
```
int a = 5;
int b = 10;
int c;
c = a + b;
if (c > 10) {
    print(c);
}
```

**TAC Output:**
```
    1.  declare int a
    2.  a = 5
    3.  declare int b
    4.  b = 10
    5.  declare int c
    6.  t1 = a + b
    7.  c = t1
    8.  t2 = c > 10
    9.  ifFalse t2 goto L1
   10.  print c
L1:
```

---

### Test 2 — While Loop (`tests/test2_while.ml`)
```
int i = 0;
int sum = 0;
while (i < 5) {
    sum = sum + i;
    i = i + 1;
}
print(sum);
```

**TAC Output:**
```
    1.  declare int i
    2.  i = 0
    3.  declare int sum
    4.  sum = 0
L1:
    6.  t1 = i < 5
    7.  ifFalse t1 goto L2
    8.  t2 = sum + i
    9.  sum = t2
   10.  t3 = i + 1
   11.  i = t3
   12.  goto L1
L2:
   14.  print sum
```

---

### Test 3 — Semantic Errors (`tests/test3_errors.ml`)
```
int x = 5;
int x = 10;   // re-declaration error
y = x + 1;    // undeclared variable y
```

**Output:**
```
SemanticError [line 3]: Variable 'x' already declared.
SemanticError [line 4]: Undeclared variable 'y'.
```

---

### Test 4 — Float Arithmetic (`tests/test4_float.ml`)
```
float pi = 3.14;
float r = 2.5;
float area;
area = pi * r;
if (area > 7.0) {
    print(area);
} else {
    print(r);
}
```

---

## Design Decisions

1. **No external libraries** — everything built from Python stdlib (`re`, typing).
2. **Recursive Descent** over LALR/yacc — more readable, easier to map to grammar rules directly for academic submission.
3. **Single-pass semantic + symbol table** — the semantic analyser populates the symbol table in one AST walk; code gen reads from it in a second walk.
4. **TAC as objects** — each instruction is a Python dataclass, making it trivial to extend (e.g., add optimisation passes or backend code generation).
5. **Panic-mode recovery** — the parser skips to the next statement boundary on error, so multiple errors can be reported in one run.

---

## Possible Extensions (for bonus marks)

- **Register allocation** — map temporaries to a fixed register file
- **Peephole optimisation** — eliminate redundant `t1 = a; x = t1` sequences
- **Code generation** — translate TAC to x86-64 or MIPS assembly
- **Scoped symbol table** — support local variables inside functions
- **Functions** — add `def` declarations with parameters and return values
"# mini-compiler" 
