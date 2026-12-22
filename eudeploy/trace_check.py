"""trace-design-eu: read a design script and print the ordered subsystem trace."""
import ast, sys


def trace(source):
    tree = ast.parse(source)
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr in ("add_subsystem", "add_system", "set_val"):
                name = node.func.attr
                arg = ""
                if node.args and isinstance(node.args[0], ast.Constant):
                    arg = node.args[0].value
                out.append((node.lineno, name, arg))
    return sorted(out)


def check(source):
    steps = trace(source)
    names = [s[2] for s in steps if s[1] == "add_subsystem"]
    dupes = sorted({n for n in names if names.count(n) > 1})
    print(f"{len(steps)} calls, {len(names)} subsystems")
    for line, name, arg in steps:
        print(f"  L{line} {name} {arg}")
    if dupes:
        print("DUPLICATE subsystems:", dupes)
        return 1
    print("no duplicates")
    return 0


SAMPLE = """
import openmdao.api as om
p = om.Problem()
p.model.add_subsystem('wing', Wing(), promotes=['*'])
p.model.add_subsystem('engine', Engine(), promotes=['*'])
p.model.add_subsystem('wing', Wing())
"""


def selftest():
    steps = trace(SAMPLE)
    assert len(steps) == 3, steps
    assert steps[0][2] == "wing"
    assert check(SAMPLE) == 1
    assert check("p.model.add_subsystem('a', A())") == 0
    print("selftest OK")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif len(sys.argv) > 1:
        sys.exit(check(open(sys.argv[1]).read()))
    else:
        print("usage: trace_check.py script.py | --selftest")
