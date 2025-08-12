import os
import sys
from time import time

from dotenv import load_dotenv
import psycopg2

from db_manager import DBManager, Employee
from utils import get_rand_employes, get_males_F_surname_employees


load_dotenv()
DB_PASSWORD = os.getenv('DB_PASSWORD')

try:
    conn = psycopg2.connect(
        database='test',
        user='test',
        password=DB_PASSWORD,
        host='localhost',
        port=5433
    )

except psycopg2.OperationalError as e:
    print(f"Ошибка подключения: {e}")
cur = conn.cursor()
db_manager = DBManager(conn, cur)

EMPLOYEE_INFO = (
    'ФИО: {full_name}; Пол: {gender}; Дата рождения: {date_of_birth}; '
    'Возраст: {age}.\n'
)

if 'results' not in os.listdir():
    os.mkdir('results')

args = sys.argv[1:]
print(args)

start_time = time()
match(int(args[0])):
    case 0:
        print('Удаление таблицы')
        db_manager.drop_table()
    case 1:
        print('Создание таблицы')
        Employee.create_table(conn, cur)
    case 2:
        print(f'Создание записи с параметрами:{args[1:]}')
        employee = Employee(*args[1:])
        employee.send_to_db(conn, cur)
    case 3:
        print('Вывод записей с уникальными ФИО+дата')
        res = Employee.get_all_unique_name_date(cur)
        with open('results/unique_FIO_birthdate.txt', 'w') as f:
            f.writelines(
                EMPLOYEE_INFO.format(
                    full_name=record.full_name,
                    gender=record.gender,
                    date_of_birth=record.date_of_birth,
                    age=record.get_age()
                ) for record in res
            )
    case 4: 
        print('Заполнение таблицы 1000000 записей')
        ll = get_rand_employes() + get_males_F_surname_employees()
        females = 0
        males = 0
        d = {letter: 0 for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'}
        for el in ll:
            if el.gender == 'Female':
                females += 1
            elif el.gender == 'Male':
                males += 1
            d[el.full_name[0]] += 1
        print(f'Женщин: {females}, Мужчин: {males}, Всего: {len(ll)}')
        print(f'Распределение букв в фамилии: {d}')
        for el in ll[:10]:
            print(el)
        Employee.send_multiple_objects(conn, cur, ll)
    case 5:
        print('Выборка из таблицы пол мужской и фамилия с \'F\'')
        res = Employee.get_males_with_F_surname(cur)
        print(res[:20])
        with open('results/F_males_result.txt', 'w') as f:
            f.writelines(
                EMPLOYEE_INFO.format(
                    full_name=record.full_name,
                    gender=record.gender,
                    date_of_birth=record.date_of_birth,
                    age=record.get_age()
                )
                for record in res
            )

print(f'Затраченное время: {time() - start_time} с')
cur.execute('''
    SELECT * FROM employee_directory;
''')
print(cur.fetchall()[:10])

conn.close()
