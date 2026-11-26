"""Build the use case, sequence and activity pages of the editable model."""
import xml.etree.ElementTree as ET

from reverse import MODEL, diagram, edge, node

TEXT = "text;html=1;fontSize=16;align=center;verticalAlign=middle;whiteSpace=wrap;"
ACTOR = "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;fontSize=16;"
ACTION = "rounded=1;arcSize=35;html=1;fontSize=15;whiteSpace=wrap;fillColor=#dae8fc;strokeColor=#5a7291;"
ARROW = "endArrow=block;endFill=1;"


def use_cases():
    page, root = diagram("Прецеденты", "use-cases", 1000, 700)
    node(root, "system", "Университетская информационная система", 260, 45, 660, 590,
         "swimlane;startSize=45;horizontal=1;html=1;fontSize=19;fontStyle=1;fillColor=#e8eef7;swimlaneFillColor=#ffffff;strokeColor=#5a7291;")
    node(root, "operator", "Оператор<br>университета", 65, 296, 58, 95, ACTOR)
    goals = (
        "Зарегистрировать сотрудника",
        "Зарегистрировать факультет",
        "Учесть участие сотрудника<br>в научном проекте",
        "Назначить преподавателю курс",
        "Просмотреть справочник<br>университета",
    )
    for index, goal in enumerate(goals, start=1):
        ident = f"uc{index}"
        node(root, ident, f"UC-{index}<br>{goal}", 150, 59 + index * 87 - 87, 365, 72,
             "ellipse;html=1;whiteSpace=wrap;fontSize=15;strokeColor=#5a7291;fillColor=#eef5ff;",
             "system")
        edge(root, f"actor-{ident}", source="operator", target=ident, style="endArrow=none;")
    return page


def sequence():
    page, root = diagram("UC-3 · Последовательность", "sequence", 1090, 580)
    node(root, "title", "UC-3 · Учесть участие сотрудника в научном проекте", 50, 20, 980, 40,
         TEXT + "fontStyle=1;fontSize=23;")
    node(root, "actor", "Оператор", 81, 83, 58, 76, ACTOR)
    for ident, label, x in (("console", "ui : Console", 399), ("university", "system : University", 778)):
        node(root, ident, f"<u>{label}</u>", x, 114, 165, 49,
             "html=1;fillColor=#dae8fc;strokeColor=#5a7291;fontSize=16;")
    for index, (x, top) in enumerate(((110, 186), (481, 163), (860, 163))):
        edge(root, f"lifeline-{index}", style="dashed=1;endArrow=none;", points=((x, top), (x, 500)))
    node(root, "active-ui", "", 475, 245, 12, 207, "fillColor=#dae8fc;strokeColor=#5a7291;")
    node(root, "active-system", "", 854, 347, 12, 59, "fillColor=#dae8fc;strokeColor=#5a7291;")
    edge(root, "enter", "выбирает действие 3", style="endArrow=open;",
         points=((110, 237), (475, 237)))
    edge(root, "invoke", "assign_project()", style=ARROW,
         points=((481, 266), (608, 266)))
    edge(root, "self-turn", style="endArrow=none;", points=((608, 266), (608, 290)))
    edge(root, "self-return", style=ARROW, points=((608, 290), (487, 290)))
    edge(root, "project-input", "вводит сведения об участии", style="endArrow=open;",
         points=((110, 309), (475, 309)))
    edge(root, "assign", "assign_project(ssn, name, start, end, hours)", style=ARROW,
         points=((487, 347), (854, 347)))
    edge(root, "return", "participation : Participation", style="dashed=1;endArrow=open;",
         points=((854, 406), (487, 406)))
    edge(root, "display", "подтверждение и число часов", style="dashed=1;endArrow=open;",
         points=((475, 442), (110, 442)))
    return page


def activity():
    page, root = diagram("UC-3 · Деятельность", "activity", 1080, 770)
    node(root, "title", "UC-3 · Учесть участие сотрудника в научном проекте", 48, 16, 980, 43,
         TEXT + "fontStyle=1;fontSize=23;")
    node(root, "initial", "", 368, 77, 24, 24, "ellipse;fillColor=#263749;strokeColor=#263749;")
    node(root, "enter", "Ввести социальный код, проект,<br>даты и число часов", 230, 134, 300, 62, ACTION)
    node(root, "parse", "Преобразовать даты и часы", 230, 229, 300, 56, ACTION)
    node(root, "parsed", "", 360, 313, 40, 40, "rhombus;fillColor=#fff2cc;strokeColor=#b29a57;")
    node(root, "validate", "Проверить сотрудника, даты и часы,<br>повтор участия и даты проекта", 230, 384, 300, 70, ACTION)
    node(root, "valid", "", 360, 479, 40, 40, "rhombus;fillColor=#fff2cc;strokeColor=#b29a57;")
    node(root, "save", "Сохранить проект и участие", 230, 550, 300, 55, ACTION)
    node(root, "confirm", "Показать подтверждение<br>и учтённое число часов", 230, 628, 300, 58, ACTION)
    node(root, "error-merge", "", 765, 479, 40, 40, "rhombus;fillColor=#fff2cc;strokeColor=#b29a57;")
    node(root, "reject", "Показать сообщение об ошибке", 635, 550, 300, 55, ACTION)
    node(root, "finish", "", 567, 715, 30, 30, "ellipse;fillColor=#ffffff;strokeColor=#263749;strokeWidth=2;")
    node(root, "finish-inner", "", 574, 722, 16, 16, "ellipse;fillColor=#263749;strokeColor=#263749;")
    for index, (source, target, label) in enumerate((
        ("initial", "enter", ""), ("enter", "parse", ""), ("parse", "parsed", ""),
        ("parsed", "validate", "[формат верен]"), ("validate", "valid", ""),
        ("valid", "save", "[данные допустимы]"), ("save", "confirm", ""),
        ("confirm", "finish", ""), ("reject", "finish", ""), ("error-merge", "reject", ""),
    )):
        edge(root, f"flow-{index}", label, source, target, ARROW)
    edge(root, "bad-format", "[ошибка формата]", "parsed", "error-merge",
         ARROW + "edgeStyle=orthogonalEdgeStyle;exitX=1;exitY=0.5;entryX=0.5;entryY=0;")
    edge(root, "bad-data", "[данные отклонены]", "valid", "error-merge", ARROW)
    return page


def main():
    bundle = ET.parse(MODEL).getroot()
    for page in (use_cases(), sequence(), activity()):
        previous = bundle.find(f"./diagram[@id='{page.get('id')}']")
        if previous is not None:
            bundle.remove(previous)
        bundle.append(page)
    ET.indent(bundle, space="  ")
    ET.ElementTree(bundle).write(MODEL, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
