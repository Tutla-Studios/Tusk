---
title: "Functions"
summary: "Naming a set of instructions to run again, with parameters and return."
created: "2026-12-16"
updated: "2026-12-29"
isdoc: true
---

A function is a set of instructions with a name, so you can run them again whenever you need them.

```lua
function addnumbers num1 num2 that
    return num1 + num2
end
print addnumbers 3 2
```

- `function` and a name start it, `that` ends its first line and `end` closes it.
- After the name come its parameters: the values you hand it, each a name. Inside the function each one is a variable.
- To call it, write its name and then the values, as in `addnumbers 3 2`. A function call is a value, so you can `print` it or `set` a variable to it.
- `return <expression>` ends the function and gives back that value. Without one, a function gives back `true`. `return` works anywhere in the function, also inside an `if` or a loop.

*The example isn't named `add` because `add` is already an effect, for adding items to a list.*

## Parameter types

Put a [type](/tusk/reference/values#types) after a parameter's name, with a colon, and the function only takes that type. Anything else stops the script with a TypeError:

```lua
function double n:NUMBER that
    return n * 2
end
print double 21        # 42
print double "hi"      # TypeError
```

## Defaults

A parameter can have a default, written with `is` after it. These parameters have to come after the ones without a default. To give one a value, write its name and `is` after the other values, the same way as in the function:

```lua
function greet name greeting is "Hello" that
    return greeting + ", " + name
end
print greet "Sam"                     # Hello, Sam
print greet "Sam" greeting is "Hi"    # Hi, Sam
```

## Functions in other files

[import](/tusk/reference/effects#import) runs another script and brings in its functions and variables, so you can keep functions you use in several bots in one file. See `scripts/--library_example.tusk`.
