from tusk.node import Node
from tusk.token import Token
from tusk.nodes.expressions import ExpressionNode

import os

class ReadNode(Node):
    """
    @tusk.effect read
    Reads a whole file as text. The path is from the folder TuSK runs in.
    @tusk.group files
    @tusk.syntax read <path>
    @tusk.returns the text of the file
    @tusk.example
        print read "notes.txt"
    """
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        with open((await ExpressionNode(self.interpreter.next_token()).create()).value, "r") as f:
            self.value = f.read()
        return self

class WriteNode(Node):
    """
    @tusk.effect write
    Writes text to a file, making the file if it does not exist and replacing what was in it if it does.
    @tusk.group files
    @tusk.syntax write <text> to <path>
    @tusk.example
        write "Hello!" to "notes.txt"
    """
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        text = (await ExpressionNode(self.interpreter.next_token()).create()).value
        self.interpreter.expect_token("KEYWORD:to")
        file = (await ExpressionNode(self.interpreter.next_token()).create()).value
        with open(file, "w") as f:
            f.write(text)
        return self

class RenameNode(Node):
    """
    @tusk.effect rename
    Renames or moves a file.
    @tusk.group files
    @tusk.syntax rename <path> to <new path>
    @tusk.returns the new path
    @tusk.example
        rename "notes.txt" to "old-notes.txt"
    """
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        old_name = (await ExpressionNode(self.interpreter.next_token()).create()).value
        self.interpreter.expect_token("KEYWORD:to")
        new_name = (await ExpressionNode(self.interpreter.next_token()).create()).value
        os.rename(old_name, new_name)
        self.value = new_name
        return self

