# FinScript compiler

A compiler for FinScript, a small typed language for financial calculations. It turns source code into LLVM IR and runs it as native code.

```
int counter = 0;

while (counter < 5) {
    if (counter == 2) {
        print(999);
    } else {
        print(counter);
    }
    counter = counter + 1;
}
```

This prints `0`, `1`, `999`, `3` and `4`.

## Stages

| Stage | File | What it does |
|---|---|---|
| Lexer | `lexer.py` | Splits source code into tokens with PLY |
| Parser | `fin_parser.py`, `ast_nodes.py` | Builds a syntax tree from an LALR grammar |
| Semantic checks | `analyzer.py` | Catches undeclared variables and type errors, with line numbers |
| Code generation | `llvm_codegen.py` | Emits LLVM IR with `llvmlite` and runs it just in time |

For example, `test3_error.fin` stops with `Semantic Error: Line 6: Variable 'c' not declared.`

## The language

- `int` and `float` variables
- `+`, `-`, `*`, `/` and brackets
- `==`, `!=`, `<`, `>`, `<=` and `>=`
- `if`, `else` and `while`
- `print()`

There are no functions, strings, arrays or user input. A `float` can't be stored in an `int`.

## Run it

```bash
pip install -r requirements.txt
python main.py test2_loops.fin
```

Add `--show-ir` to print the generated LLVM IR.

To see the tokens, syntax tree, IR and output in a browser, run `python app.py` and open http://127.0.0.1:5000. Use it only on your own computer, because it compiles and runs whatever code it's given.

## Tests

```bash
pip install pytest
pytest
```

[`report.md`](report.md) covers the design in more detail. Built as a compiler design course project.
