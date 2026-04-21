import os
import sys
import tempfile
import subprocess
from flask import Flask, request, jsonify, send_file

# Import Compiler Modules
from lexer import lexer
from fin_parser import parse_code, ASTNode, Identifier
from analyzer import SemanticAnalyzer, SemanticError
from llvm_codegen import LLVMCodeGenerator

app = Flask(__name__, static_folder='.', static_url_path='')

# Helper to capture tokens
def get_tokens(code):
    lexer.input(code)
    tokens = []
    # Exhaust iterator
    while True:
        tok = lexer.token()
        if not tok: break
        tokens.append({"type": tok.type, "value": tok.value, "line": tok.lineno})
    return tokens

# Helper to serialize AST to dictionary for tree rendering
def ast_to_dict(node):
    if type(node).__name__ == "list":
        return [ast_to_dict(n) for n in node]
    if not hasattr(node, "__dict__"):
        return str(node)
    
    result = {"name": type(node).__name__}
    children = []
    for k, v in vars(node).items():
        if k == "lineno" or v is None: continue
        
        # Format child name and recursively process
        if isinstance(v, ASTNode) or isinstance(v, list):
            child_repr = ast_to_dict(v)
            if isinstance(child_repr, list):
                children.extend(child_repr)
            else:
                children.append(child_repr)
        else:
            children.append({"name": f"{k}: {v}"})
            
    if children:
        result["children"] = children
    return result

# A helper formatting the dict to a string layout easily if D3 isn't used
def dict_to_string_tree(d, level=0):
    if not isinstance(d, dict): return "  " * level + str(d) + "\n"
    res = "  " * level + d.get("name", "") + "\n"
    for child in d.get("children", []):
        res += dict_to_string_tree(child, level + 1)
    return res

@app.route("/")
def index():
    return send_file("index.html")

@app.route("/compile", methods=["POST"])
def compile_code():
    data = request.json
    source_code = data.get("code", "")
    
    result = {
        "tokens": [],
        "ast": "",
        "ir": "",
        "output": "",
        "errors": ""
    }
    
    try:
        # 1. Lexical Tokens
        result["tokens"] = get_tokens(source_code)
        
        # 2. Parsing (AST)
        ast = parse_code(source_code)
        if not ast:
            result["errors"] += "Syntax Error: Parsing failed.\n"
            return jsonify(result), 400
            
        tree_dict = ast_to_dict(ast)
        result["ast"] = dict_to_string_tree(tree_dict)
        
        # 3. Semantic Analysis
        analyzer = SemanticAnalyzer()
        try:
            analyzer.analyze(ast)
        except SemanticError as e:
            result["errors"] += f"Semantic Error: {str(e)}\n"
            return jsonify(result), 400
            
        # 4. LLVM IR Generation
        # Reset initialize per request via a new instance
        codegen = LLVMCodeGenerator()
        codegen.generate(ast)
        result["ir"] = str(codegen.module)
        
        # 5. Output Execution 
        # Since JIT execution uses ctypes invoking a C printf which skips Python sys.stdout,
        # the safest way to capture the output robustly in a Flask threaded loop without OS pipe conflicts 
        # is running the execution logic as a quick subprocess against our CLI driver.
        # This isolates execution state nicely.
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.fin', delete=False) as tmp:
            tmp.write(source_code)
            tmp_path = tmp.name
        
        try:
            # Call main.py script
            main_script = os.path.join(os.path.dirname(__file__), "main.py")
            process = subprocess.run([sys.executable, main_script, tmp_path], 
                                     capture_output=True, text=True, timeout=5)
            
            output_text = process.stdout
            if process.stderr:
                result["errors"] += process.stderr
            
            # Extract only the "Output:" section from main.py's format
            if "Output:" in output_text:
                exec_out = output_text.split("Output:")[1].split("Execution Finished.")[0].strip()
                result["output"] = exec_out
            else:
                result["output"] = output_text
                
        except subprocess.TimeoutExpired:
            result["errors"] += "Execution Timeout (Infinite Loop?).\n"
        finally:
            os.remove(tmp_path)
            
        return jsonify(result)
        
    except Exception as e:
        result["errors"] += f"Internal Compiler Error: {str(e)}\n"
        return jsonify(result), 500

if __name__ == "__main__":
    # Create static folder safely inside app dir if missing
    os.makedirs("static", exist_ok=True)
    app.run(debug=True, port=5000)
