from tusk.node import Node
from tusk.token import Token
from tusk.nodes.expressions import ExpressionNode
from tusk.discord_classes import to_discord_object
import os

class DelNode(Node):
    """
    @tusk.effect delete
    Deletes a file, or a message, channel, category or emoji on Discord. Deleting something on Discord
    needs the bot to have the permission for it.
    @tusk.group basics
    @tusk.syntax delete file <path>
    @tusk.syntax delete message <message>
    @tusk.syntax delete channel <channel>
    @tusk.syntax delete category <category>
    @tusk.syntax delete emoji <emoji>
    @tusk.example
        on message
            if event_message's content is "!clear"
                delete message event_message
            end
        end
    """
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        nxt_tkn = self.interpreter.next_token()
        if nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "file":
            os.remove((await ExpressionNode(self.interpreter.next_token()).create()).value)
        elif nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "folder":
            os.rmdir((await ExpressionNode(self.interpreter.next_token()).create()).value)
        elif nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "variable":
            name = self.interpreter.next_token().value
            if name in self.interpreter.data["vars"]:
                self.interpreter.data["vars"].pop(name)
            else:
                self.interpreter.error("VariableNotFound", f"There is no variable called {name} to delete")
        elif nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "message":
            message = (await ExpressionNode(self.interpreter.next_token()).create()).value
            print(type(message))
            message = await to_discord_object(self.interpreter.bot, message, "message")
            print(type(message))
            await message.delete()
        elif nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "channel":
            channel = (await ExpressionNode(self.interpreter.next_token()).create()).value
            channel = await to_discord_object(self.interpreter.bot, channel, "channel")
            await channel.delete()
        elif nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "category":
            category = (await ExpressionNode(self.interpreter.next_token()).create()).value
            category = await to_discord_object(self.interpreter.bot, category, "category")
            await category.delete()
        elif nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "emoji":
            emoji = (await ExpressionNode(self.interpreter.next_token()).create()).value
            emoji = await to_discord_object(self.interpreter.bot, emoji, "emoji")
            await emoji.delete()
        else:
            raise Exception(f"Expected KEYWORD:file | KEYWORD:folder | KEYWORD:variable | KEYWORD:message | KEYWORD:channel | KEYWORD:category, got {nxt_tkn.value}")
        return self
