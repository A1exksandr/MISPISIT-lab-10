from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date


@dataclass
class Employee(ABC):
    ssn: str
    name: str
    email: str

    @abstractmethod
    def role(self) -> str:
        raise NotImplementedError


@dataclass
class AdministrativeEmployee(Employee):

    def role(self) -> str:
        return 'Административный сотрудник'


@dataclass
class ResearchEmployee(Employee):
    field: str
    institutes: tuple[Institute, ...]

    def role(self) -> str:
        return 'Научный сотрудник'


@dataclass
class Lecturer(ResearchEmployee):
    courses: dict[int, Course] = field(default_factory=dict)

    def role(self) -> str:
        return 'Преподаватель'


@dataclass
class Institute:
    name: str
    address: str


@dataclass
class Faculty:
    name: str
    dean: Employee
    institutes: tuple[Institute, ...]


@dataclass
class Project:
    name: str
    start: date
    end: date


@dataclass
class Participation:
    researcher: ResearchEmployee
    project: Project
    hours: int


@dataclass
class Course:
    id: int
    name: str
    weekly_hours: int


@dataclass
class University:
    faculties: dict[str, Faculty] = field(default_factory=dict)
    employees: dict[str, Employee] = field(default_factory=dict)
    projects: dict[str, Project] = field(default_factory=dict)
    participations: dict[tuple[str, str], Participation] = field(default_factory=dict)
    courses: dict[int, Course] = field(default_factory=dict)

    def employee_count(self) -> int:
        return len(self.employees)

    def register_faculty(
        self, name: str, dean_ssn: str, institutes: dict[str, str]
    ) -> Faculty:
        if not name or name in self.faculties:
            raise ValueError("Укажите новое название факультета.")
        dean = self.employees.get(dean_ssn)
        if dean is None:
            raise ValueError("Сначала зарегистрируйте сотрудника для назначения деканом.")
        if any(faculty.dean is dean for faculty in self.faculties.values()):
            raise ValueError("Сотрудник уже назначен деканом.")
        existing = {
            institute.name
            for faculty in self.faculties.values()
            for institute in faculty.institutes
        }
        if not institutes or any(not key or not address for key, address in institutes.items()):
            raise ValueError("Укажите хотя бы одну кафедру с названием и адресом.")
        if existing.intersection(institutes):
            raise ValueError("Кафедра с таким названием уже зарегистрирована.")
        faculty = Faculty(name, dean, tuple(Institute(key, value) for key, value in institutes.items()))
        self.faculties[name] = faculty
        return faculty

    def register_employee(
        self, ssn: str, name: str, email: str, role: str,
        research_field: str = '', institute_names: tuple[str, ...] = ()
    ) -> Employee:
        if not ssn or ssn in self.employees or not name or not email:
            raise ValueError("Укажите уникальный социальный код, имя и электронный адрес.")
        if role == "admin":
            employee = AdministrativeEmployee(ssn, name, email)
        elif role in {"research", "lecturer"}:
            institutes = {
                item.name: item
                for faculty in self.faculties.values()
                for item in faculty.institutes
            }
            if not research_field or not institute_names or any(
                key not in institutes for key in institute_names
            ):
                raise ValueError("Укажите область исследований и хотя бы одну существующую кафедру.")
            affiliations = tuple(institutes[key] for key in dict.fromkeys(institute_names))
            employee_type = Lecturer if role == "lecturer" else ResearchEmployee
            employee = employee_type(ssn, name, email, research_field, affiliations)
        else:
            raise ValueError("Выберите роль admin, research или lecturer.")
        self.employees[ssn] = employee
        return employee

    def assign_project(self, ssn: str, name: str, start: date, end: date, hours: int) -> Participation:
        researcher = self.employees.get(ssn)
        if not isinstance(researcher, ResearchEmployee):
            raise ValueError("Участником проекта может быть научный сотрудник или преподаватель.")
        if not name or start > end or hours <= 0:
            raise ValueError("Укажите проект, корректный диапазон дат и положительное число часов.")
        key = (ssn, name)
        if key in self.participations:
            raise ValueError("Участие этого сотрудника в проекте уже учтено.")
        project = self.projects.get(name)
        if project is not None and (project.start, project.end) != (start, end):
            raise ValueError("Даты существующего проекта отличаются.")
        if project is None:
            project = Project(name, start, end)
        participation = Participation(researcher, project, hours)
        self.projects[name] = project
        self.participations[key] = participation
        return participation

    def assign_course(self, ssn: str, course_id: int, name: str, weekly_hours: int) -> Course:
        lecturer = self.employees.get(ssn)
        if not isinstance(lecturer, Lecturer):
            raise ValueError("Назначить курс можно преподавателю.")
        if course_id <= 0 or not name or weekly_hours <= 0:
            raise ValueError("Укажите положительный номер курса, название и часы в неделю.")
        if course_id in lecturer.courses:
            raise ValueError("Этот преподаватель уже ведёт данный курс.")
        course = self.courses.get(course_id)
        if course is not None and (course.name, course.weekly_hours) != (name, weekly_hours):
            raise ValueError("Номер уже принадлежит курсу с другими параметрами.")
        if course is None:
            course = Course(course_id, name, weekly_hours)
        self.courses[course_id] = course
        lecturer.courses[course_id] = course
        return course

    def directory(self) -> list[str]:
        lines = [f"Сотрудников в университете: {self.employee_count()}"]
        for faculty in self.faculties.values():
            lines.append(f"Факультет: {faculty.name}. Декан: {faculty.dean.name}")
            for institute in faculty.institutes:
                lines.append(f"  Кафедра {institute.name} — {institute.address}")
        for employee in self.employees.values():
            lines.append(f"{employee.name} — {employee.role()} ({employee.email})")
            if isinstance(employee, ResearchEmployee):
                affiliations = ", ".join(item.name for item in employee.institutes)
                lines.append(f"  Область: {employee.field}. Кафедры: {affiliations}")
                for item in self.participations.values():
                    if item.researcher is employee:
                        project = item.project
                        lines.append(f"  Проект «{project.name}»: {item.hours} ч, {project.start} — {project.end}")
            if isinstance(employee, Lecturer):
                for course in employee.courses.values():
                    lines.append(f"  Курс №{course.id} «{course.name}»: {course.weekly_hours} ч/нед.")
        return lines
