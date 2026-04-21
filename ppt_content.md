# PowerPoint Content: Design of an End-to-End Compiler

## Slide 1: Title Slide
* **Title:** Design of an End-to-End Compiler for a Custom DSL
* **Subtitle:** Introducing "FinScript" - The Financial Rule Engine
* **Presenter:** [Your Name / Team]
* **Course:** Compiler Design

## Slide 2: Problem Statement
* Standard programming languages are often complex for specific domains like simple business or financial rules.
* **Goal:** Create a Domain-Specific Language (DSL) that is simple to learn but compiled effectively to native machine code.
* **Solution:** A full compiler translating a custom language directly to LLVM Intermediate Representation, featuring extreme execution performance.

## Slide 3: FinScript - DSL Overview
* **Name:** FinScript
* **Syntax Style:** C / Java / Python inspired procedural logic.
* **Features:** 
  * Strongly typed (`int`, `float`).
  * Arithmetic operations (`+`, `-`, `*`, `/`).
  * Control structures (`if-else`, `while`).
  * Basic IO (`print`).
* **Example:** `int principal = 1000; float rate = 0.05; print(principal * rate);`

## Slide 4: Compiler Architecture Diagram
* [Show the Mermaid Diagram from Report]
* Source Code $\rightarrow$ Lexer $\rightarrow$ Tokens
* Tokens $\rightarrow$ Parser $\rightarrow$ Abstract Syntax Tree
* AST $\rightarrow$ Semantic Analyzer $\rightarrow$ Verified AST
* Verified AST $\rightarrow$ Code Generator $\rightarrow$ LLVM IR

## Slide 5: Lexical & Syntax Analysis
* **Lexer:** Written using `PLY` in Python. Converts raw characters into tokens like `IF`, `WHILE`, `NUMBER`, `ID`.
* **Parser:** Uses a Context-Free Grammar. Evaluates precedence rules and creates Tree Nodes (AST).
  * Example Node: `AssignStmt(Target, Expression)`

## Slide 6: Semantic Analysis
* The checking phase. Does the code make logical sense?
* **Symbol Table:** Remembers previously declared variables.
* **Type Validation:** You can't add an undeclared variable, and you can't put a `float` into an `int`, preventing runtime crashes.

## Slide 7: Intermediate Code Generation (LLVM)
* **What is LLVM IR?** A low-level instruction set used natively by systems to optimize and compile code.
* Our Python generator traverses the AST and translates it to `llvm` memory allocation (`alloca`), loops, branches, and math logic.
* This is where "Toy DSLs" become "Production-Grade Executables".

## Slide 8: Execution & Testing (Demo)
* *Demonstrate running `python main.py examples/test1_basic.fin`*
* *Show the ability to track variables and apply accurate math logic.*
* *Run the semantic error check to prove validation.*

## Slide 9: Conclusion and Future Scope
* **Conclusion:** Successfully built a full-chain compiler using PLY and LLVM in Python.
* **Future Work:**
  * Add Functions and Returns.
  * Adding Arrays / Lists.
  * String processing.
