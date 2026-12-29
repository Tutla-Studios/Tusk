from tusk.variable import Variable
import discord
import asyncio
from tusk.lexer import PermissionNames, COLORS

def get_exec_names():
    return {
            "message":[], # when someone sends a message
            "message_edit":[], # when a message is edited

            "reaction":[], # when someone reacts to a message
            "reaction_remove":[], # when someone takes their reaction off a message

            "ready":[], # once, when the bot has started and loaded every script
            "join":[], # when a member joins a server
            "leave":[], # when a member leaves a server
            "typing":[], # when someone starts typing

            "channel_create":[], # when a channel is made
            "role_create":[], # when a role is made
            "emoji_create":[], # when an emoji is added to a server

            "message_delete":[], # when a message is deleted
            "channel_delete":[], # when a channel is deleted
            "role_delete":[], # when a role is deleted
            "emoji_delete":[], # when an emoji is deleted
}

async def to_discord_object(bot, obj, to_type, references=[]):
    objl = []
    if not type(obj) == list:
        objl.append(obj)
    else:
        objl = obj
    dobjl = []
    for obj in objl:
        if type(obj) == Variable:
            tobj = obj.value
        elif to_type == "message":
            if type(obj) ==int:
                tobj = await bot.fetch_channel(references[0])
                tobj = await tobj.fetch_message(obj)
            elif type(obj) == MessageClass:
                tobj = obj.properties["python"]
            elif type(obj) == discord.Message:
                tobj = obj
        elif to_type == "channel":
            if type(obj) == int:
                tobj = await bot.fetch_channel(obj)
            elif type(obj) == ChannelClass:
                tobj = obj.properties["python"]
            elif type(obj) in [discord.TextChannel, discord.abc.GuildChannel, discord.abc.PrivateChannel, discord.VoiceChannel, discord.StageChannel, discord.CategoryChannel, discord.Thread]:
                tobj = obj
            elif type(obj) == ContextClass:
                tobj = obj.properties["python"]
            else:
                raise Exception(f"you fucked up lmao {obj}")
        elif to_type == "user":
            if type(obj) == int:
                tobj = await bot.fetch_user(obj)
            elif type(obj) == UserClass:
                tobj = obj.properties["python"]
            elif type(obj) in [discord.Member, discord.User]:
                tobj = obj
        elif to_type == "guild":
            if type(obj) == int:
                tobj = await bot.fetch_guild(obj)
            elif type(obj) == GuildClass:
                tobj = obj.properties["python"]
            elif type(obj) in [discord.Guild]:
                tobj = obj
        elif to_type == "role":
            if type(obj) == int:
                tobj = await bot.fetch_role(obj)
            elif type(obj) == RoleClass:
                tobj = obj.properties["python"]
            elif type(obj) in [discord.Role]:
                tobj = obj
        elif to_type == "emoji":
            if type(obj) == int:
                tobj = await bot.fetch_emoji(obj)
            elif type(obj) == EmojiClass:
                tobj = obj.properties["python"]
            elif type(obj) in [discord.Emoji]:
                tobj = obj
        elif to_type == "category":
            if type(obj) == int:
                tobj = await bot.fetch_channel(obj)
            elif type(obj) == CategoryClass:
                tobj = obj.properties["python"]
            elif type(obj) in [discord.CategoryChannel]:
                tobj = obj
        elif to_type == "attachment":
            if type(obj) == int:
                tobj = await bot.fetch_channel(obj)
            elif type(obj) == AttachmentClass:
                tobj = obj.properties["python"]
            elif type(obj) in [discord.Attachment]:
                tobj = obj
        elif to_type == "context":
            if type(obj) == discord.Interaction:
                tobj = obj
            elif type(obj) == ContextClass:
                tobj = obj.properties["python"]
        else:
            raise Exception(f"you fucked up lmao {obj}")
        dobjl.append(tobj)
    if len(objl) == 1:
        return dobjl[0]
    else:
        return dobjl


