---
title: "Expressions"
summary: "Factors, terms, expressions and conditions, and how they fit together."
created: "2026-12-16"
updated: "2026-12-29"
isdoc: true
---

An expression is anything that works out to a value: `5`, `"hi"`, `price * 2`, `event_user's name + " joined"`. They are used everywhere in the language, after `set ... to`, after `print`, in `if`, and as the parts of an effect.

## Values

These are the smallest pieces an expression is made of:

- **Numbers:** `5`, `3.14`, `-2`. A number followed by a [time unit](/tusk/reference/values#time-units) is that many seconds, so `2 minutes` is `120`.
- **Text (strings):** `"hello"` or `'hello'`.
- **Booleans:** `true` and `false`.
- **Nothing:** `nothing`, for no value at all.
- **Colors:** a color word like `red` or a hex code like `#3498db`, as in `set card's color to red`. See [Values](/tusk/reference/values#colors).
- **Types:** `NUMBER`, `STRING`, `BOOL`, `LIST`, `NOTHING` or `TSON`, used with [convert](/tusk/reference/effects#convert) and `what type is`.
- **Lists:** values in square brackets, split by commas: `["bats", "balls", "wickets"]`.
- **TSON:** keys and values in curly brackets, the same as JSON: `{"name": "Sam", "level": 3}`. The keys have to be strings.
- **Variables and properties:** a variable's name, or one of its properties with `'s`, as in `event_message's content`. See [Variables](/tusk/basic/variable).
- **Functions:** a [function](/tusk/basic/functions) you made gives back its `return` value.
- **Effects:** most [effects](/tusk/reference/effects) give something back, so you can use them as values: `set n to random number between 1 and 6`.
- **Brackets:** `( ... )` works an expression out first, as in `(1 + 2) * 3`.

## Getting items out of lists, text and TSON

- `1st item in fruits`, `2nd item in fruits`, `3rd character in name` and so on count from 1.
- `fruits[1]` is the first item too, and `name[1]` the first character.
- `fruits[2:4]` gives part of a list or text. Here the numbers count from 0, the same as Python, so `"kungfu"[0:4]` is `"kung"`. Leave a number out to go to the start or the end: `name[2:]`.
- `data["name"]` gives the value of a key in a TSON.
- `get item number 2 of fruits` and `get "name" in data` do the same, and there's more on [Get](/tusk/basic/get).

```lua
set fruits to ["apple", "banana", "cherry"]
print 2nd item in fruits   # banana
print fruits[3]            # cherry
print fruits[0:2]          # ["apple", "banana"]
```

## Maths

| Operator | Means |
| --- | --- |
| `+` | add, or join two texts or two lists |
| `-` | take away |
| `*` | times |
| `/` | divide |
| `%` | the remainder after dividing, so `7 % 3` is `1` |

`*`, `/` and `%` go before `+` and `-`, so `1 + 2 * 3` is `7`. Otherwise it goes left to right, so `10 - 2 - 3` is `5` and `8 / 2 * 2` is `8`. A number and text can't be added together: turn the number into text first, with `convert n to STRING`.

## Comparisons

These give `true` or `false`. Put spaces around them, as in `n < 5`:

| Comparison | True when |
| --- | --- |
| `a is b` or `a == b` | they are the same |
| `a != b` | they are different |
| `a < b`, `a > b` | a is smaller, or bigger, than b |
| `a <= b`, `a >= b` | a is smaller or the same, or bigger or the same |

Two Discord things are the same when they are the same channel, role, user and so on, so `event_user is ctx_user` works.

To find out what type a value is, use `what type is`: `what type is age` gives `NUMBER`.

## Conditions

A condition is what goes after `if` and `while`. Any expression can be one: `true`, a comparison, or any value, where `0`, `""`, empty lists and `nothing` count as false. You can join them:

| Logic | True when |
| --- | --- |
| `a and b`, `a & b` | both are true |
| `a or b`, `a \| b` | at least one is true |
| `not a` | a is false |
| `list contains x` | x is in the list or the text |
| `x in list` | the same, the other way round |

They are worked out left to right, so `a or b or c` and `a and not b` work. To check that something is not in a list, put `not` at the front: `not "spam" in words`.

### Permissions

You can check whether a member or a role has a [permission](/tusk/reference/permissions) in a channel:

```lua
if event_user can manage_messages in event_channel then
    delete message event_message
end
if event_user cannot kick_members in event_channel then
    reply to event_message with "You can't do that"
end
```

`cannot` is the same as `not ... can`.

The user has to be a member of the server the channel is in.
