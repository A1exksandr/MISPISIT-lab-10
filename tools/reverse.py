"""Recover class members from Python AST and update the class diagram."""
import ast
from html import escape
from pathlib import Path
import textwrap
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "models" / "university.drawio"
BOX = "swimlane;startSize=29;html=1;horizontal=1;rounded=0;fontSize=14;fontStyle=1;fillColor=#dae8fc;strokeColor=#5a7291;align=center;"
PART = "text;html=1;align=left;verticalAlign=top;whiteSpace=wrap;spacingLeft=7;spacingTop=5;fontSize=13;"
LINE = "html=1;fontSize=13;labelBackgroundColor=#ffffff;strokeColor=#435267;"
POSITIONS = {
    "Console": (35, 35, 300),
    "University": (500, 35, 495),
    "Faculty": (1280, 35, 285),
    "AdministrativeEmployee": (35, 410, 300),
    "Employee": (405, 460, 300),
    "ResearchEmployee": (835, 490, 320),
    "Institute": (1280, 490, 285),
    "Course": (385, 780, 290),
    "Lecturer": (835, 765, 320),
    "Participation": (1280, 765, 285),
    "Project": (1280, 1025, 285),
}


def diagram(name, ident, width, height):
    page = ET.Element("diagram", name=name, id=ident)
    graph = ET.SubElement(page, "mxGraphModel", page="1", pageWidth=str(width),
                          pageHeight=str(height), grid="1", gridSize="10",
                          guides="1", tooltips="1", connect="1", arrows="1", fold="1")
    root = ET.SubElement(graph, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    return page, root


def node(root, ident, label, x, y, width, height, style, parent="1"):
    cell = ET.SubElement(root, "mxCell", id=ident, value=label, style=style,
                         vertex="1", parent=parent)
    ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(width),
                  height=str(height), **{"as": "geometry"})


def edge(root, ident, label="", source=None, target=None, style="", points=()):
    attrib = {key: value for key, value in (("source", source), ("target", target)) if value}
    cell = ET.SubElement(root, "mxCell", id=ident, value=label, style=LINE + style,
                         edge="1", parent="1", **attrib)
    geom = ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})
    if points and not source and not target:
        for name, (x, y) in zip(("sourcePoint", "targetPoint"), points, strict=True):
            ET.SubElement(geom, "mxPoint", x=str(x), y=str(y), **{"as": name})
    elif points:
        path = ET.SubElement(geom, "Array", **{"as": "points"})
        for x, y in points:
            ET.SubElement(path, "mxPoint", x=str(x), y=str(y))
    return cell


def members(cls):
    fields = {}
    methods = []
    for statement in cls.body:
        if isinstance(statement, ast.AnnAssign):
            fields[ast.unparse(statement.target)] = ast.unparse(statement.annotation)
        if isinstance(statement, ast.FunctionDef):
            signature = ast.unparse(statement.args)
            signature = signature.removeprefix("self").removeprefix(", ")
            suffix = f" : {ast.unparse(statement.returns)}" if statement.returns else ""
            methods.append(f"+ {statement.name}({signature}){suffix}")
            for arg in statement.args.args:
                if statement.name == "__init__" and arg.annotation:
                    for assignment in statement.body:
                        if isinstance(assignment, ast.Assign):
                            target = assignment.targets[0]
                            value = assignment.value
                            if (isinstance(target, ast.Attribute)
                                    and ast.unparse(target.value) == "self"
                                    and isinstance(value, ast.Name) and value.id == arg.arg):
                                fields[target.attr] = ast.unparse(arg.annotation)
    return [f"+ {name} : {kind}" for name, kind in fields.items()], methods


