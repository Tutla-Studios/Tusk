from tusk.node import Node
from tusk.token import Token
import random
class RandomNode(Node):
    """
    @tusk.effect random
    Picks something at random: a whole number between two numbers (both included), an item of a list, a
    character of some text, or any letter.
    @tusk.group text
    @tusk.syntax random number between <number> and <number>
    @tusk.syntax random item of <list>
    @tusk.syntax random character
    @tusk.syntax random character of <text>
    @tusk.syntax random letter
    @tusk.returns the number, item, character or letter it picked
    @tusk.example
        set roll to random number between 1 and 6
        print random item of ["rock", "paper", "scissors"]
    """
    def __init__(self, token: Token):
        self.token = token
        self.interpreter = token.interpreter

    async def create(self):
        from tusk.nodes.expressions import ExpressionNode
        typ = self.interpreter.next_token()
        if typ.value == "number":
            self.interpreter.expect_token("KEYWORD:between")
            num1 = (await ExpressionNode(self.interpreter.next_token()).create()).value
            self.interpreter.expect_token("KEYWORD:and")
            num2 = (await ExpressionNode(self.interpreter.next_token()).create()).value
            self.value = random.randint(num1, num2)
        elif typ.value == "item":
            self.interpreter.expect_token("KEYWORD:of")
            items = (await ExpressionNode(self.interpreter.next_token()).create()).value
            self.value = random.choice(items)
        elif typ.value == "character":
            if self.interpreter.get_next_token().value == "of":
                self.interpreter.next_token()
                characters = (await ExpressionNode(self.interpreter.next_token()).create()).value
                self.value = random.choice(characters)
            else:
                characters = "abcdefghijklmnopqrstuvwxyz1234567890!@#$%^&*()_+-=[]{}|;:,.<>?~"
                characters = characters+characters.upper()
                self.value = random.choice(characters)
        elif typ.value == "letter":
            self.value = random.choice("abcdefghijklmnopqrstuvwxyz")
        else:
            self.interpreter.error("InvalidRandomType", f"Invalid random type: {typ.value}")
            
        return self