async def to_tusk_object(bot:discord.Client, obj, to_type, references=[]):
    objl = []
    if not type(obj) == list:
        objl.append(obj)
    else:
        objl = obj
    dobjl = []
    for obj in objl:
        dobj = None
        if to_type == "message":
            if type(obj) == discord.Message:
                dobj = MessageClass(obj)
            elif type(obj) == MessageClass:
                dobj = obj
            elif type(obj) == int:
                channel = await bot.fetch_channel(references[0])
                dobj = MessageClass(await channel.fetch_message(obj))
        elif to_type == "channel":
            if type(obj) == discord.TextChannel:
                dobj = ChannelClass(obj)
            elif type(obj) == ChannelClass:
                dobj = obj
            elif type(obj) == int:
                dobj = ChannelClass(await bot.fetch_channel(obj))
        elif to_type == "user":
            if type(obj) in (discord.User, discord.Member):
                dobj = UserClass(obj)
            elif type(obj) == UserClass:
                dobj = obj
            elif type(obj) == int:
                dobj = UserClass(await bot.fetch_user(obj))
        elif to_type == "guild":
            if type(obj) == discord.Guild:
                dobj = GuildClass(obj)
            elif type(obj) == GuildClass:
                dobj = obj
            elif type(obj) == int:
                dobj = GuildClass(await bot.fetch_guild(obj))
        elif to_type == "role":
            if type(obj) == discord.Role:
                dobj = RoleClass(obj)
            elif type(obj) == RoleClass:
                dobj = obj
            elif type(obj) == int:
                chnl = await bot.fetch_channel(references[0])
                dobj = RoleClass(await chnl.fetch_role(obj))
        elif to_type == "emoji":
            if type(obj) == discord.Emoji:
                dobj = EmojiClass(obj)
            elif type(obj) == EmojiClass:
                dobj = obj
            elif type(obj) == int:
                chnl = await bot.fetch_guild(references[0])
                dobj = EmojiClass(await chnl.fetch_emoji(obj))
        elif to_type == "category":
            if type(obj) == discord.CategoryChannel:
                dobj = CategoryClass(obj)
            elif type(obj) == CategoryClass:
                dobj = obj
            elif type(obj) == int:
                guild = await bot.fetch_guild(references[0])
                dobj = CategoryClass(await guild.categories[obj])
        elif to_type == "attachment":
            if type(obj) == discord.Attachment:
                dobj = AttachmentClass(obj)
            elif type(obj) == AttachmentClass:
                dobj = obj
        else:
            raise Exception(f"you fucked up lmao {obj}")
        if dobj != None:
            dobjl.append(dobj)
    if len(objl) == 1:
        return dobjl[0]
    else:
        return dobjl

class MessageClass(Variable):
    """
    @tusk.type message
    A message on Discord. Used as text, a message is its content.
    """
    def __init__(self, message:discord.Message|discord.PartialMessage):
        self.name = message
        self.value = message.content
        self.properties = {}
        self.properties["content"] = message.content  # The text of the message
        self.properties["author"] = UserClass(message.author)  # The [user](#user) who sent it
        self.properties["id"] = message.id  # The message's id
        if type(message) == discord.Message:
            self.properties["channel"] = ChannelClass(message.channel)  # The [channel](#channel) it was sent in
            self.properties["guild"] = GuildClass(message.guild) if message.guild is not None else None  # The [server](#server) it was sent in, or nothing in a direct message
            self.properties["server"] = self.properties["guild"]  # The same as `guild`
            self.properties["created_at"] = str(message.created_at)  # When it was sent, as text
            self.properties["embeds"] = [EmbedClass(embed) for embed in message.embeds]  # The embeds on the message, as a list of [embeds](#embed)
            self.properties["attachments"] = [AttachmentClass(attachment) for attachment in message.attachments]  # The files on the message, as a list of [attachments](#attachment)
            self.properties["has_attachments"] = len(self.properties["attachments"]) > 0  # Whether the message has any files
            self.properties["reactions"] = message.reactions  # The reactions on the message
            if message.reference != None:
                if hasattr(message.reference, "message_id"):
                    self.properties["reference_id"] = message.reference.message_id  # The id of the message this one replies to, or nothing
                else:
                    self.properties["reference_id"] = None
            else:
                self.properties["reference_id"] = None
            self.properties["mentions"] = message.mentions  # The users the message mentions
            self.properties["tts"] = message.tts  # Whether the message is read out loud with text to speech
            if getattr(message, "guild", None) is not None:
                self.properties["guild_id"] = message.guild.id  # The id of the server it was sent in
                self.properties["server_id"] = self.properties["guild_id"]  # The same as `guild_id`
        self.properties["channel_id"] = message.channel.id  # The id of the channel it was sent in
        
        
        self.properties["python"] = message  # hidden: the discord.py object behind this one, for python code
        
