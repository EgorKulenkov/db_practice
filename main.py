import psycopg2

conn = psycopg2.connect('dbname=studentsdb user=postgres')

def enter_student_id():
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute('select max(id) from students')
                max_id = cur.fetchone()[0]
        """
            Получаем максимальный id 
            Вводим id желаемой строки
            Передаем всё в списке
        """ 
        student_id = input("Enter student id: ")
        if int(student_id) > max_id:
            return False
        return int(student_id)

    except ValueError:
        print("ERROR: Enter the int number")
        return False
    except psycopg2.Error as e:
        print(f"ERROR DB: {e}")
        return False

def get_column():
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute('''
                             select column_name
                             from information_schema.columns
                             where table_name = 'students'
                             ''')
                columns = [row[0] for row in cur.fetchall() if row[0] != 'id'] 
            """
            Заносим список названий столбцов в columns
            Формируем список столбцов field 
            Позволяет вернуть выбранный столбец из таблицы students для дальнейших действий над ними
            """ 
        field = {}
        for key in range(len(columns)):
            field[key+1] = columns[key]
            print(f'{columns[key]} - {key+1}')
        
        field_choosen_column = int(input('Enter the column number: '))
        if field_choosen_column in field:
           return field[field_choosen_column]
        else:
            print('This column doesnt exist')
            return False
    except ValueError:
        print("ERROR: Enter the int number")
        return False
    except psycopg2.Error as e:
        print(f"ERROR DB: {e}")
        return False

def insert_table_null():
    with conn: 
        with conn.cursor() as cur:
            cur.execute('insert into students (name, age) VALUES(%s,%s)', ('NULL', 0))

"""--------------------CRUD--------------------"""

def create_table():
    with conn:
        with conn.cursor() as cur:
            cur.execute('''
                        CREATE TABLE students (
                        id SERIAL PRIMARY KEY,
                        name VARCHAR(50),
                        age INTEGER
                        )
                        ''')
def read_all_table():
    with conn:
        with conn.cursor() as cur:
            cur.execute('select * from students order by id')
            print(cur.fetchall())

def update_table():
    read_all_table()

    updated_student_id = enter_student_id()
    if not updated_student_id: return False

    updated_column = get_column()
    if not updated_column: return False
    
    new_value = input(f'Enter new {updated_column}:  ')
    sql = f'update students set {updated_column}=%s where id=%s'
    with conn:
        with conn.cursor() as cur:
            cur.execute(sql, (new_value, updated_student_id))

    return True

def delete_row():
    read_all_table()

    deleted_student_id = enter_student_id()
    if not deleted_student_id:
        return False

    with conn:
        with conn.cursor() as cur:
            cur.execute('delete from students where id=%s', deleted_student_id)

    return True
    

def main():
    while True:
        field = {
            '1': 'Create table students',
            '2': 'Select all',
            '3': 'Insert default nulls',
            '4': 'Update table',
            '5': 'Delete row by ID'
        }

        def_list = [create_table, read_all_table, insert_table_null, update_table, delete_row]

        for key in field:
            print(f"{field[key]} - {key}")

        try:
            command_number = input("Enter number of command")

            if command_number in field:
                def_list[int(command_number)-1]()
            else:
                print("Wrong command number")

        except (ValueError, IndexError):
            print("ERROR with main() number of command")
        except psycopg2.Error as e:
            print(f"ERROR DB: {e}")

main()
conn.close()
