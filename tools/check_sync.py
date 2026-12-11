"""Check the Draw.io model against the actual Python class and menu definitions."""
import ast
import re
import sys
import xml.etree.ElementTree as ET

from reverse import MODEL, ROOT, class_diagram
from scenarios import SCENARIOS


def cells(page):
    return {cell.get("id"): cell for cell in page.findall("./mxGraphModel/root/mxCell")}


def operations():
    classes = {}
    for path in (ROOT / "src").glob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for cls in (node for node in tree.body if isinstance(node, ast.ClassDef)):
            classes[cls.name] = {
                method.name: method.args
                for method in cls.body if isinstance(method, ast.FunctionDef)
            }
    return classes


def verify_model():
    pages = {page.get("id"): page for page in ET.parse(MODEL).getroot().findall("diagram")}
    actual = cells(pages["classes"])
    expected = cells(class_diagram())
    # Layout is editable. Compare class declarations, links and cardinality labels.
    for ident in actual.keys() | expected.keys():
        left, right = actual.get(ident), expected.get(ident)
        if left is None or right is None:
            raise ValueError(f"Диаграмма классов: отличается элемент {ident}")
        for attribute in ("value", "parent", "source", "target"):
            if left.get(attribute) != right.get(attribute):
                raise ValueError(f"Диаграмма классов: {ident}, отличается {attribute}")

    classes = operations()
    source = ast.parse((ROOT / "src/main.py").read_text(encoding="utf-8"))
    menu = next(
        node.value for node in ast.walk(source)
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "actions"
    )
    handlers = {key.value: value.attr for key, value in zip(menu.keys, menu.values, strict=True)}
    if handlers != {str(number): scenario[1] for number, scenario in SCENARIOS.items()}:
        raise ValueError("Команды в меню и прецеденты расходятся")

    console = next(item for item in source.body if isinstance(item, ast.ClassDef) and item.name == "Console")
    console_methods = {item.name: item for item in console.body if isinstance(item, ast.FunctionDef)}

    for number, scenario in SCENARIOS.items():
        handler, domain_call = scenario[1:3]
        expected_operation = ast.parse(domain_call, mode="eval").body.func.id
        actual_operations = {
            call.func.attr for call in ast.walk(console_methods[handler])
            if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
            and ast.unparse(call.func.value) == "self.university"
        }
        if actual_operations != {expected_operation}:
            raise ValueError(f"UC-{number}: вызов предметного метода отличается от кода")
        sequence_id = "sequence" if number == 3 else f"uc{number}-sequence"
        activity_id = "activity" if number == 3 else f"uc{number}-activity"
        if f"uc{number}" not in cells(pages["use-cases"]) or activity_id not in pages:
            raise ValueError(f"UC-{number}: отсутствует прецедент или Activity")
        sequence = cells(pages[sequence_id])
        if sequence["handler"].get("value") != f"{handler}()" or sequence["domain"].get("value") != domain_call:
            raise ValueError(f"UC-{number}: отсутствуют ожидаемые сообщения")
        receivers = {}
        for element in sequence.values():
            match = re.fullmatch(r"<u>\w+ : (\w+)</u>", element.get("value", ""))
            if match:
                class_name = match[1]
                if class_name not in classes:
                    raise ValueError(f"UC-{number}: неизвестный класс {class_name}")
                geometry = element.find("mxGeometry")
                center = float(geometry.get("x")) + float(geometry.get("width")) / 2
                receivers[center] = class_name

        for ident, element in sequence.items():
            value = element.get("value", "")
            if not re.fullmatch(r"[a-zA-Z_]\w*\(.*\)", value):
                continue
            end_name = "sourcePoint" if f"{ident}-finish" in sequence else "targetPoint"
            endpoint = element.find(f"mxGeometry/mxPoint[@as='{end_name}']")
            receiver = receivers.get(float(endpoint.get("x")))
            call = ast.parse(value, mode="eval").body
            method = classes.get(receiver, {}).get(call.func.id)
            if method is None:
                raise ValueError(f"UC-{number}: получатель {receiver} не имеет операции {value}")
            required = len(method.args) - 1 - len(method.defaults)
            if not required <= len(call.args) <= len(method.args) - 1:
                raise ValueError(f"UC-{number}: неверное число аргументов {value}")

    print("ОК: классы, связи, меню и вызовы на пяти Sequence сверены с Python.")


if __name__ == "__main__":
    try:
        verify_model()
    except (ValueError, KeyError) as error:
        sys.exit(f"Проверка синхронизации: {error}")
