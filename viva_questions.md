# Compiler Design: Viva Questions

## 20 Technical Questions

1. **What is a Compiler?**
   *A program that translates source code from a high-level programming language to a lower-level language (e.g., machine code).*

2. **What are the main phases of a compiler?**
   *Lexical Analysis, Syntax Analysis, Semantic Analysis, Intermediate Code Generation, Code Optimization, and Code Generation.*

3. **What is a DSL?**
   *Domain-Specific Language; a language specialized to a particular application domain (like FinScript for financial rules), unlike general-purpose languages like C++.*

4. **What does the Lexical Analyzer do?**
   *It reads input characters and groups them into meaningful sequences called tokens.*

5. **What is a Token?**
   *A sequence of characters having a collective meaning, e.g., keywords, identifiers, constants.*

6. **How are tokens described defined?**
   *Typically using Regular Expressions.*

7. **What is the output of Syntax Analysis?**
   *A Parse Tree or Abstract Syntax Tree (AST).*

8. **What grammar does a Parser use?**
   *Context-Free Grammar (CFG).*

9. **What tool did you use for Lexing and Parsing?**
   *PLY (Python Lex-Yacc).*

10. **What is Semantic Analysis?**
    *It checks if the parse tree follows the rules of the language (e.g., type checking, declaring variables before use).*

11. **What is a Symbol Table?**
    *A dictionary/table maintained by the compiler to keep track of semantics—variables, their types, and scopes.*

12. **What is an AST (Abstract Syntax Tree)?**
    *A tree representation of the abstract syntactic structure of source code, simpler than a full parse tree.*

13. **What is LLVM?**
    *LLVM is a compiler infrastructure project that acts as a backend framework, which provides Intermediate Representation (IR), optimizations, and native code generation.*

14. **What does `llvmlite` do here?**
    *It is a Python binding for LLVM, allowing Python code to construct and execute LLVM IR.*

15. **What is JIT Compiler?**
    *Just-In-Time Compiler. It executes code by translating IR to machine code dynamically right before execution.*

16. **What is Constant Folding?**
    *An optimization that evaluates constant expressions at compile time rather than computing them at runtime.*

17. **What is Dead Code Elimination?**
    *An optimization that removes code that does not affect the program results.*

18. **Why generate Intermediate Code rather than Machine Code directly?**
    *To separate the frontend (language specific) from the backend (architecture specific). It makes the compiler modular and easily retargetable to different CPUs.*

19. **What is LALR Parsing?**
    *Look-Ahead LR parsing; a bottom-up parsing technique. It is the core algorithm used by tools like Yacc and PLY.*

20. **How does Semantic Error differ from Syntax Error?**
    *A syntax error occurs when code violates grammar rules (e.g., missing semicolon). Semantic error occurs when meaning is wrong (e.g., assigning a string to an integer variable).*

---
## 10 Tricky Questions

21. **If we add strings to FinScript, what challenges arise in LLVM Codegen?**
    *LLVM allocates memory statically or dynamically. We would need to manage heap allocations (`malloc`), string length tracking, and array pointer arithmetic, which is significantly harder than scalars.*

22. **Why didn't we build an interpreter instead of a compiler?**
    *Interpreting AST directly is slower because you traverse it every time. A compiler translates to IR once, and LLVM optimizes it aggressively, offering native runtime speeds.*

23. **What happens if you have an infinite `while` loop, does the compiler freeze?**
    *No, compiling the infinite loop succeeds. The Execution phase (JIT execution) will run infinitely. The compiler itself doesn't evaluate loop bodies unroll unless bounded.*

24. **How would you implement variable scoping (local vs global)?**
    *By maintaining a Stack of Symbol Tables. When entering a `{}` block, push a new table; when exiting, pop it.*

25. **Can your compiler identify unreachable code?**
    *Yes, by running LLVM's `ModulePassManager` with Dead Code Elimination passes on the generated IR.*

26. **Why use `llvmlite` instead of generating assembly language directly?**
    *Assembly is specific to standard CPUs (x86, ARM). By generating LLVM IR, LLVM handles translating it down to *any* CPU Architecture automatically.*

27. **What's the difference between `==` in your parser and `==` in semantic analysis?**
    *In parsing, `==` is just a `RelOp` grammar token. In semantics, we verify if the left and right types of the `==` operator are comparable.*

28. **Is an LL(1) parser faster than LALR(1)? Why use Yacc?**
    *LL(1) (Top-down) is strict and requires removing left recursion. LALR(1) (Bottom-up via Yacc) handles a larger class of grammars elegantly, handling left-recursion efficiently.*

29. **What happens if a user forgets a semicolon? Which phase catches it?**
    *The Parser (Syntax Analyzer) catches it, raising a Syntax Error because the CFG requires statement rules to end with a terminal `;`.*

30. **If you assign `int a = 1.5;` what occurs?**
    *Semantic Analysis phase catches the assignment failure. Since FinScript expects strong typing, it recognizes `a` is `int` and `1.5` is `float` resolving it as a Type Mismatch Semantic Error.*
