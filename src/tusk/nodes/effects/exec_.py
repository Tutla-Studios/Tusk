from tusk.token import Token
from tusk.node import Node
from tusk.nodes.expressions import ExpressionNode

import subprocess
import io
import sys


class ShellNode(Node):
    """
    @tusk.effect shell
    Runs a command in the shell of the machine the bot runs on and gives back what it printed. With
    `capture` the command prints straight to the console instead.
    @tusk.group system
    @tusk.syntax shell <command>
    @tusk.syntax shell capture <command>
    @tusk.returns what the command printed
    @tusk.example
        print shell "ls"
    """
    def __init__(self, token: Token):
        from tusk.variable import types_
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        capture = False
        if self.interpreter.get_next_token().type == "KEYWORD" and self.interpreter.get_next_token().value == "capture":
            self.interpreter.next_token()
            capture = True
        
        if capture:
            self.value = subprocess.run(str((await ExpressionNode(self.interpreter.next_token()).create()).value), shell=True, text=True)
        else: 
            self.value = subprocess.check_output(str((await ExpressionNode(self.interpreter.next_token()).create()).value), shell=True, text=True)
            

        return self

class PythonNode(Node):
    """
    @tusk.effect python
    Runs Python code. With `capture`, what the code prints is given back as text instead of going to the
    console.
    @tusk.group system
    @tusk.syntax python <code>
    @tusk.syntax python capture <code>
    @tusk.returns what the code printed, with capture
    @tusk.example
        set out to python capture "print(2 ** 10)"
    """
    def __init__(self, token: Token):
        from tusk.variable import types_
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        capture = False
        if self.interpreter.get_next_token().type == "KEYWORD" and self.interpreter.get_next_token().value == "capture":
            self.interpreter.next_token()
            capture = True
        
        code = str((await ExpressionNode(self.interpreter.next_token()).create()).value)
        
        if capture:
            old_stdout = sys.stdout
            new_stdout = io.StringIO()
            sys.stdout = new_stdout
            
            try:
                exec(code)
                self.value = new_stdout.getvalue()
            except Exception as e:
                self.value = str(e)
            finally:
                sys.stdout = old_stdout
            
        else:
            exec(code)
            self.value = None
        return self