class UserClass(Variable):
    """
    @tusk.type user
    A Discord user. Someone in a server is also a member, which gives them the member properties below.
    Used as text, a user is their name.
    """
    def __init__(self, user:discord.User|discord.Member):
        self.name = user
        self.value = user.name
        self.properties = {}
        self.properties["name"] = user.name  # The user's name
        self.properties["id"] = user.id  # The user's id
        self.properties["avatar"] = user.avatar  # The user's profile picture
        self.properties["discriminator"] = user.discriminator  # The number that used to follow a name, from before Discord's new usernames
        self.properties["bot"] = user.bot  # Whether the user is a bot
        self.properties["created_at"] = str(user.created_at)  # When the account was made, as text
        if hasattr(user, "joined_at"):
            self.properties["joined_at"] = str(user.joined_at)  # When the member joined the server, as text (members only)
        if hasattr(user, "status"):
            self.properties["online"] = user.status == discord.Status.online  # Whether the member is online (members only)
        self.properties["color"] = user.color  # The color of the user's name
        self.properties["banner"] = user.banner  # The user's profile banner
        self.properties["mention"] = user.mention  # Text that pings the user when sent
        self.properties["usage"] = f"<@{self.properties['id']}>"  # The same as `mention`, written as `<@id>`
        if hasattr(user, "roles"): # this is a member
            self.properties["roles"] = [RoleClass(role) for role in user.roles]  # The member's roles, as a list of [roles](#role) (members only)
            self.properties["top_role"] = RoleClass(user.top_role)  # The member's highest [role](#role) (members only)
            self.properties["nick"] = user.nick  # The member's nickname in the server, or nothing (members only)
            self.properties["joined_at"] = str(user.joined_at)
            self.properties["member"] = True  # Whether this user is a member of a server
        else: 
            self.properties["member"] = False
        self.properties["python"] = user  # hidden: the discord.py object behind this one, for python code

class GuildClass(Variable):
    """
    @tusk.type server
    A Discord server, which discord.py calls a guild. Used as text, a server is its name. The server an
    event gives you as `event_server` has a few more properties, marked below.
    """
    def __init__(self, guild:discord.Guild, fast=False):
        self.name = guild
        self.value = guild.name
        self.properties = {}
        self.properties["name"] = guild.name  # The server's name
        self.properties["id"] = guild.id  # The server's id
        self.properties["icon"] = guild.icon  # The server's icon
        self.properties["created_at"] = str(guild.created_at)  # When the server was made, as text
        self.properties["member_count"] = guild.member_count  # How many members the server has
        if guild.owner != None:
            self.properties["owner"] = UserClass(guild.owner)  # The [user](#user) who owns the server, or nothing
        else:
            self.properties["owner"] = None
        self.properties["afk_channel"] = guild.afk_channel  # The voice channel idle members are moved to, or nothing
        if fast == False:
            self.properties["roles"] = [RoleClass(role) for role in guild.roles]  # The server's roles
            self.properties["emojis"] = [EmojiClass(emoji,list_parent=False) for emoji in guild.emojis]  # The server's emojis
        else:
            self.properties["roles"] = guild.roles
            self.properties["emojis"] = guild.emojis
            self.properties["afk_timeout"] = guild.afk_timeout  # Seconds before an idle member is moved to the AFK channel (event_server only)
            self.properties["features"] = guild.features  # The special features Discord has turned on for the server (event_server only)
            self.properties["premium_tier"] = guild.premium_tier  # The server's boost level, from 0 to 3 (event_server only)
            self.properties["premium_subscription_count"] = guild.premium_subscription_count  # How many boosts the server has (event_server only)
            self.properties["system_channel"] = guild.system_channel  # The channel welcome messages go to, or nothing (event_server only)
            self.properties["system_channel_flags"] = guild.system_channel_flags  # Which welcome and boost messages are turned on (event_server only)
            self.properties["widget_enabled"] = guild.widget_enabled  # Whether the server widget is on (event_server only)
            self.properties["widget_channel"] = guild.widget_channel  # The channel the widget invites to, or nothing (event_server only)
            self.properties["widget_enabled"] = guild.widget_enabled
            self.properties["widget_channel"] = guild.widget_channel
            self.properties["voice_channels"] = guild.voice_channels  # The server's voice channels (event_server only)
            self.properties["text_channels"] = guild.text_channels  # The server's text channels (event_server only)
            self.properties["categories"] = guild.categories  # The server's categories (event_server only)
            self.properties["threads"] = guild.threads  # The threads in the server the bot can see (event_server only)
        self.properties["python"] = guild  # hidden: the discord.py object behind this one, for python code
