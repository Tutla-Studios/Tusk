from tusk.node import Node
from tusk.token import Token
from tusk.nodes.condition import *
from tusk.discord_classes import to_discord_object, to_tusk_object
import discord 
class WhileNode(Node):
    def __init__(self, token: Token):
        self.token = token
        self.interpreter = token.interpreter
        self.cpos = self.interpreter.pos # position of condition start

    async def create(self):
        from tusk.nodes.block import run_block, skip_block, set_pos
        while True:
            await self.check()
            body = self.interpreter.pos
            if not self.end_done or self.interpreter.end_found:
                break
            await run_block(self.interpreter)
            if self.interpreter.end_found:
                return self
            if self.interpreter.breaking:
                self.interpreter.breaking = False
                break
        # Leave the interpreter just after the loop's `end`.
        set_pos(self.interpreter, body)
        skip_block(self.interpreter)
        return self

    async def check(self):
        from tusk.nodes.block import set_pos
        set_pos(self.interpreter, self.cpos)
        condition = await ConditionNode(self.token).create()
        self.interpreter.expect_token("KEYWORD:do")
        self.end_done = condition.value
        return self

class LoopNode(Node):
    def __init__(self, token: Token):        
        self.token = token
        self.interpreter = token.interpreter
        

        self.as_ = None
        self.times = 0

    async def create(self):
        from tusk.nodes.expressions import FactorNode, ExpressionNode
        if self.token.type=="KEYWORD" and self.token.value == "all":
            loop_target_type = self.interpreter.expect_token("KEYWORD:items|KEYWORD:characters|KEYWORD:channels|KEYWORD:servers|KEYWORD:members|KEYWORD:users|KEYWORD:messages|KEYWORD:categories|KEYWORD:emojis").value
            self.interpreter.expect_token("LOGIC:in")
            if loop_target_type == "characters":
                self.times = str((await ExpressionNode(self.interpreter.next_token()).create()).value)
                e = await self.set_as(token=self.interpreter.get_next_token())
                await self.loop()
            elif loop_target_type == "items":
                self.times = (await ExpressionNode(self.interpreter.next_token()).create()).value
                e = await self.set_as(token=self.interpreter.get_next_token())
                await self.loop()
            elif loop_target_type == "channels":
                self.times = (await ExpressionNode(self.interpreter.next_token()).create()).value
                self.times:discord.Guild = await to_discord_object(self.interpreter.bot, self.times, "guild")
                channels = await self.times.fetch_channels()
                self.times = await to_tusk_object(self.interpreter.bot, channels, "channel", references=[self.times])
                e = await self.set_as(token=self.interpreter.get_next_token(),fallback="loop_channel")
                await self.loop()
            elif loop_target_type == "servers":
                self.times = (await ExpressionNode(self.interpreter.next_token()).create()).value
                self.times = [GuildClass(guild) for guild in self.interpreter.bot.guilds]
                e = await self.set_as(token=self.interpreter.get_next_token(),fallback="loop_server")
                await self.loop()
            elif loop_target_type in ["members","users"]:
                self.times = (await ExpressionNode(self.interpreter.next_token()).create()).value
                self.times:discord.Guild = await to_discord_object(self.interpreter.bot, self.times, "guild")
                try:
                    members = [m async for m in self.times.fetch_members(limit=None)]
                except discord.HTTPException:
                    members = list(self.times.members)
                self.times = await to_tusk_object(self.interpreter.bot, members, "user", references=[self.times])
                e = await self.set_as(token=self.interpreter.get_next_token(),fallback="loop_member")
                await self.loop()
            elif loop_target_type == "categories":
                self.times = (await ExpressionNode(self.interpreter.next_token()).create()).value
                self.times:discord.Guild = await to_discord_object(self.interpreter.bot, self.times, "guild")
                categories = self.times.categories
                self.times = await to_tusk_object(self.interpreter.bot, categories, "category", references=[self.times])
                e = await self.set_as(token=self.interpreter.get_next_token(),fallback="loop_category")
                await self.loop()
            elif loop_target_type == "emojis":
                self.times = (await ExpressionNode(self.interpreter.next_token()).create()).value
                self.times:discord.Guild = await to_discord_object(self.interpreter.bot, self.times, "guild")
                emojis = await self.times.fetch_emojis()
                self.times = await to_tusk_object(self.interpreter.bot, emojis, "emoji", references=[self.times])
                e = await self.set_as(token=self.interpreter.get_next_token(),fallback="loop_emoji")
                await self.loop()
            elif loop_target_type == "messages":
                channel = (await ExpressionNode(self.interpreter.next_token()).create()).value
                channel = await to_discord_object(self.interpreter.bot, channel, "channel")
                messages = [m async for m in channel.history(limit=100)]  # the newest 100, newest first
                self.times = [MessageClass(m) for m in messages]
                e = await self.set_as(token=self.interpreter.get_next_token(),fallback="loop_message")
                await self.loop()
        else:
            # `loop <number> times`: the number can be any expression, like `loop n times` or `loop n + 1 times`.
            count = (await ExpressionNode(self.token).create()).value
            if type(count) == str and count.strip().lstrip("-").isdigit():
                count = int(count)
            if type(count) not in (int, float) or type(count) == bool:
                self.interpreter.error("TypeError", f"loop needs a number of times, not {count!r}", notes=["Possible Fix: loop 3 times, or loop n times where n is a number"])
                return self
            self.times = range(int(count))
            self.interpreter.expect_token("KEYWORD:times")
            e = await self.set_as(token=self.interpreter.get_next_token())
            await self.loop()
        return self

    async def set_as(self, token:Token=None,value=None,fallback="loop_item"):
        if value != None:
            self.interpreter.data["vars"][self.as_] = value
        else:
            if token.type == "KEYWORD" and token.value == "as":
                self.interpreter.next_token()
                var = self.interpreter.next_token()
                if var.type == "IDENTIFIER":
                    self.as_ = var.value
                    self.interpreter.data["vars"][str(var.value)] = None
            else:
                self.as_ = fallback
                self.interpreter.data["vars"][self.as_] = None
        return self

    async def loop(self):
        from tusk.nodes.base.name import setter
        from tusk.nodes.block import run_block, skip_block, set_pos
        from tusk.variable import Variable
        items = self.times
        # One channel, member or emoji comes back on its own, not in a list.
        if items is None:
            items = []
        elif isinstance(items, Variable):
            items = [items]
        start = self.interpreter.pos
        for i in items:
            setter(self.as_,i,self.interpreter)
            set_pos(self.interpreter, start)
            await run_block(self.interpreter)
            if self.interpreter.end_found:
                return
            if self.interpreter.breaking:
                self.interpreter.breaking = False
                break
        # Leave the interpreter just after the loop's `end`, also when the loop ran 0 times.
        set_pos(self.interpreter, start)
        skip_block(self.interpreter)
