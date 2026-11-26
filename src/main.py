from datetime import date

from university import University


class Console:
    def __init__(self, university: University) -> None:
        self.university = university

    def register_employee(self) -> None:
        role = input("Должность (admin / research / lecturer): ").strip()
        ssn = input("Социальный код: ").strip()
        name = input("Имя: ").strip()
        email = input("Электронный адрес: ").strip()
        research_field = ""
        institutes = ()
        if role in {"research", "lecturer"}:
            research_field = input("Область исследований: ").strip()
            institutes = tuple(
                item.strip() for item in input("Кафедры через запятую: ").split(",")
            )
        employee = self.university.register_employee(ssn, name, email, role, research_field, institutes)
        print(f"Сотрудник зарегистрирован: {employee.name}")

    def register_faculty(self) -> None:
        name = input("Название факультета: ").strip()
        dean_ssn = input("Социальный код декана: ").strip()
        count = int(input("Число кафедр: "))
        institutes = {}
        for _ in range(count):
            key = input("Название кафедры: ").strip()
            if key in institutes:
                raise ValueError("Название кафедры повторяется.")
            institutes[key] = input("Адрес кафедры: ").strip()
        faculty = self.university.register_faculty(name, dean_ssn, institutes)
        print(f"Факультет зарегистрирован: {faculty.name}")

    def assign_project(self) -> None:
        ssn = input("Социальный код сотрудника: ").strip()
        name = input("Название проекта: ").strip()
        start_text = input("Дата начала (ГГГГ-ММ-ДД): ").strip()
        end_text = input("Дата окончания (ГГГГ-ММ-ДД): ").strip()
        hours_text = input("Число часов: ").strip()
        try:
            start = date.fromisoformat(start_text)
            end = date.fromisoformat(end_text)
            hours = int(hours_text)
        except ValueError as error:
            raise ValueError("Введите даты в формате ГГГГ-ММ-ДД и целое число часов.") from error
        participation = self.university.assign_project(ssn, name, start, end, hours)
        print(f"Участие в проекте «{participation.project.name}» учтено: {participation.hours} ч")

    def assign_course(self) -> None:
        ssn = input("Социальный код преподавателя: ").strip()
        course_id = int(input("Номер курса: "))
        name = input("Название курса: ").strip()
        hours = int(input("Число часов в неделю: "))
        course = self.university.assign_course(ssn, course_id, name, hours)
        print(f"Курс №{course.id} «{course.name}» назначен.")

    def show_directory(self) -> None:
        print(*self.university.directory(), sep="\n")

    def run(self) -> None:
        actions = {
            "1": self.register_employee,
            "2": self.register_faculty,
            "3": self.assign_project,
            "4": self.assign_course,
            "5": self.show_directory,
        }
        print("Университетская информационная система")
        print("1 — Сотрудник   2 — Факультет   3 — Участие в проекте")
        print("4 — Назначить курс   5 — Справочник   0 — Выход")
        while True:
            try:
                command = input("\nДействие: ").strip()
                if command == "0":
                    return
                action = actions.get(command)
                if action is None:
                    print("Выберите действие от 0 до 5.")
                    continue
                action()
            except ValueError as error:
                print(f"Ошибка: {error}")
            except EOFError:
                return


if __name__ == "__main__":
    Console(University()).run()