class ChannelClass(Variable):
    """
    @tusk.type channel
    A channel in a server, or a direct message. Used as text, a channel is its name.
    """
    def __init__(self, channel,list_parent=True):
        self.name = channel
        # A direct message has no name: it reads as the other person's name.
        name = getattr(channel, "name", None)
        if name is None:
            recipient = getattr(channel, "recipient", None)
            name = recipient.name if recipient is not None else "direct message"
        self.value = name
        self.properties = {}
        self.properties["name"] = name  # The channel's name
        self.properties["id"] = channel.id  # The channel's id
        self.properties["type"] = channel.type  # The kind of channel, like text or voice
        if hasattr(channel, "position"):
            self.properties["position"] = channel.position  # Where the channel is in the list, or nothing
        else:
            self.properties["position"] = None
        self.properties["usage"] = f"<#{self.properties['id']}>"  # Text that links to the channel when sent, written as `<#id>`
        if type(channel) == discord.TextChannel:
            self.properties["topic"] = channel.topic  # The channel's topic (text channels only)
            self.properties["nsfw"] = channel.nsfw  # Whether the channel is age restricted (text channels only)
        guild = getattr(channel, "guild", None)
        self.properties["guild"] = GuildClass(guild) if guild is not None else None  # The [server](#server) the channel is in, or nothing in a direct message
        if list_parent:
            if getattr(channel, "category", None) != None:
                self.properties["category"] = CategoryClass(channel.category)  # The [category](#category) the channel is in, if it is in one
        self.properties["python"] = channel  # hidden: the discord.py object behind this one, for python code
        
class RoleClass(Variable):
    """
    @tusk.type role
    A role in a server. Used as text, a role is its name.
    """
    def __init__(self, role:discord.Role):
        self.name = role
        self.value = role.name
        self.properties = {}
        self.properties["name"] = role.name  # The role's name
        self.properties["id"] = role.id  # The role's id
        self.properties["color"] = role.color  # The role's color
        self.properties["position"] = role.position  # Where the role is in the list; a higher role outranks a lower one
        self.properties["permissions"] = role.permissions  # The role's [permissions](/tusk/reference/permissions)
        self.properties["mention"] = role.mention  # Text that pings the role when sent
        self.properties["members"] = None  # Always nothing for now
        self.properties["usage"] = f"<@&{self.properties['id']}>"  # The same as `mention`, written as `<@&id>`
        self.properties["python"] = role  # hidden: the discord.py object behind this one, for python code

class CategoryClass(Variable):
    """
    @tusk.type category
    A category of channels in a server. Used as text, a category is its name.
    """
    def __init__(self, category:discord.CategoryChannel):
        self.name = category
        self.value = category.name
        self.properties = {}
        self.properties["name"] = category.name  # The category's name
        self.properties["id"] = category.id  # The category's id
        self.properties["position"] = category.position  # Where the category is in the list
        self.properties["mention"] = category.mention  # Text that links to the category when sent
        self.properties["channels"] = [ChannelClass(channel,list_parent=False) for channel in category.channels]  # The channels in the category, as a list of [channels](#channel)
        self.properties["python"] = category  # hidden: the discord.py object behind this one, for python code

