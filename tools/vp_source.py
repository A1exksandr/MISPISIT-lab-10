"""Print a compatibility view of the class declarations for Visual Paradigm."""
import ast
import re

from reverse import ROOT, members


def print_classes():
    for filename in ("university.py", "main.py"):
        path = ROOT / "src" / filename
        source = ast.parse(path.read_text(encoding="utf-8"))
        for definition in (item for item in source.body if isinstance(item, ast.ClassDef)):
            bases = [ast.unparse(base) for base in definition.bases if ast.unparse(base) != "ABC"]
            print(f"class {definition.name}({', '.join(bases) or 'object'}):")
            fields, _ = members(definition)
            methods = [item for item in definition.body if isinstance(item, ast.FunctionDef)]
            constructor = next((item for item in methods if item.name == "__init__"), None)
            if fields and constructor is None:
                print("    def __init__(self):")
                for attribute in fields:
                    name = re.match(r"\+ (\w+) :", attribute)[1]
                    print(f"        self.{name} = None")
                print()
            for method in methods:
                arguments = method.args
                for argument in (*arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs):
                    argument.annotation = None
                if arguments.vararg:
                    arguments.vararg.annotation = None
                if arguments.kwarg:
                    arguments.kwarg.annotation = None
                print(f"    def {method.name}({ast.unparse(arguments)}):")
                if method is constructor:
                    for assignment in method.body:
                        if isinstance(assignment, ast.Assign):
                            print(f"        {ast.unparse(assignment)}")
                else:
                    print("        pass")
                print()
            if not fields and not methods:
                print("    pass")
            print()


if __name__ == "__main__":
    print_classes()
