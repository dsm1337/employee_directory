from datetime import datetime, date
from typing import Union, Iterable

from psycopg2 import DatabaseError
from psycopg2.extensions import connection, cursor
from psycopg2.extras import execute_values


class Employee:
    def __init__(
        self, full_name: str,
        date_of_birth: Union[str, date, datetime],
        gender: str
    ):
        self.full_name = full_name
        if not isinstance(self.full_name, str):
            raise TypeError(
                'full_name должно иметь тип str. Полученный тип: '
                f'{type(full_name)}. Значение: {full_name}'
            )
        self.date_of_birth = self._parse_date(date_of_birth)
        self.gender = gender.strip().capitalize()
        if self.gender not in ('Male', 'Female'):
            raise ValueError(
                f'Пол должен быть Male или Female. Получено: {gender}'
            )

    @classmethod
    def create_table(cls, conn: connection, cur: cursor) -> None:
        '''Создание таблицы'''
        try:
            cur.execute('''
                CREATE TABLE IF NOT EXISTS employee_directory (
                    id SERIAL PRIMARY KEY,
                    full_name VARCHAR(150) NOT NULL,
                    date_of_birth DATE NOT NULL,
                    gender VARCHAR(6) CHECK (gender IN ('Male', 'Female'))
                );
                CREATE INDEX IF NOT EXISTS idx_gender_firstletter
                ON employee_directory (gender, LEFT(full_name, 1));
                CREATE INDEX IF NOT EXISTS idx_name_date
                ON employee_directory (full_name, date_of_birth);
            ''')
            conn.commit()
        except DatabaseError:
            conn.rollback()
            raise

    @classmethod
    def get_all_unique_name_date(cls, cur: cursor) -> list['Employee']:
        '''Получение всех записей с уникальной парой имя и дата рождения'''
        cur.execute('''
            SELECT DISTINCT ON (full_name, date_of_birth)
            full_name, date_of_birth, gender
            FROM employee_directory
            ORDER BY full_name, date_of_birth;
        ''')
        res = cur.fetchall()
        return [Employee(*record) for record in res]

    @classmethod
    def send_multiple_objects(
        cls, conn: connection, cur: cursor, records: Iterable['Employee']
    ) -> None:
        '''Отправка множества объектов в БД'''
        try:
            execute_values(
                cur,
                '''
                    INSERT INTO employee_directory
                    (full_name, date_of_birth, gender)
                    VALUES %s
                ''',
                (
                    (record.full_name, record.date_of_birth, record.gender)
                    for record in records
                )
            )
            conn.commit()
        except DatabaseError:
            conn.rollback()
            raise

    @classmethod
    def get_males_with_F_surname(cls, cur: cursor) -> list['Employee']:
        '''Получение всех записей мужчин с фамилией на букву F'''
        cur.execute('''
            SELECT full_name, date_of_birth, gender
            FROM employee_directory
            WHERE gender = 'Male' and LEFT(full_name, 1) = 'F';
        ''')
        res = cur.fetchall()
        return [Employee(*record) for record in res]

    def _parse_date(self, value: Union[str, date, datetime]) -> date:
        '''Обработка входного значения date_of_birth'''
        if isinstance(value, datetime):
            return value.date()
        elif isinstance(value, date):
            return value
        elif isinstance(value, str):
            return datetime.strptime(value, '%Y-%m-%d').date()
        else:
            raise TypeError(f'Неподдерживаемый тип: {type(value)}')

    def send_to_db(self, conn: connection, cur: cursor) -> None:
        '''Отправка объекта в БД'''
        try:
            cur.execute(
                '''
                    INSERT INTO employee_directory
                    (full_name, date_of_birth, gender)
                    VALUES (%s, %s, %s);
                ''', (self.full_name, self.date_of_birth, self.gender)
            )
            conn.commit()
        except DatabaseError:
            conn.rollback()
            raise

    def get_age(self) -> int:
        '''Получение возраста'''
        today = date.today()
        years = today.year - self.date_of_birth.year
        if (
            (today.month, today.day) <
            (self.date_of_birth.month, self.date_of_birth.day)
        ):
            years -= 1
        return years

    def __str__(self):
        return f'{self.full_name} - {self.date_of_birth} - {self.gender}'
