---
title: "Get"
summary: "Finding a channel, server, user, member, category, message, role or emoji by its ID or name, and reading items out of lists and TSON."
created: "2026-12-28"
updated: "2026-12-29"
isdoc: true
---

`get` finds something and gives it back, so you use it as a value: `set ch to get channel "general"`.

## Discord things

| Get | Gives back |
| --- | --- |
| `get channel <id or name>` | the [channel](/tusk/reference/types#channel) with that ID, or the first one with that name in any server the bot is in |
| `get server <id or name>` | the [server](/tusk/reference/types#server) with that ID or name (the name can be any case) |
| `get user <id or name>` | the [user](/tusk/reference/types#user) with that ID, or a user the bot can see with that name |
| `get member <id or name> in <server>` | the member of that server with that ID, user name or server nickname, as a [user](/tusk/reference/types#user) |
| `get category <id or name> in <server>` | the [category](/tusk/reference/types#category) with that ID or name; leave out `in <server>` to look in every server the bot is in |
| `get message <id> in channel <channel>` | the [message](/tusk/reference/types#message) with that ID in that channel |
| `get role <id or name> in <server>` | the [role](/tusk/reference/types#role) with that ID or name in that server |
| `get emoji <id or name> in <server>` | the [emoji](/tusk/reference/types#emoji) with that ID or name in that server |
| `get attachment <attachment>` | the contents of a file someone sent, from a message's `attachments` |

An ID is a number, and a name is a string. Finding a member by name needs the Server Members intent turned on for your bot. When nothing matches, the script stops with an error such as `RoleNotFound`.

```lua
on message
    if event_message's content is "!mods" then
        set mods to get role "Moderator" in event_server
        reply to event_message with "Ask a " + mods's mention + " for help"
    end
end
```

## Lists, text and TSON

| Get | Gives back |
| --- | --- |
| `get item number <n> of <list>` | the item at that place, counting from 1 |
| `get character number <n> of <text>` | the character at that place, counting from 1 |
| `get "<key>" in <tson>` | the value of that key |
| `get "<value>" in <list or text>` | where it is in the list or text, counting from 0 |

```lua
set player to {"name": "Sam", "level": 3}
print get "level" in player             # 3
print get item number 2 of ["a", "b"]   # b
```

The key after `get` has to be written as a string in the script. To use a key from a variable, write `player[key]` instead (see [Expressions](/tusk/basic/expressions#getting-items-out-of-lists-text-and-tson)).
