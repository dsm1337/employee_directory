from random import randint
from datetime import date, timedelta

from db_manager import Employee


def get_list_names(file_path: str) -> list[str]:
    '''Получение списка имен'''
    with open(file_path, 'r') as f:
        res = f.read().split()
    return res


def random_date(start: date, end: date) -> date:
    '''Генерация случайной даты в диапазоне'''
    days_range = (end - start).days
    return start + timedelta(days=randint(0, days_range))


def get_rand_employes(amount: int = 1_000_000) -> list[Employee]:
    '''Генерация списка сотрудников'''
    male_names = get_list_names('male_names.txt')
    female_names = get_list_names('female_names.txt')
    min_length_names = min(len(male_names), len(female_names)) - 1
    surnames = get_list_names('surnames.txt')
    birth_dates = [
        random_date(date(1970, 1, 1), date(2000, 1, 1)) for _ in range(1000)
    ]
    employees = []
    for i in range(amount):
        name_idx = randint(0, min_length_names)
        surname_idx = randint(0, len(surnames) - 1)
        gender = 'Male' if randint(0, 1) else 'Female'
        if gender == 'Male':
            name = male_names[name_idx]
            surname = surnames[surname_idx]
        else:
            name = female_names[name_idx]
            surname = f'{surnames[surname_idx]}a'  # а в конце для женщин
        employees.append(
            Employee(
                full_name=f'{surname} {name}',
                gender=gender,
                date_of_birth=birth_dates[i % len(birth_dates)]
            )
        )
    return employees


def get_males_F_surname_employees(amount: int = 100):
    '''Генерация сотрудников мужчин с фамилией на F'''
    names = get_list_names('male_names.txt')
    surnames = get_list_names('surnames_F.txt')
    birth_dates = [
        random_date(date(1970, 1, 1), date(2000, 1, 1)) for _ in range(amount)
    ]
    employees = []
    for i in range(amount):
        name_idx = randint(0, len(names) - 1)
        surname_idx = randint(0, len(surnames) - 1)
        employees.append(
            Employee(
                full_name=f'{surnames[surname_idx]} {names[name_idx]}',
                gender='Male',
                date_of_birth=birth_dates[i]
            )
        )
    return employees


if __name__ == '__main__':
    start = date(1970, 1, 1)
    end = date(2010, 1, 1)
    for i in range(10):
        print(random_date(start, end))
