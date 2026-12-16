from tusk.token import Token
from tusk.node import Node
from tusk.nodes.expressions import ExpressionNode

class InputNode(Node):
    """
    @tusk.effect input
    Asks a question in the console the script runs in and gives back what was typed. It only makes sense
    when you run a script by hand with compile.py, since a bot has nobody at its console.
    @tusk.group basics
    @tusk.syntax input <question>
    @tusk.returns the text that was typed
    @tusk.example
        set age to convert input "How old are you? " to NUMBER
    """
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        txt = ""
        self.value = input((await ExpressionNode(self.interpreter.next_token()).create()).value)
        return self