class EmojiClass(Variable):
    """
    @tusk.type emoji
    An emoji, either a server's own or one of Discord's built in ones.
    """
    def __init__(self, emoji:discord.Emoji, is_str=False,other=None, list_parent=True):
        self.name = emoji
        self.value = emoji
        self.properties = {}
        if is_str:
            self.properties["name"] = emoji  # The emoji's name, or the emoji itself for a built in one
            self.properties["id"] = emoji  # The emoji's id, or the emoji itself for a built in one
            self.properties["is_animated"] = False  # Whether the emoji moves
            self.properties["url"] = None  # A link to the emoji's picture, or nothing for a built in one
            self.properties["guild_id"] = other.guild.id  # The id of the server the emoji belongs to, or was used in
            if list_parent:
                self.properties["guild"] = GuildClass(other.guild)  # The [server](#server) the emoji belongs to, or was used in
                self.properties["server"] = self.properties["guild"]  # The same as `guild`
            else:
                self.properties["guild"] = other.guild
                self.properties["server"] = other.guild
            
            self.properties["server_id"] = self.properties["guild_id"]  # The same as `guild_id`
            self.properties["usage"] = emoji  # Text that shows the emoji when sent
        else:
            self.properties["name"] = emoji.name
            self.properties["id"] = emoji.id
            self.properties["is_animated"] = emoji.animated
            self.properties["url"] = emoji.url
            self.properties["guild_id"] = emoji.guild.id
            if list_parent:
                self.properties["guild"] = GuildClass(emoji.guild)
                self.properties["server"] = self.properties["guild"]
            else:
                self.properties["guild"] = emoji.guild
                self.properties["server"] = emoji.guild
            self.properties["server_id"] = self.properties["guild_id"]
            self.properties["usage"] = f"<:{self.properties['name']}:{self.properties['id']}>"
        self.properties["python"] = emoji  # hidden: the discord.py object behind this one, for python code

class ReactionClass(Variable):
    """
    @tusk.type reaction
    A reaction on a message. Used as text, a reaction is its emoji.
    """
    def __init__(self, reaction):
        self.name = reaction
        self.value = reaction.emoji
        self.properties = {}
        if type(reaction.emoji) == discord.Emoji:
            self.properties["emoji"] = EmojiClass(reaction.emoji)  # The [emoji](#emoji) that was reacted with
        else:
            self.properties["emoji"] = EmojiClass(reaction.emoji, is_str=True, other=reaction.message.channel)
        self.properties["python"] = reaction  # hidden: the discord.py object behind this one, for python code

class AttachmentClass(Variable):
    """
    @tusk.type attachment
    A file on a message, or one made with `create attachment` to send. Used as text, an attachment is its
    file name.
    """
    def __init__(self, attachment:discord.Attachment|discord.File):
        self.name = attachment
        self.value = attachment.filename
        self.properties = {}
        self.properties["filename"] = attachment.filename  # The file's name
        if hasattr(attachment, "url"):
            self.properties["content"] = None  # Always nothing for now
            self.properties["is_voice_message"] = attachment.is_voice_message()  # Whether the file is a voice message
            self.properties["spoiler"] = attachment.is_spoiler()  # Whether the file is hidden as a spoiler
            self.properties["content_type"] = attachment.content_type  # The kind of file, like `image/png`
            self.properties["id"] = attachment.id  # The attachment's id
            self.properties["size"] = attachment.size  # The file's size in bytes
            self.properties["url"] = attachment.url  # A link to download the file
        else:
            self.properties["spoiler"] = False
        self.properties["python"] = attachment  # hidden: the discord.py object behind this one, for python code

class ContextClass(Variable):
    """
    @tusk.type context
    What a slash command was run from. A command made with a `.tuskcmd` file gets it as `ctx`, and you can
    send to it to answer the command.
    """
    def __init__(self, context:discord.Interaction):
        self.name = context
        self.value = context
        self.properties = {}
        if hasattr(context, "message"):
            if context.message != None:
                self.properties["message"] = MessageClass(context.message)  # The [message](#message) the command came with, if there is one
        if hasattr(context, "channel"):
            if context.channel != None:
                self.properties["channel"] = ChannelClass(context.channel)  # The [channel](#channel) the command was run in
        if hasattr(context, "guild"):
            if context.guild != None:
                self.properties["guild"] = GuildClass(context.guild)  # The [server](#server) the command was run in
        if hasattr(context, "user"):
            if context.user != None:
                self.properties["user"] = UserClass(context.user)  # The [user](#user) who ran the command
        if hasattr(context, "guild_id"):
            if context.guild_id != None:
                self.properties["guild_id"] = context.guild_id  # The id of the server the command was run in
        self.properties["python"] = context  # hidden: the discord.py object behind this one, for python code

