from llvmlite import ir, binding
from ast_nodes import *

class LLVMCodeGenerator:
    def __init__(self):
        # Initialize LLVM
        binding.initialize()
        binding.initialize_native_target()
        binding.initialize_native_asmprinter()

        # Create module, builder and function
        self.module = ir.Module(name="finscript_module")
        
        # Define printf function for our print statements
        printf_ty = ir.FunctionType(ir.IntType(32), [ir.IntType(8).as_pointer()], var_arg=True)
        self.printf = ir.Function(self.module, printf_ty, name="printf")

        # Define main function
        main_type = ir.FunctionType(ir.IntType(32), [])
        self.main_func = ir.Function(self.module, main_type, name="main")
        
        # Create block and builder for main
        block = self.main_func.append_basic_block(name="entry")
        self.builder = ir.IRBuilder(block)
        
        # Symbol table to track allocated variables (pointers)
        self.variables = {}
        
        # Store format strings
        self.int_fmt = self.add_global_string("%d\n", "int_fmt")
        self.float_fmt = self.add_global_string("%f\n", "float_fmt")

    def add_global_string(self, string_val, name):
        """Helper to create global strings for printf"""
        string_val += '\0'
        char_type = ir.IntType(8)
        string_type = ir.ArrayType(char_type, len(string_val))
        global_str = ir.GlobalVariable(self.module, string_type, name=name)
        global_str.linkage = 'internal'
        global_str.global_constant = True
        global_str.initializer = ir.Constant(string_type, bytearray(string_val.encode('utf8')))
        return global_str

    def get_llvm_type(self, type_str):
        if type_str == 'int':
            return ir.IntType(32)
        elif type_str == 'float':
            return ir.DoubleType()
        return None

    def generate(self, node):
        if isinstance(node, Program):
            for stmt in node.statements:
                self.generate(stmt)
            # End of main
            self.builder.ret(ir.Constant(ir.IntType(32), 0))
            return self.module

        elif isinstance(node, VarDecl) or isinstance(node, VarDeclAssign):
            var_type = self.get_llvm_type(node.var_type)
            alloc = self.builder.alloca(var_type, name=node.name.name)
            self.variables[node.name.name] = alloc
            
            if isinstance(node, VarDeclAssign):
                val = self.generate(node.expr)
                # Cast if needed (e.g., int to float)
                if node.var_type == 'float' and val.type == ir.IntType(32):
                    val = self.builder.sitofp(val, ir.DoubleType())
                self.builder.store(val, alloc)

        elif isinstance(node, AssignStmt):
            val = self.generate(node.expr)
            alloc = self.variables[node.name.name]
            # Handle float casting implicitly if needed based on alloc type
            alloc_type = alloc.type.pointee
            if alloc_type == ir.DoubleType() and val.type == ir.IntType(32):
                val = self.builder.sitofp(val, ir.DoubleType())
            self.builder.store(val, alloc)

        elif isinstance(node, PrintStmt):
            val = self.generate(node.expr)
            if val.type == ir.IntType(32):
                fmt_ptr = self.builder.bitcast(self.int_fmt, ir.IntType(8).as_pointer())
                self.builder.call(self.printf, [fmt_ptr, val])
            elif val.type == ir.DoubleType():
                fmt_ptr = self.builder.bitcast(self.float_fmt, ir.IntType(8).as_pointer())
                self.builder.call(self.printf, [fmt_ptr, val])

        elif isinstance(node, IfStmt):
            cond_val = self.generate(node.condition)
            
            true_block = self.main_func.append_basic_block(name="if.then")
            false_block = self.main_func.append_basic_block(name="if.else") if node.false_block else None
            end_block = self.main_func.append_basic_block(name="if.end")
            
            if node.false_block:
                self.builder.cbranch(cond_val, true_block, false_block)
            else:
                self.builder.cbranch(cond_val, true_block, end_block)
                
            # True block
            self.builder.position_at_end(true_block)
            for stmt in node.true_block:
                self.generate(stmt)
            self.builder.branch(end_block)
            
            # False block
            if node.false_block:
                self.builder.position_at_end(false_block)
                for stmt in node.false_block:
                    self.generate(stmt)
                self.builder.branch(end_block)
                
            self.builder.position_at_end(end_block)

        elif isinstance(node, WhileStmt):
            cond_block = self.main_func.append_basic_block(name="while.cond")
            body_block = self.main_func.append_basic_block(name="while.body")
            end_block = self.main_func.append_basic_block(name="while.end")
            
            self.builder.branch(cond_block)
            
            # Cond block
            self.builder.position_at_end(cond_block)
            cond_val = self.generate(node.condition)
            self.builder.cbranch(cond_val, body_block, end_block)
            
            # Body block
            self.builder.position_at_end(body_block)
            for stmt in node.body_block:
                self.generate(stmt)
            self.builder.branch(cond_block)
            
            # End block
            self.builder.position_at_end(end_block)

        elif isinstance(node, RelOp):
            left_val = self.generate(node.left)
            right_val = self.generate(node.right)
            
            # Cast up to double if mismatched
            if left_val.type == ir.IntType(32) and right_val.type == ir.DoubleType():
                left_val = self.builder.sitofp(left_val, ir.DoubleType())
            elif left_val.type == ir.DoubleType() and right_val.type == ir.IntType(32):
                right_val = self.builder.sitofp(right_val, ir.DoubleType())
                
            is_float = (left_val.type == ir.DoubleType())
            
            op_map = {
                '==': ('==', 'oeq'),
                '!=': ('!=', 'one'),
                '<': ('<', 'olt'),
                '>': ('>', 'ogt'),
                '<=': ('<=', 'ole'),
                '>=': ('>=', 'oge')
            }
            
            int_op, float_op = op_map[node.op]
            
            if is_float:
                return self.builder.fcmp_ordered(float_op, left_val, right_val)
            else:
                return self.builder.icmp_signed(int_op, left_val, right_val)

        elif isinstance(node, BinOp):
            left_val = self.generate(node.left)
            right_val = self.generate(node.right)
            
            if left_val.type == ir.IntType(32) and right_val.type == ir.DoubleType():
                left_val = self.builder.sitofp(left_val, ir.DoubleType())
            elif left_val.type == ir.DoubleType() and right_val.type == ir.IntType(32):
                right_val = self.builder.sitofp(right_val, ir.DoubleType())
                
            is_float = (left_val.type == ir.DoubleType())
            
            if node.op == '+':
                return self.builder.fadd(left_val, right_val) if is_float else self.builder.add(left_val, right_val)
            elif node.op == '-':
                return self.builder.fsub(left_val, right_val) if is_float else self.builder.sub(left_val, right_val)
            elif node.op == '*':
                return self.builder.fmul(left_val, right_val) if is_float else self.builder.mul(left_val, right_val)
            elif node.op == '/':
                return self.builder.fdiv(left_val, right_val) if is_float else self.builder.sdiv(left_val, right_val)

        elif isinstance(node, Identifier):
            alloc = self.variables[node.name]
            return self.builder.load(alloc)

        elif isinstance(node, Number):
            if node.type == 'int':
                return ir.Constant(ir.IntType(32), node.value)
            else:
                return ir.Constant(ir.DoubleType(), node.value)

    def execute_ir(self):
        """Execute the generated IR directly in memory (JIT)"""
        llvm_ir = str(self.module)
        mod = binding.parse_assembly(llvm_ir)
        mod.verify()
        
        target_machine = binding.Target.from_default_triple().create_target_machine()
        engine = binding.create_mcjit_compiler(mod, target_machine)
        engine.finalize_object()
        
        # Execute main
        main_func_ptr = engine.get_function_address("main")
        import ctypes
        cfunc = ctypes.CFUNCTYPE(ctypes.c_int)(main_func_ptr)
        res = cfunc()
        
        # Flush the C standard output buffer to sync printfs
        import platform
        try:
            if platform.system() == "Windows":
                ctypes.cdll.msvcrt.fflush(None)
            else:
                import ctypes.util
                libc_name = ctypes.util.find_library("c")
                if libc_name:
                    ctypes.CDLL(libc_name).fflush(None)
        except Exception:
            pass
            
        return res
