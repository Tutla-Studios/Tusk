---
title: "Variables"
summary: "Storing values, and reading and setting properties."
created: "2026-12-16"
updated: "2026-12-28"
isdoc: true
---

A variable is a name for a value, so you can use it later. You make one, or change it, with [set](/tusk/reference/effects#set):

```lua
set greeting to "Hello"
set count to 3
set count to count + 1
print greeting + " " + convert count to STRING   # Hello 4
```

A variable can hold any value: a number, text, `true` or `false`, `nothing`, a list, a TSON, or a Discord thing such as a channel or a message.

## Properties

Many values have properties, which you reach with `'s`: `event_message's content`, `event_user's name`, `card's color`. The properties of every Discord type are on [Types](/tusk/reference/types). You can set a property too, as in `set card's title to "Rules"`, and give any variable properties of its own, such as `set player's score to 10`. To read a key of a TSON, use `data["key"]` instead.

## Variables TuSK makes for you

- Inside an event, `event_message`, `event_user`, `event_channel`, `event_server` and the others the event sets. Each event's list is on [Events](/tusk/reference/events).
- Inside a slash command, `ctx` and its `ctx_` variables, and one variable for each option. See [Slash commands](/tusk/scripting#slash-commands).
- Inside a loop, `loop_item` and the others on [Loops](/tusk/basic/loops).

## Names

A variable's name is one word, without spaces. It can't be a word TuSK already uses, such as an effect (`set`, `send`), a keyword (`to`, `a`, `item`, `message`) or a time unit (`second`). See [Tokens](/tusk/basic/tokens).
