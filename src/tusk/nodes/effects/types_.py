from tusk.token import Token
from tusk.node import Node
from tusk.nodes.expressions import ExpressionNode
from tusk.variable import types_
class ConvertNode(Node):
    """
    @tusk.effect convert
    Turns a value into another type, like text into a number. The types are `NUMBER`, `STRING`, `BOOL`,
    `BOOLEAN`, `LIST`, `TSON` and `NOTHING`.
    @tusk.group text
    @tusk.syntax convert <value> to <type>
    @tusk.returns the value as the new type
    @tusk.example
        set amount to convert "42" to NUMBER
        print convert 7 to STRING + " days"
    """
    def __init__(self, token: Token):
        from tusk.variable import types_
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        val = (await ExpressionNode(self.interpreter.next_token()).create()).value
        self.interpreter.expect_token("KEYWORD:to")
        self.value = types_[self.interpreter.next_token().value.upper()](val)
        return self