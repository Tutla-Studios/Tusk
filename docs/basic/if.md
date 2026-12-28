---
title: "If statements"
summary: "Running code only when a condition is true."
created: "2026-12-16"
updated: "2026-12-28"
isdoc: true
---

```lua
if [condition] then
...
elseif [conditon] then
...
else
...
end
```

- The Statement checks if the [condition] (read condition) is true, if it is  it will then execute the code after then, if it is false then the Interpreter skips it and goes to `elseif`, `else` or `end`. 
- Else & Elseif are not necessary, they are fall backs to the if statement. If the if statement is false it will then skip and execute all the elseif statements ( there can be infinite elseif statements ) until one is right or it could reach an else if an elseif is not present and it will execute it. 
- `end` Closes the structure

## Example

```lua
on message
    if event_message's content is "!hi" then
        reply to event_message with "Hello!"
    elseif event_message's content contains "bad word" then
        delete message event_message
    else
        print "Someone said something"
    end
end
```

Any [condition](/tusk/basic/expressions#conditions) can go after `if`: comparisons, `and`, `or`, `not`, `contains`, `in`, and [permission checks](/tusk/basic/expressions#permissions) such as `if event_user can ban_members in event_channel then`.
