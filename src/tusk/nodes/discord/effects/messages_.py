from tusk.node import Node
from tusk.token import Token

from tusk.discord_classes import *


import asyncio
import discord

class MessageNode(Node):
    """
    @tusk.effect send edit reply
    Sends a message to a channel or a user, edits a message the bot sent, or replies to a message. After a
    `with`, a message can carry files, as paths or attachments, and embeds made with `create embed`; join
    several with `and`. For `send`, the `with` part can come before or after `to <channel>`. An embed can also
    be sent on its own, in place of the text. `delete_after as <seconds>` makes a sent message or reply delete
    itself after that long, as in `with delete_after as 10 seconds`.
    @tusk.group messages
    @tusk.syntax send <text> to <channel or user>
    @tusk.syntax send <text> to <channel or user> with embed as <embed>
    @tusk.syntax send <embed> to <channel or user>
    @tusk.syntax edit <message> to <text>
    @tusk.syntax edit <message> to <text> with embed as <embed>
    @tusk.syntax reply to <message> with <text>
    @tusk.syntax reply to <message> with <text> with file as <file>
    @tusk.syntax reply to <message> with <text> with embeds as <list of embeds> and file as <file>
    @tusk.syntax send <text> to <channel or user> with delete_after as <seconds>
    @tusk.returns the [message](/tusk/reference/types#message) that was sent or edited
    @tusk.example
        on message
            if event_message's content is "ping" then
                set sent to reply to event_message with "Pong!"
                wait 2 seconds
                edit sent to "Pong! (edited)"
            end
            if event_message's content is "!hello" then
                set card to create embed named "Hello!" with description "Nice to meet you" and color green
                send "Hi there" to event_channel with embed as card
            end
        end
    """
    def __init__(self, token: Token,reply=False):
        self.interpreter = token.interpreter
        self.token = token
        self.failed = False

    async def create(self):
        from tusk.nodes.expressions import ExpressionNode
        if not self.token.value == "reply":
            message = (await ExpressionNode(self.interpreter.next_token()).create()).value
            if self.token.value == "edit":
                message = await to_discord_object(self.interpreter.bot, message, "message")
                self.interpreter.expect_token("KEYWORD:to")
                
        else:
            self.interpreter.expect_token("KEYWORD:to")
            message = (await ExpressionNode(self.interpreter.next_token()).create()).value
            message:discord.Message = await to_discord_object(self.interpreter.bot, message, "message")
            self.interpreter.expect_token("KEYWORD:with")
        # A send has its text already: only edit and reply read it after "to" / "with".
        content = message if self.token.value == "send" else (await ExpressionNode(self.interpreter.next_token()).create()).value

            
        nfiles = []
        nembeds = []
        extras = {"delete_after": None}
        await self.read_extras(nfiles, nembeds, extras)

        # An embed, or a list of them, in place of the text is sent with no text.
        if isinstance(content, EmbedClass) or (type(content) == list and content and all(isinstance(e, EmbedClass) for e in content)):
            nembeds[:0] = [e.to_discord() for e in (content if type(content) == list else [content])]
            content = None
            if self.token.value == "send":
                message = None

        if self.token.value == "send":
            self.interpreter.expect_token("KEYWORD:to",notes=["Possible Fix: add `to your_channel_here` to the send the message. your_channel_here should be a channel not a channel name (tusk will atempt to find it but in most cases it will fail)"])
            channel = (await ExpressionNode(self.interpreter.next_token()).create()).value
            try:
                channel = await to_discord_object(self.interpreter.bot, channel, "channel")
            except Exception:
                # Not a channel: a user or member gets a direct message.
                try:
                    channel = await to_discord_object(self.interpreter.bot, channel, "user")
                except Exception:
                    self.interpreter.error("NoChannelOrUserProvided",f"You havent provided a channel or user to send the message to!",notes=["Possible Fix: add `to your_channel_here` to the send the message. your_channel_here should be a channel not a channel name (tusk will atempt to find it but in most cases it will fail)"])
            # `send ... to <channel> with embed as card` reads the same as putting the with before the to.
            await self.read_extras(nfiles, nembeds, extras)
        if len(nembeds) > 10:
            self.failed = True
            self.interpreter.error("TooManyEmbeds", f"A message can carry at most 10 embeds, not {len(nembeds)}")
        if self.failed:
            # A message with a broken embed is not sent at all, rather than sent without it.
            self.value = None
            return self
        embeds = nembeds or None
        delete_after = extras["delete_after"]

        if self.token.value == "send":
            if type(channel) == discord.Interaction:
                self.value = MessageClass(await channel.followup.send(message,files=nfiles,embeds=embeds or discord.utils.MISSING))
            else:
                self.value = MessageClass(await channel.send(message,files=nfiles,embeds=embeds,delete_after=delete_after))
        elif self.token.value == "reply":
            self.value = MessageClass(await message.reply(content=content,files=nfiles,embeds=embeds,delete_after=delete_after))
        else:
            if embeds is None:
                # Without a `with embed`, an edit keeps the embeds the message already has.
                self.value = MessageClass(await message.edit(content=content,attachments=nfiles))
            else:
                self.value = MessageClass(await message.edit(content=content,attachments=nfiles,embeds=embeds))
        return self

    EXTRAS = ["files","file","embed","embeds","attachment","attachments","delete_after"]

    async def read_extras(self, nfiles, nembeds, extras):
        """Reads `with file as <file> and embed as <embed> and delete_after as <seconds>`, if it is next."""
        from tusk.nodes.expressions import ExpressionNode
        nxt, after = self.interpreter.get_next_token(), self.interpreter.get_next_token(1)
        if nxt is None or after is None or nxt.value != "with" or after.value not in self.EXTRAS:
            return
        self.interpreter.next_token()
        while self.interpreter.get_next_token().value in self.EXTRAS:
            tkn = self.interpreter.next_token()
            self.interpreter.expect_token("KEYWORD:as")
            if tkn.value in ["attachment","attachments","files","file"]:
                files = (await ExpressionNode(self.interpreter.next_token()).create()).value
                if type(files) != list:
                    files = [files]
                for file in files:
                    if type(file) == str:
                        file = discord.File(file)
                    elif type(file) == AttachmentClass:
                        file = file.properties["python"]
                    elif type(file) == discord.File:
                        pass
                    elif type(file) == discord.Attachment:
                        file = discord.File(file.url,file.filename)
                    else:
                        self.interpreter.error("InvalidFile",f"Invalid file type: {type(file)}")
                    nfiles.append(file)
            elif tkn.value in ["embed","embeds"]:
                embeds = (await ExpressionNode(self.interpreter.next_token()).create()).value
                if type(embeds) != list:
                    embeds = [embeds]
                for embed in embeds:
                    if isinstance(embed, EmbedClass):
                        try:
                            nembeds.append(embed.to_discord())
                        except (ValueError, TypeError) as e:
                            self.failed = True
                            self.interpreter.error("InvalidEmbed", str(e))
                    elif type(embed) == discord.Embed:
                        nembeds.append(embed)
                    else:
                        self.failed = True
                        self.interpreter.error("InvalidEmbed",f"{embed} is not an embed",notes=["Possible Fix: make one first with `set card to create embed named \"Title\"`, then send it `with embed as card`"])
            elif tkn.value == "delete_after":
                delete_after = (await ExpressionNode(self.interpreter.next_token()).create()).value # in seconds
                if type(delete_after) not in [int, float]:
                    self.interpreter.error("InvalidDeleteAfter",f"Invalid delete after time: {type(delete_after)}")
                extras["delete_after"] = delete_after

            if self.interpreter.get_next_token().value != "and":
                break
            else:
                self.interpreter.next_token()
"""
class EditNode(Node):
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
        
    async def create(self):
        from tusk.nodes.expressions import ExpressionNode
        message = (await ExpressionNode(self.interpreter.next_token()).create()).value
        message:discord.Message = await to_discord_object(self.interpreter.bot, message, "message")
        self.interpreter.expect_token("KEYWORD:to")
        text = (await ExpressionNode(self.interpreter.next_token()).create()).value
        self.value = await message.edit(content=text)
        self.value = MessageClass(self.value)
        return self
"""