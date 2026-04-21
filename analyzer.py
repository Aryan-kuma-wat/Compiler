from ast_nodes import *

class SemanticError(Exception):
    pass

class SemanticAnalyzer:
    def __init__(self):
        # symbol table: dict of var_name -> {'type': 'int'|'float'}
        self.symbol_table = {}

    def analyze(self, node):
        if isinstance(node, Program):
            for stmt in node.statements:
                self.analyze(stmt)

        elif isinstance(node, VarDecl):
            if node.name.name in self.symbol_table:
                raise SemanticError(f"Line {node.lineno}: Variable '{node.name.name}' already declared.")
            self.symbol_table[node.name.name] = {'type': node.var_type}

        elif isinstance(node, VarDeclAssign):
            if node.name.name in self.symbol_table:
                raise SemanticError(f"Line {node.lineno}: Variable '{node.name.name}' already declared.")
            
            expr_type = self.analyze(node.expr)
            # basic type compatibility check
            if node.var_type != expr_type:
                # allow int assigned to float
                if not (node.var_type == 'float' and expr_type == 'int'):
                    raise SemanticError(f"Line {node.lineno}: Type mismatch. Cannot assign {expr_type} to {node.var_type}.")
            
            self.symbol_table[node.name.name] = {'type': node.var_type}

        elif isinstance(node, AssignStmt):
            if node.name.name not in self.symbol_table:
                raise SemanticError(f"Line {node.lineno}: Variable '{node.name.name}' not declared.")
            
            var_type = self.symbol_table[node.name.name]['type']
            expr_type = self.analyze(node.expr)
            if var_type != expr_type:
                if not (var_type == 'float' and expr_type == 'int'):
                    raise SemanticError(f"Line {node.lineno}: Type mismatch. Cannot assign {expr_type} to {var_type}.")

        elif isinstance(node, PrintStmt):
            self.analyze(node.expr)

        elif isinstance(node, IfStmt):
            self.analyze(node.condition)
            for stmt in node.true_block:
                self.analyze(stmt)
            if node.false_block:
                for stmt in node.false_block:
                    self.analyze(stmt)

        elif isinstance(node, WhileStmt):
            self.analyze(node.condition)
            for stmt in node.body_block:
                self.analyze(stmt)

        elif isinstance(node, RelOp):
            left_type = self.analyze(node.left)
            right_type = self.analyze(node.right)
            if left_type != right_type:
                if not ((left_type == 'int' and right_type == 'float') or (left_type == 'float' and right_type == 'int')):
                    raise SemanticError(f"Line {node.lineno}: Cannot compare {left_type} and {right_type}.")
            return "bool"

        elif isinstance(node, BinOp):
            left_type = self.analyze(node.left)
            right_type = self.analyze(node.right)
            if left_type == 'float' or right_type == 'float':
                return 'float'
            return 'int'

        elif isinstance(node, Identifier):
            if node.name not in self.symbol_table:
                raise SemanticError(f"Line {node.lineno}: Variable '{node.name}' used before declaration.")
            return self.symbol_table[node.name]['type']

        elif isinstance(node, Number):
            return node.type

        else:
            raise SemanticError(f"Unknown AST Node: {type(node)}")

    def get_symbol_table(self):
        return self.symbol_table
