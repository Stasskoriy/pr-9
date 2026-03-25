import json
import sys
import re

def load_config(path):
    with open(path, 'r') as f:
        return json.load(f)

def validate(config):
    required = ["app", "server", "features", "workflow"]
    for r in required:
        if r not in config:
            sys.exit(f"Missing block: {r}")
    if "steps" not in config["workflow"]:
        sys.exit("Missing workflow.steps")

def resolve(value, context):
    if isinstance(value, str):
        m = re.match(r"\$\{(.+?)\}", value)
        if m:
            var = m.group(1)
            if var not in context:
                sys.exit(f"Undefined variable: {var}")
            return context[var]
    return value

def interpolate(text, context):
    def repl(m):
        var = m.group(1)
        return str(context.get(var, f"<undef:{var}>"))
    return re.sub(r"\$\{(.+?)\}", repl, text)

def execute(steps, context):
    for step in steps:
        t = step.get("type")
        if not t:
            sys.exit("Step missing type")

        if t == "print":
            print(interpolate(step["message"], context))

        elif t == "set":
            context[step["var"]] = step["value"]

        elif t == "add":
            a = resolve(step["a"], context)
            b = resolve(step["b"], context)
            context[step["var"]] = a + b

        elif t == "multiply":
            a = resolve(step["a"], context)
            b = resolve(step["b"], context)
            context[step["var"]] = a * b

        elif t == "if":
            cond = step["condition"]
            left = resolve(cond["left"], context)
            right = resolve(cond["right"], context)
            op = cond["op"]

            if op == "==": res = left == right
            elif op == "!=": res = left != right
            elif op == ">": res = left > right
            elif op == ">=": res = left >= right
            elif op == "<": res = left < right
            elif op == "<=": res = left <= right
            else: sys.exit("Invalid operator")

            if res:
                execute(step["then"], context)
            elif "else" in step:
                execute(step["else"], context)

        elif t == "summary":
            print("\n=== SUMMARY ===")
            for f in step["fields"]:
                print(f"{f}: {context.get(f)}")

        else:
            sys.exit(f"Unknown step type: {t}")

def main():
    config = load_config("config.json")
    validate(config)
    context = {}
    execute(config["workflow"]["steps"], context)

if __name__ == "__main__":
    main()
