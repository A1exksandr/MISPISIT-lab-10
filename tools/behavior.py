"""Build the use case, sequence and activity pages of the editable model."""
import xml.etree.ElementTree as ET

from reverse import MODEL, diagram, edge, node
from scenarios import SCENARIOS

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


def label(root, ident, value, x, y, width, height, style=""):
    node(root, ident, value, x, y, width, height, TEXT + style)


def message(root, ident, value, x1, x2, y, style=ARROW):
    edge(root, ident, value, style=style, points=((x1, y), (x2, y)))


def self_call(root, ident, text, x, y):
    message(root, ident, text, x, x + 120, y)
    edge(root, f"{ident}-turn", style="endArrow=none;", points=((x + 120, y), (x + 120, y + 22)))
    message(root, f"{ident}-finish", "", x + 120, x, y + 22)


def sequence(number, scenario):
    goal, handler, call, result, confirmation, _, _ = scenario
    ident = "sequence" if number == 3 else f"uc{number}-sequence"
    final_y = 625 if number == 5 else 680
    page, root = diagram(f"UC-{number} · Последовательность", ident, 1460, final_y + 35)
    label(root, "title", f"UC-{number} · {goal}", 60, 15, 1340, 42, "fontStyle=1;fontSize=23;")
    node(root, "actor", "Оператор", 101, 80, 58, 76, ACTOR)
    lifelines = [("console", "ui : Console", 470), ("university", "system : University", 1080)]
    if number == 5:
        lifelines[1] = ("university", "system : University", 900)
        lifelines.append(("employee", "employee : Employee", 1290))
    for ident, value, x in lifelines:
        node(root, ident, f"<u>{value}</u>", x - 100, 110, 200, 50,
             "html=1;fillColor=#dae8fc;strokeColor=#5a7291;fontSize=16;")
    for ident, _, x in [("actor", "", 130), *lifelines]:
        edge(root, f"lifeline-{ident}", style="dashed=1;endArrow=none;",
             points=((x, 180 if ident == "actor" else 160), (x, final_y)))
    incoming = "endArrow=open;"
    reply = "dashed=1;endArrow=open;"
    message(root, "choose", f"Выбирает действие {number}", 130, 470, 211, incoming)
    self_call(root, "handler", f"{handler}()", 470, 246)
    university_x = lifelines[1][2]
    if number == 5:
        message(root, "domain", call, 470, university_x, 303)
        self_call(root, "count", "employee_count()", university_x, 339)
        node(root, "loop", "", 805, 393, 600, 114, "fillColor=none;strokeColor=#5a7291;")
        label(root, "loop-caption", "loop [для каждого сотрудника]", 810, 395, 285, 23, "align=left;")
        message(root, "employee-role", "role()", university_x, 1290, 450)
        message(root, "role-result", "роль : str", 1290, university_x, 482, reply)
        message(root, "result", result, university_x, 470, 542, reply)
        message(root, "show", confirmation, 470, 130, 581, reply)
        return page
    message(root, "input", "Вводит данные", 130, 470, 301, incoming)
    node(root, "alternatives", "", 50, 328, 1310, 322, "fillColor=none;strokeColor=#5a7291;")
    label(root, "call-guard", "alt [ввод принят консолью]", 55, 332, 350, 24, "align=left;")
    message(root, "domain", call, 470, university_x, 388)
    node(root, "validation", "", 72, 412, 1255, 151, "fillColor=none;strokeColor=#5a7291;")
    label(root, "accepted-guard", "alt [проверки пройдены]", 78, 414, 280, 20, "align=left;")
    message(root, "result", result, university_x, 470, 449, reply)
    message(root, "show", confirmation, 470, 130, 478, reply)
    edge(root, "validation-separator", style="dashed=1;endArrow=none;", points=((72, 497), (1327, 497)))
    label(root, "rejected-guard", "[отказ предметной области]", 78, 499, 310, 21, "align=left;")
    message(root, "rejected", "ValueError", university_x, 470, 524, reply)
    message(root, "domain-error", "Показывает сообщение об ошибке", 470, 130, 550, reply)
    edge(root, "input-separator", style="dashed=1;endArrow=none;", points=((50, 580), (1360, 580)))
    guard = "[ошибка формата или повтор названия при вводе]" if number == 2 else "[ошибка формата]"
    if number == 1:
        # All registration validation for UC-1 takes place in University.
        for cell_id in ("alternatives", "input-separator", "call-guard"):
            root.remove(root.find(f"./mxCell[@id='{cell_id}']"))
    else:
        label(root, "input-guard", guard, 55, 582, 590, 23, "align=left;")
        message(root, "input-error", "Показывает сообщение об ошибке ввода", 470, 130, 625, reply)
    return page


