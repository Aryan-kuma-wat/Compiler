import sys
import os

from lexer import lexer
from fin_parser import parse_code
from analyzer import SemanticAnalyzer, SemanticError
from llvm_codegen import LLVMCodeGenerator

def compile_and_run(source_code, show_ast=False, show_ir=False):
    print("--- 1. Lexical & Syntax Analysis ---")
    ast = parse_code(source_code)
    if not ast:
        print("Parsing failed.")
        return

    if show_ast:
        print(ast)

    print("--- 2. Semantic Analysis ---")
    semantic = SemanticAnalyzer()
    try:
        semantic.analyze(ast)
        print("Semantic analysis passed.")
    except SemanticError as e:
        print(f"Semantic Error: {e}")
        return

    print("--- 3. LLVM IR Generation ---")
    codegen = LLVMCodeGenerator()
    codegen.generate(ast)
    
    if show_ir:
        print("Generated LLVM IR:")
        print(str(codegen.module))
        
    print("--- 4. Execution (JIT) ---")
    print("Output:", flush=True)
    sys.stdout.flush()
    # We execute it natively, the output format is driven by printf logic
    codegen.execute_ir()
    print("\nExecution Finished.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <source_file.fin> [--show-ir] [--show-ast]")
        sys.exit(1)
        
    filename = sys.argv[1]
    show_ir = "--show-ir" in sys.argv
    show_ast = "--show-ast" in sys.argv
    
    with open(filename, 'r') as f:
        source_code = f.read()
        
    compile_and_run(source_code, show_ast=show_ast, show_ir=show_ir)