def to_embed_color(value):
    """A color for an embed, as Discord wants it: a number. Takes a color word like `blue`, a hex code
    like `#3498db` (with or without the #), or a number. Gives back None when it is not a color."""
    if isinstance(value, Variable):
        value = value.value
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return int(value) if 0 <= int(value) <= 0xFFFFFF else None
    if isinstance(value, str):
        text = value.strip().lower()
        text = COLORS.get(text, text).lstrip("#")
        if len(text) == 6:
            try:
                return int(text, 16)
            except ValueError:
                return None
    return None


def _embed_text(value):
    """Text for one part of an embed. Whole numbers lose their .0, and nothing stays nothing."""
    if isinstance(value, Variable):
        value = value.value
    if value is None:
        return None
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value)


class EmbedClass(Variable):
    """
    @tusk.type embed
    A box of formatted text with a colored strip down its side: a title, a description, fields, pictures and a
    footer. Make one with `create embed`, then send it with `with embed as`. Its properties can be changed with
    `set` before it is sent. Used as text, an embed is its title.
    """
    def __init__(self, embed:discord.Embed):
        self.name = embed
        self.value = embed.title
        self.properties = {}
        self.properties["title"] = embed.title  # The bold heading at the top, or nothing
        self.properties["description"] = embed.description  # The text under the title, or nothing
        self.properties["url"] = embed.url  # The link the title opens, or nothing
        self.properties["color"] = embed.colour.value if embed.colour is not None else None  # The color of the strip down the side, as a number, or nothing
        self.properties["author"] = embed.author.name  # The name shown above the title, or nothing
        self.properties["footer"] = embed.footer.text  # The small text at the bottom, or nothing
        self.properties["image"] = embed.image.url  # A link to the big picture at the bottom, or nothing
        self.properties["thumbnail"] = embed.thumbnail.url  # A link to the small picture in the top corner, or nothing
        self.properties["fields"] = [{"name": field.name, "value": field.value, "inline": field.inline} for field in embed.fields]  # The fields, as a list of tsons with a name, a value and inline (true or false)
        self.properties["python"] = embed  # hidden: the discord.py object behind this one, for python code

    def to_discord(self):
        """The embed as it is now, built again from its properties, so a `set` on one of them shows."""
        def get(name):
            value = self.properties.get(name)
            return value.value if isinstance(value, Variable) else value

        embed = discord.Embed(
            title=_embed_text(get("title")),
            description=_embed_text(get("description")),
            url=_embed_text(get("url")),
            colour=to_embed_color(get("color")),
        )
        if get("author") is not None:
            embed.set_author(name=_embed_text(get("author")))
        if get("footer") is not None:
            embed.set_footer(text=_embed_text(get("footer")))
        if get("image") is not None:
            embed.set_image(url=_embed_text(get("image")))
        if get("thumbnail") is not None:
            embed.set_thumbnail(url=_embed_text(get("thumbnail")))
        for field in get("fields") or []:
            if isinstance(field, Variable):
                field = field.value
            if not isinstance(field, dict):
                raise ValueError(f"{field} is not a field: a field is a tson with a name and a value")
            name = _embed_text(field.get("name"))
            value = _embed_text(field.get("value"))
            # Discord turns down an empty name or value, so an empty one shows as nothing at all.
            embed.add_field(name=name or "\u200b", value=value or "\u200b", inline=bool(field.get("inline", False)))
        self.properties["python"] = embed
        return embed


dsc_obj_types = [discord.Message,discord.TextChannel,discord.User,discord.Guild,discord.Role,discord.Emoji,discord.CategoryChannel,discord.Reaction,discord.Member, discord.PartialEmoji, discord.PartialMessage, discord.Attachment, discord.Interaction, discord.Embed]
tusk_obj_types = [MessageClass,ChannelClass,UserClass,GuildClass,RoleClass,EmojiClass,CategoryClass,ReactionClass,AttachmentClass, ContextClass, EmbedClass]



def is_discord_object(obj):
    if type(obj) in dsc_obj_types:
        return True
    return False

def is_tusk_object(obj):
    if type(obj) in tusk_obj_types:
        return True
    return False    

def quick_convert_dsc(obj):
    if is_tusk_object(obj):
        return obj.properties["python"]
    elif is_discord_object(obj):
        return obj
    else:
        return None