def activity(number, scenario):
    goal, _, _, _, confirmation, actions, failures = scenario
    ident = "activity" if number == 3 else f"uc{number}-activity"
    page, root = diagram(f"UC-{number} · Деятельность", ident, 1170, 1040)
    label(root, "title", f"UC-{number} · {goal}", 50, 16, 1060, 48, "fontStyle=1;fontSize=23;")
    node(root, "initial", "", 358, 79, 24, 24, "ellipse;fillColor=#263749;strokeColor=#263749;")
    decision = "rhombus;fillColor=#fff2cc;strokeColor=#b29a57;"
    source, guard, y = "initial", "", 129
    failures = dict(failures)
    for index, value in enumerate((*actions, confirmation), 1):
        if number == 2 and index == 2:
            loop_y = y
            node(root, "institute-loop", "", 352, y, 36, 36, decision)
            edge(root, "start-loop", guard, source, "institute-loop", ARROW)
            source, guard = "institute-loop", "[остались кафедры]"
            y += 75
        action = f"action-{index}"
        node(root, action, value, 160, y, 420, 58, ACTION)
        if number == 2 and index == 3:
            edge(root, f"flow-{index}", guard, source, action,
                 ARROW + "exitX=0;exitY=0.5;entryX=0;entryY=0.5;",
                 points=((110, loop_y + 18), (110, y + 29)))
        else:
            edge(root, f"flow-{index}", guard, source, action, ARROW)
        source, guard = action, ""
        y += 86
        if index in failures:
            branch = f"decision-{index}"
            node(root, branch, "", 352, y, 36, 36, decision)
            edge(root, f"decision-flow-{index}", "", action, branch, ARROW)
            node(root, f"error-{index}", "Показать ошибку и вернуться в меню", 660, y - 10, 290, 56, ACTION)
            edge(root, f"error-flow-{index}", failures[index], branch, f"error-{index}", ARROW)
            source, guard = branch, "[проверка пройдена]"
            y += 75
        if number == 2 and index == 2:
            edge(root, "next-institute", "[название новое]", source, "institute-loop",
                 ARROW + "exitX=0;exitY=0.5;entryX=0.5;entryY=0;",
                 points=((145, y - 57), (145, loop_y - 18), (370, loop_y - 18)))
            source, guard = "institute-loop", "[все кафедры введены]"
    if number == 5:
        label(root, "empty-note", "При пустом реестре выводится только строка с численностью.", 625, 130, 375, 66)
    node(root, "finish", "", 355, y, 30, 30, "ellipse;fillColor=#ffffff;strokeColor=#263749;strokeWidth=2;")
    node(root, "finish-inner", "", 362, y + 7, 16, 16, "ellipse;fillColor=#263749;strokeColor=#263749;")
    edge(root, "done", "", source, "finish", ARROW)
    for index in failures:
        error_y = int(root.find(f"./mxCell[@id='error-{index}']/mxGeometry").get("y"))
        bend_x = 990 + index * 36
        edge(root, f"done-error-{index}", "", f"error-{index}", "finish",
             ARROW + "exitX=1;exitY=0.5;entryX=1;entryY=0.5;",
             points=((bend_x, error_y + 28), (bend_x, y + 15)))
    return page


def main():
    bundle = ET.parse(MODEL).getroot()
    if bundle.find("./diagram[@id='use-cases']") is None:
        bundle.append(use_cases())
    for number, scenario in SCENARIOS.items():
        for page in (sequence(number, scenario), activity(number, scenario)):
            previous = bundle.find(f"./diagram[@id='{page.get('id')}']")
            if previous is not None:
                index = list(bundle).index(previous)
                bundle.remove(previous)
                bundle.insert(index, page)
            else:
                bundle.append(page)
    bundle.set("pages", str(len(bundle)))
    ET.indent(bundle, space="  ")
    ET.ElementTree(bundle).write(MODEL, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
