from datetime import datetime, date
from typing import Union


class Employee:
    def __init__(
        self, full_name: str,
        date_of_birth: Union[str, date, datetime],
        gender: str
    ):
        self.full_name = full_name
        self.date_of_birth = self._parse_date(date_of_birth)
        self.gender = gender.strip().capitalize()

    def _parse_date(self, value: Union[str, date, datetime]) -> date:

        if isinstance(value, datetime):
            return value.date()
        elif isinstance(value, date):
            return value
        elif isinstance(value, str):
            return datetime.strptime(value, '%Y-%m-%d').date()
        else:
            raise TypeError(f'Неподдерживаемый тип: {type(value)}')

    def send_to_db(self, conn, cur):
        cur.execute(
            '''
                INSERT INTO employee_directory (full_name, date_of_birth, gender)
                VALUES (%s, %s, %s);
            ''', (self.full_name, self.date_of_birth, self.gender)
        )
        conn.commit()

    def get_age(self):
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


class DBManager:
    def __init__(self, conn, cursor):
        self.conn = conn
        self.cur = cursor

    def drop_table(self):
        self.cur.execute('''
            DROP TABLE employee_directory;
        ''')
        self.conn.commit()

    def create_table(self):
        self.cur.execute('''
            CREATE TABLE IF NOT EXISTS employee_directory (
                id SERIAL PRIMARY KEY,
                full_name VARCHAR(150) NOT NULL,
                date_of_birth DATE NOT NULL,
                gender VARCHAR(6) CHECK (gender IN ('Male', 'Female'))
            );
        ''')
        # self.cur.execute('''
        #     ALTER TABLE employee_directory DROP CONSTRAINT IF EXISTS employee_directory_gender_check;
        #     ALTER TABLE employee_directory ADD CONSTRAINT employee_directory_gender_check CHECK (gender IN ('Male', 'Female'));
        # ''')
        self.conn.commit()

    def get_all_unique_name_date(self):
        self.cur.execute('''
            SELECT DISTINCT ON (full_name, date_of_birth) full_name, date_of_birth, gender
            FROM employee_directory
            ORDER BY full_name;
        ''')
        res = self.cur.fetchall()
        employees = [Employee(*record) for record in res]
        for employee in employees:
            print(
                f'ФИО: {employee.full_name}, '
                f'Дата рождения: {employee.date_of_birth}, '
                f'Пол: {employee.gender}, Возраст: {employee.get_age()}'
            )

    def send_multiple_objects(self, records):
        self.cur.executemany(
            '''
                INSERT INTO employee_directory (full_name, date_of_birth, gender)
                VALUES (%s, %s, %s)
            ''',
            [
                (record.full_name, record.date_of_birth, record.gender)
                for record in records
            ]
        )
        self.conn.commit()

    def get_males_with_F_surname(self):
        self.cur.execute('''
            SELECT full_name, date_of_birth, gender
            FROM employee_directory
            WHERE gender = 'Male' and full_name LIKE 'F%';
        ''')
        res = self.cur.fetchall()
        return res
