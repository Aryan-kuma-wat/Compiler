# Design of an End-to-End Compiler for a Custom Domain-Specific Language (DSL)

## 1. Introduction
This project implements a fully functional compiler for a simple custom Domain-Specific Language (DSL) named **FinScript**. FinScript is designed to write financial models, calculations, and rules. The project covers all phases of compilation: Lexical Analysis, Syntax Analysis, Semantic Analysis, Intermediate Representation Generation, and Just-In-Time Code Execution using LLVM.

## 2. Objective
* To build a custom compiler for a unique DSL using Python.
* To convert DSL source code into LLVM Intermediate Representation (IR).
* To execute the resulting LLVM IR natively using Python's `llvmlite` execution engine.
* To demonstrate deep understanding of compiler design principles, including lexical tokenization, context-free grammars, abstract syntax trees, symbol tables, and code generation.

## 3. DSL Design: FinScript
**Characteristics:**
* Strongly typed procedures (`int`, `float`)
* Focus on arithmetic and logical rules.
* Supports sequence of statements, conditions `if-else`, loops `while`, and `print()` output.

**Sample Code:**
```finscript
int principal = 1000;
float rate = 0.05;
print(principal * rate);
```

## 4. Compiler Architecture Diagram
The compiler pipeline follows the standard structure:

```mermaid
graph TD;
    A[Source Code] -->|Lexer| B[Tokens]
    B -->|Parser PLY| C[Abstract Syntax Tree AST]
    C -->|Semantic Analyzer| D[Annotated AST + Symbol Table]
    D -->|LLVM Codegen| E[LLVM Intermediate Representation]
    E -->|MCJIT Execution Engine| F[Native Machine Code Output]
```

## 5. Lexical Analysis
Implemented using Python's `PLY` (`lex`). It translates the stream of characters into a sequence of meaningful tokens, discarding whitespace and comments.
Tokens identified: `NUMBER`, `FLOAT_NUMBER`, `ID`, keywords (`int`, `float`, `if`, `while`, `print`), math operators (`+`, `-`, `*`, `/`), relational operators (`==`, `<`), punctuation (`{`, `}`, `;`).

## 6. Syntax Analysis
Implemented using Python's `PLY` (`yacc`). Based on an LALR(1) parsing technique, it maps the tokens to rules defined in a Context-Free Grammar (CFG), and actions generate objects corresponding to an Abstract Syntax Tree (AST).
* Every construct, e.g., an assignment, turns into an AST component like `AssignStmt(TargetId, Expression)`.

## 7. Semantic Analysis
Traverses the AST to ensure the code is semantically valid according to language rules.
* **Symbol Table Management:** A dictionary maps variables to their declared scope and type.
* **Type Checking:** Ensures a `float` cannot be placed into an `int`, and variables are not used before assignment.
* **Action:** Throws `SemanticError` with line numbers if invalid code is detected.

## 8. Intermediate Code Generation
Converts the semantically checked AST into LLVM IR. We implemented a visitor inside `LLVMCodeGenerator` that uses the `llvmlite` API (`ir.IRBuilder`) to trace out instructions. Variable declarations emit `alloca` (memory allocations on the stack), assignments emit `store` instructions, and reading variables emit `load` instructions. Control flows (`while`, `if`) use basic block branching (`cbranch`).

## 9. Code Generation & Execution
Using LLVM's execution engine (`binding.create_mcjit_compiler`), the module containing the generated LLVM IR is parsed and compiled natively in-memory (JIT - Just-In-Time).
* We generate a function wrapping the code and execute it via `ctypes` bindings.
* LLVM natively optimizes intermediate instructions using Constant Folding during lowering.

## 10. Testing & Results
We created three distinct testing scripts:
* **test1_basic.fin**: Basic var allocation and math evaluation. Outputs properly computed answers.
* **test2_loops.fin**: Runs a `while` and `if-else` branch testing block. Verification of basic block branching architecture passing.
* **test3_error.fin**: Successfully caught semantic violations (using without declaring, incompatible types).

## 11. Conclusion
Writing an end-to-end compiler with LLVM ensures a high degree of integration and speed. It demonstrates clear understanding of theoretical bounds applied effectively within a real toolchain. FinScript successfully works as a procedural proof-of-concept for domain rule execution.

## 12. References
* Aho, A. V., Lam, M. S., Sethi, R., & Ullman, J. D. (2006). *Compilers: Principles, Techniques, and Tools*.
* `llvmlite` Documentation.
* `PLY` (Python Lex-Yacc) Documentation.
