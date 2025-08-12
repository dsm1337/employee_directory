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

args = sys.argv[1:]

db_manager = DBManager(conn, cur)
print(args)

match(int(args[0])):
    case 0:
        print('Удаление таблицы')
        db_manager.drop_table()
    case 1:  # Создание таблицы
        print('Создание таблицы')
        db_manager.create_table()
    case 2:  # Создание записи
        print(f'Создание записи с параметрами:{args[1:]}')
        employee = Employee(*args[1:])
        print(f'ФИО: {employee.full_name}')
        print(f'Дата рождения: {employee.date_of_birth}')
        print(f'Пол: {employee.gender}')
        print(f'Возраст: {employee.get_age()}')
        employee.send_to_db(conn, cur)
    case 3:  # Вывод записей с уникальными ФИО+дата
        db_manager.get_all_unique_name_date()
    case 4:  # Заполнение таблицы 1000000 записей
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
        print(f'Females: {females}, Males: {males}, total: {len(ll)}')
        print(f'Letters in surnames: {d}')
        for el in ll[:10]:
            print(el)
        db_manager.send_multiple_objects(ll)
    case 5:  # Выборка из таблицы пол мужской и фамилия с 'F'
        start_time = time()
        print(db_manager.get_males_with_F_surname()[-20:])
        print(f'Spended time: {time() - start_time}')

cur.execute('''
    SELECT * FROM employee_directory;
''')
print(cur.fetchall()[:10])

conn.close()