def class_diagram():
    page, root = diagram("Классы · из кода", "classes", 1710, 1220)
    classes = {}
    for source in (ROOT / "src").glob("*.py"):
        tree = ast.parse(source.read_text(encoding="utf-8"))
        classes.update((cls.name, cls) for cls in tree.body if isinstance(cls, ast.ClassDef))
    for name, cls in classes.items():
        x, y, width = POSITIONS[name]
        fields, methods = members(cls)
        formatter = textwrap.TextWrapper(width=int(width / 7.2), subsequent_indent="    ",
                                         break_long_words=False, break_on_hyphens=False)
        sections = [[line for item in items for line in formatter.wrap(item)]
                    for items in (fields, methods) if items]
        height = 29 + sum(12 + 17 * len(section) for section in sections)
        abstract = any(ast.unparse(base) == "ABC" for base in cls.bases)
        title = f"<i>{name}</i>" if abstract else name
        node(root, name, title, x, y, width, height, BOX)
        top = 29
        for index, section in enumerate(sections):
            section_height = 12 + 17 * len(section)
            html = "<br>".join(escape(line).replace("    ", "&nbsp;" * 4) for line in section)
            node(root, f"{name}-section-{index}", html, 0, top, width, section_height,
                 PART, name)
            if index:
                node(root, f"{name}-divider", "", 0, top, width, 1,
                     "shape=line;strokeColor=#a2b4c8;", name)
            top += section_height

    for name, cls in classes.items():
        for base in cls.bases:
            base_name = ast.unparse(base)
            if base_name in classes:
                edge(root, f"{name}-base", source=name, target=base_name,
                     style="endArrow=block;endFill=0;")

    def relation(ident, source, target, label, left, right, kind="", route="", points=()):
        style = "endArrow=none;"
        if kind:
            style += f"startArrow=diamond;startSize=15;startFill={int(kind == 'composition')};"
        edge(root, ident, label, source, target, style + route, points)
        for suffix, value, x in (("source", left, "-0.78"), ("target", right, "0.78")):
            marker = ET.SubElement(root, "mxCell", id=f"{ident}-{suffix}", value=value,
                                   style="edgeLabel;html=1;fontSize=13;labelBackgroundColor=#ffffff;",
                                   vertex="1", connectable="0", parent=ident)
            geom = ET.SubElement(marker, "mxGeometry", x=x, y="-11", relative="1",
                                 **{"as": "geometry"})
            ET.SubElement(geom, "mxPoint", **{"as": "offset"})

    relation("console-system", "Console", "University", "university", "1", "1")
    relation("faculties", "University", "Faculty", "faculties", "1", "0..*", "composition")
    relation("institutes", "Faculty", "Institute", "institutes", "1", "1..*", "composition",
             "exitX=0.80;exitY=1;entryX=0.80;entryY=0;")
    relation("dean", "Faculty", "Employee", "dean", "0..1", "1", route=
             "exitX=0;exitY=0.75;entryX=0.8;entryY=0;", points=((1195, 125), (1195, 420), (645, 420)))
    relation("employees", "University", "Employee", "employees", "1", "0..*", "aggregation",
             "exitX=0.08;exitY=1;entryX=0.4;entryY=0;")
    relation("affiliations", "Institute", "ResearchEmployee", "institutes", "1..*", "0..*",
             "aggregation")
    relation("teaches", "Lecturer", "Course", "courses", "1..*", "0..*")
    relation("researcher", "Participation", "ResearchEmployee", "researcher", "0..*", "1",
             route="exitX=0.12;exitY=0;entryX=0.85;entryY=1;")
    relation("project", "Participation", "Project", "project", "1..*", "1")
    relation("participations", "University", "Participation", "participations", "1", "0..*",
             "composition", "exitX=1;exitY=0.87;entryX=1;entryY=0.25;",
             ((1090, 320), (1610, 320), (1610, 805)))
    relation("projects", "University", "Project", "projects", "1", "0..*", "composition",
             "exitX=1;exitY=0.76;entryX=1;entryY=0.45;",
             ((1060, 285), (1660, 285), (1660, 1075)))
    relation("courses", "University", "Course", "courses", "1", "0..*", "composition",
             "exitX=0;exitY=0.75;entryX=0.15;entryY=0;", ((360, 270), (360, 710), (450, 710)))
    return page


def main():
    bundle = ET.parse(MODEL).getroot() if MODEL.exists() else ET.Element("mxfile", host="app.diagrams.net")
    index = next((i for i, page in enumerate(bundle) if page.get("id") == "classes"), len(bundle))
    if index < len(bundle):
        bundle.remove(bundle[index])
    bundle.insert(index, class_diagram())
    ET.indent(bundle, space="  ")
    ET.ElementTree(bundle).write(MODEL, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
