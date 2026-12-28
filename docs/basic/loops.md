---
title: "Loops"
summary: "Repeating code over a list, a number of times, or while a condition holds."
created: "2026-12-16"
updated: "2026-12-28"
isdoc: true
---

Loops run the same code more than once. Every loop ends with `end`.

## Loop a number of times

```lua
loop 3 times
    print "Hip hip hooray!"
end
```

The number has to be written in the script, like `3`. Inside the loop, `loop_item` counts from 0, so it is 0, 1 and then 2 here.

## Loop over a list or a text

```lua
set fruits to ["apple", "banana", "cherry"]
loop all items in fruits
    print loop_item
end

loop all characters in "hey"
    print loop_item
end
```

## Loop over a server

These loop over the channels, members or emojis of a server, such as `event_server`, or every server the bot is in:

| Loop | Each turn of the loop has | Default name |
| --- | --- | --- |
| `loop all channels in <server>` | a [channel](/tusk/reference/types#channel) | `loop_channel` |
| `loop all members in <server>` (or `users`) | a [user](/tusk/reference/types#user) who is a member | `loop_member` |
| `loop all emojis in <server>` | an [emoji](/tusk/reference/types#emoji) | `loop_emoji` |
| `loop all servers in <anything>` | a [server](/tusk/reference/types#server) the bot is in | `loop_server` |

```lua
on message
    if event_message's content is "!channels" then
        set names to ""
        loop all channels in event_server as ch
            set names to names + ch's name + " "
        end
        reply to event_message with names
    end
end
```

Looping over the members of a server needs the Server Members intent turned on for your bot in the Discord developer portal.

## Naming the current item

Put `as` and a name after any loop to use your own variable in place of the default one: `loop 10 times as x`, `loop all items in fruits as fruit`.

## While loops

```lua
set n to 0
while n < 5 do
    set n to n + 1
end
```

A while loop runs the code inside it again and again for as long as its [condition](/tusk/basic/expressions#conditions) is true. It checks the condition before each run, so if the condition is never false, it never stops.

There are more examples in `scripts/--loops.tusk` in your TuSK folder.
