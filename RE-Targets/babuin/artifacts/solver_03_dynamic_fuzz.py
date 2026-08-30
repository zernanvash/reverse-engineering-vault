#!/usr/bin/env python3
"""
Approach 03 — Dynamic Fuzz
Fuzz babuin programs locally, watch for crashes (SIGSEGV, abort, etc)
"""
import random, subprocess, os, textwrap, time, sys, tempfile, signal

BABUIN = "/home/kaizo/kapersky/pwn/babuin/babuin"

def run_code(code, timeout=1.5):
    with open("/tmp/a.bbn","w") as f:
        f.write(code)
    try:
        r = subprocess.run([BABUIN, "/tmp/a.bbn"], capture_output=True, text=True, timeout=timeout)
        return r.stdout, r.stderr, r.returncode, None
    except subprocess.TimeoutExpired:
        return "", "", -1, "timeout"
    except Exception as e:
        return "", "", -2, str(e)

def test_n(name, code):
    out, err, rc, extra = run_code(code)
    # Check for crash: rc !=0 and stderr contains signal or rc negative?
    # For timeout, extra == timeout
    # For normal babuin error, rc==1 and err contains "babuin error"
    # Crashes would be rc !=0 and err not containing babuin error, or rc negative, or core
    is_crash = False
    reason = ""
    if extra == "timeout":
        is_crash = True
        reason = "timeout"
    elif rc != 0 and "babuin error" not in err:
        # Could be SIGSEGV etc, where rc is e.g., -11 or 139
        is_crash = True
        reason = f"non-babuin error rc={rc} err={err[:200]!r}"
    elif rc < 0:
        is_crash = True
        reason = f"signal rc={rc}"
    return is_crash, reason, out, err, rc

print("=== Quick manual tests ===")
manual = [
    ("repeat large", 'babuin main()\n\tbanana a = repeat("a", 1073741825)\n\thoard 0\n'),
    ("range large", 'babuin main()\n\tbanana a = range(0, 10000000)\n\thoard 0\n'),
    ("join overflow", 'babuin main()\n\tbanana a = join(["a","b"], "c"*1000000)\n\thoard 0\n'),
    ("deep call", 'babuin foo()\n\tbanana x = foo()\n\thoard x\n\nbabuin main()\n\tbanana y = foo()\n\thoard 0\n'),
    ("deep eval", 'babuin main()\n\tbanana x = eval("1+1")\n\tbanana y = eval("eval(\\"1+1\\")")\n\thoard 0\n'),
    ("interpolate", 'babuin main()\n\tbanana x = "hello ${1+2} world"\n\toutput(x)\n\thoard 0\n'),
    ("array index", 'babuin main()\n\tbanana a = [1,2]\n\toutput(string(a[5]))\n\thoard 0\n'),
    ("slice", 'babuin main()\n\tbanana a = [1,2,3]\n\tbanana b = slice(a, 0, 5)\n\thoard 0\n'),
    ("push pop", 'babuin main()\n\tbanana a = [1]\n\tbanana x = push(a, 2)\n\tbanana y = pop(a)\n\toutput(string(y))\n\thoard 0\n'),
    ("recursive eval", 'babuin main()\n\tbanana s = "eval(\\"1\\")"\n\tswing 1 == 1\n\t\tbanana s = eval(s)\n\thoard 0\n'),
]

for name, code in manual:
    is_crash, reason, out, err, rc = test_n(name, code)
    print(f"{name}: crash={is_crash} reason={reason} rc={rc} out={out[:80]!r} err={err[:120]!r}")

print("\n=== Fuzz random ===")
builtins = ["range", "repeat", "join", "split", "slice", "push", "pop", "sort", "shuffle", "reverse", "rotate", "contains", "find", "replace", "trim", "lower", "upper", "length", "int", "float", "string", "bool", "format", "output", "hash", "eval", "input", "time", "seed", "random", "randInt", "abs", "min", "max", "clamp"]

def random_program():
    # generate random babuin main with random statements
    n = random.randint(1,5)
    code = "babuin main()\n"
    for i in range(n):
        choice = random.choice(["assign", "output", "swing", "if", "eval"])
        if choice == "assign":
            var = f"v{random.randint(0,9)}"
            # random expr
            expr = random.choice([
                f'range({random.randint(-5,5)}, {random.randint(-5,20)})',
                f'repeat("a", {random.randint(-1,5)})',
                f'"{random.choice(["hi","a","b","c"])}" * {random.randint(-1,10)}',
                f'"{random.choice(["hi","a"])}" + "{random.choice(["b","c"])}"',
                f'{random.randint(-1000000,1000000)}',
                f'["{random.choice(["a","b"])}", "{random.choice(["c","d"])}"]',
                'eval("1+1")',
                f'join(["a", "b"], "{random.choice([",","-",""])}")',
            ])
            code += f'\tbanana {var} = {expr}\n'
        elif choice == "output":
            code += f'\toutput("test{random.randint(0,9)}")\n'
        elif choice == "swing":
            code += f'\tswing {random.randint(0,5)} < {random.randint(0,5)}\n\t\toutput("loop")\n'
        elif choice == "if":
            code += f'\tsniff {random.randint(0,1)} == 1\n\t\toutput("yes")\n\tshriek\n\t\toutput("no")\n'
        elif choice == "eval":
            code += f'\tbanana x{random.randint(0,9)} = eval("1+2")\n'
    code += "\thoard 0\n"
    # random jungle
    if random.random() < 0.2:
        code = f'jungle R{random.randint(0,9)}\n\tfield1\n\tfield2\n\n' + code
    return code

crashes = []
for i in range(200):
    prog = random_program()
    out, err, rc, extra = run_code(prog, timeout=1)
    if extra == "timeout":
        crashes.append((i, prog, "timeout"))
        print(f"Fuzz {i}: timeout prog={prog[:120]!r}")
    elif rc != 0 and "babuin error" not in err and err != "":
        crashes.append((i, prog, err[:200]))
        print(f"Fuzz {i}: crash rc={rc} err={err[:200]!r} prog={prog[:120]!r}")
    elif rc < 0:
        crashes.append((i, prog, f"signal {rc}"))
        print(f"Fuzz {i}: signal rc={rc}")

print(f"\nTotal crashes/timeouts: {len(crashes)}")

# Test deep nesting
print("\n=== Deep nesting test ===")
for depth in [100, 300, 600, 1000]:
    code = "babuin main()\n"
    for d in range(depth):
        code += "\t" * (d+1) + "sniff 1 == 1\n"
    code += "\t" * (depth+1) + "output(\"deep\")\n"
    code += "\thoard 0\n"
    out, err, rc, extra = run_code(code, timeout=2)
    print(f"depth {depth}: rc={rc} extra={extra} err={err[:100]!r} out={out[:50]!r}")

# Test deep expression
print("\n=== Deep expression test ===")
for n in [100, 500, 1000]:
    expr = "1"
    for _ in range(n):
        expr = f"({expr} + 1)"
    code = f'babuin main()\n\tbanana x = {expr}\n\toutput(string(x))\n\thoard 0\n'
    out, err, rc, extra = run_code(code, timeout=2)
    print(f"expr depth {n}: rc={rc} extra={extra} err={err[:120]!r}")

print("\nDone")
