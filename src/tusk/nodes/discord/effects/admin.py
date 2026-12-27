import datetime
from tusk.node import Node
from tusk.token import Token
from tusk.discord_classes import *
class TimeoutNode(Node):
    """
    @tusk.effect timeout
    Times a member out, so they cannot talk for a while. A reason after `because` shows in the audit log.
    @tusk.group moderation
    @tusk.syntax timeout <member> for <time>
    @tusk.syntax timeout <member> for <time> because <reason>
    @tusk.example
        timeout event_user for 10 minutes because "Spam"
    """
    def __init__(self, token: Token):
        self.token = token
        self.interpreter = token.interpreter

    async def create(self):
        from tusk.nodes.expressions import ExpressionNode
        user = (await ExpressionNode(self.interpreter.next_token()).create()).value
        user:discord.Member|discord.User = await to_discord_object(self.interpreter.bot,user,"user")
        

        self.interpreter.expect_token("KEYWORD:for")
        time = (await ExpressionNode(self.interpreter.next_token()).create()).value
        if type(time) not in (int, float):
            self.interpreter.error("InvalidTime",f"Time {time} is not a number")
        
        if self.interpreter.is_token("KEYWORD:because"):
            self.interpreter.next_token()
            reason = (await ExpressionNode(self.interpreter.next_token()).create()).value
        else:
            reason = None

        if user is None:
            self.interpreter.error("UserNotFound",f"User {user} not found")
        # discord.py takes the length (a timedelta) as its first, positional argument.
        await user.timeout(datetime.timedelta(seconds=time), reason=reason)

class KickNode(Node):
    """
    @tusk.effect kick
    Kicks a member out of their server. They can join again with an invite.
    @tusk.group moderation
    @tusk.syntax kick <member>
    @tusk.syntax kick <member> because <reason>
    @tusk.example
        kick event_user because "Breaking the rules"
    """
    def __init__(self, token: Token):
        self.token = token
        self.interpreter = token.interpreter

    async def create(self):
        from tusk.nodes.expressions import ExpressionNode
        user = (await ExpressionNode(self.interpreter.next_token()).create()).value
        user:discord.Member|discord.User = await to_discord_object(self.interpreter.bot,user,"user")
        if self.interpreter.is_token("KEYWORD:because"):
            self.interpreter.next_token()
            reason = (await ExpressionNode(self.interpreter.next_token()).create()).value
        else:
            reason = None
        if user is None:
            self.interpreter.error("UserNotFound",f"User {user} not found")
        await user.kick(reason=reason)

class BanNode(Node):
    """
    @tusk.effect ban
    Bans a member from their server, so they cannot join again until they are unbanned.
    @tusk.group moderation
    @tusk.syntax ban <member>
    @tusk.syntax ban <member> because <reason>
    @tusk.example
        ban event_user because "Raiding"
    """
    def __init__(self, token: Token):
        self.token = token
        self.interpreter = token.interpreter

    async def create(self):
        from tusk.nodes.expressions import ExpressionNode
        user = (await ExpressionNode(self.interpreter.next_token()).create()).value
        user:discord.Member|discord.User = await to_discord_object(self.interpreter.bot,user,"user")
        if self.interpreter.is_token("KEYWORD:because"):
            self.interpreter.next_token()
            reason = (await ExpressionNode(self.interpreter.next_token()).create()).value
        else:
            reason = None
        if user is None:
            self.interpreter.error("UserNotFound",f"User {user} not found")
        await user.ban(reason=reason)

class UnbanNode(Node):
    """
    @tusk.effect unban
    Lifts the ban on a user in a server.
    @tusk.group moderation
    @tusk.syntax unban <user> in <server>
    @tusk.syntax unban <user> in <server> because <reason>
    @tusk.example
        unban 123456789012345678 in event_server because "Appeal accepted"
    """
    def __init__(self, token: Token):
        self.token = token
        self.interpreter = token.interpreter

    async def create(self):
        from tusk.nodes.expressions import ExpressionNode
        user = (await ExpressionNode(self.interpreter.next_token()).create()).value
        user:discord.Member|discord.User = await to_discord_object(self.interpreter.bot,user,"user")
        self.interpreter.expect_token("LOGIC:in")
        guild = (await ExpressionNode(self.interpreter.next_token()).create()).value
        guild:discord.Guild = await to_discord_object(self.interpreter.bot,guild,"guild")
        if self.interpreter.is_token("KEYWORD:because"):
            self.interpreter.next_token()
            reason = (await ExpressionNode(self.interpreter.next_token()).create()).value
        else:
            reason = None
        if user is None:
            self.interpreter.error("UserNotFound",f"User {user} not found")
        await guild.unban(user,reason=reason)
        