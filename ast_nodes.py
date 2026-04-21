class ASTNode:
    def __init__(self, lineno=0):
        self.lineno = lineno

class Program(ASTNode):
    def __init__(self, statements):
        super().__init__()
        self.statements = statements

    def __repr__(self):
        return f"Program({self.statements})"

class Number(ASTNode):
    def __init__(self, value, num_type, lineno):
        super().__init__(lineno)
        self.value = value
        self.type = num_type # 'int' or 'float'

    def __repr__(self):
        return f"Number({self.value}, {self.type})"

class Identifier(ASTNode):
    def __init__(self, name, lineno):
        super().__init__(lineno)
        self.name = name

    def __repr__(self):
        return f"Identifier('{self.name}')"

class BinOp(ASTNode):
    def __init__(self, left, op, right, lineno):
        super().__init__(lineno)
        self.left = left
        self.op = op
        self.right = right

    def __repr__(self):
        return f"BinOp({self.op}, {self.left}, {self.right})"

class RelOp(ASTNode):
    def __init__(self, left, op, right, lineno):
        super().__init__(lineno)
        self.left = left
        self.op = op
        self.right = right

    def __repr__(self):
        return f"RelOp({self.op}, {self.left}, {self.right})"

class VarDecl(ASTNode):
    def __init__(self, var_type, name, lineno):
        super().__init__(lineno)
        self.var_type = var_type
        self.name = name

    def __repr__(self):
        return f"VarDecl({self.var_type}, {self.name})"

class AssignStmt(ASTNode):
    def __init__(self, name, expr, lineno):
        super().__init__(lineno)
        self.name = name
        self.expr = expr

    def __repr__(self):
        return f"AssignStmt({self.name}, {self.expr})"

class VarDeclAssign(ASTNode):
    def __init__(self, var_type, name, expr, lineno):
        super().__init__(lineno)
        self.var_type = var_type
        self.name = name
        self.expr = expr

    def __repr__(self):
        return f"VarDeclAssign({self.var_type}, {self.name}, {self.expr})"

class IfStmt(ASTNode):
    def __init__(self, condition, true_block, false_block, lineno):
        super().__init__(lineno)
        self.condition = condition
        self.true_block = true_block
        self.false_block = false_block

    def __repr__(self):
        return f"IfStmt({self.condition}, {self.true_block}, {self.false_block})"

class WhileStmt(ASTNode):
    def __init__(self, condition, body_block, lineno):
        super().__init__(lineno)
        self.condition = condition
        self.body_block = body_block

    def __repr__(self):
        return f"WhileStmt({self.condition}, {self.body_block})"

class PrintStmt(ASTNode):
    def __init__(self, expr, lineno):
        super().__init__(lineno)
        self.expr = expr

    def __repr__(self):
        return f"PrintStmt({self.expr})"
