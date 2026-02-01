import sqlite3
from datetime import datetime , date

def init_database():
    connection_DB = sqlite3.connect('attendance.db')
    cursor=connection_DB.cursor()

    cursor.execute(""" CREATE TABLE IF NOT EXISTS users
                   (id INTEGER PRIMARY KEY AUTOINCREMENT ,
                   name TEXT NOT NULL UNIQUE,
                   email TEXT,
                   registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
                   """)
    
    cursor.execute("""CREATE TABLE IF NOT EXISTS attendance
                   (id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    date DATE NOT NULL,
                    punch_in_time TIME,
                    punch_out_time TIME,
                    FOREIGN KEY (user_id) REFERENCES users(id))
                   """)
    
    connection_DB.commit()
    connection_DB.close()

    print("Database Initialized.")

def add_user(name , email=None):
    connection_DB = sqlite3.connect('attendance.db')
    cursor = connection_DB.cursor()

    try:
        cursor.execute("INSERT INTO users (name, email) VALUES (?,?)",(name,email))
        connection_DB.commit()
        user_id = cursor.lastrowid
        print(f"User {name} registered with user_id {user_id}")
        connection_DB.close()
        return user_id
    
    except sqlite3.IntegrityError:
        print("User already exists")
        connection_DB.close()
        return None
    
def get_user_id(name):
    connection_DB = sqlite3.connect('attendance.db')
    cursor = connection_DB.cursor()

    cursor.execute("SELECT id FROM users WHERE name = ?",(name,))
    result=cursor.fetchone()
    connection_DB.close()

    if result is None:
        print("User does not exist")
        return None
    else:
        return result[0]
    
def get_all_users():
    connection_DB = sqlite3.connect('attendance.db')
    cursor = connection_DB.cursor()

    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    connection_DB.close()
    return users

def check_today_status(user_id):
    connection_DB = sqlite3.connect('attendance.db')
    cursor = connection_DB.cursor()
    
    today = date.today()
    
    cursor.execute("""
        SELECT punch_in_time, punch_out_time 
        FROM attendance 
        WHERE user_id = ? AND date = ?
    """, (user_id, today))
    
    result = cursor.fetchone()
    connection_DB.close()
    
    if result:
        punch_in_time, punch_out_time = result
        return {
            'punched_in': punch_in_time is not None,
            'punched_out': punch_out_time is not None,
            'punch_in_time': punch_in_time,
            'punch_out_time': punch_out_time
        }
    else:
        return {
            'punched_in': False,
            'punched_out': False,
            'punch_in_time': None,
            'punch_out_time': None
        }
    
def punch_in(user_id):
    status = check_today_status(user_id)
    
    if status['punched_in']:
        print(f"⚠ User already punched in today at {status['punch_in_time']}")
        return 'already_punched_in'
    
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    try:
        today = date.today()
        current_time = datetime.now().strftime('%H:%M:%S')
        
        # Insert new punch in record
        cursor.execute("""
            INSERT INTO attendance (user_id, date, punch_in_time)
            VALUES (?, ?, ?)
        """, (user_id, today, current_time))
        
        conn.commit()
        conn.close()
        
        print(f"✓ Punch In successful at {current_time}")
        return 'success'
        
    except Exception as e:
        print(f"✗ Error during punch in: {e}")
        conn.close()
        return 'error'
    
def punch_out(user_id):
    status = check_today_status(user_id)
    
    if not status['punched_in']:
        print("⚠ Cannot punch out - you haven't punched in yet today!")
        return 'not_punched_in'
    
    if status['punched_out']:
        print(f"⚠ Already punched out today at {status['punch_out_time']}")
        return 'already_punched_out'
    
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    try:
        today = date.today()
        current_time = datetime.now().strftime('%H:%M:%S')
        
        cursor.execute("""
            UPDATE attendance 
            SET punch_out_time = ?
            WHERE user_id = ? AND date = ? AND punch_out_time IS NULL
        """, (current_time, user_id, today))
        
        conn.commit()
        conn.close()
        
        punch_in_time = datetime.strptime(status['punch_in_time'], '%H:%M:%S')
        punch_out_time = datetime.strptime(current_time, '%H:%M:%S')
        duration = punch_out_time - punch_in_time
        
        hours = duration.seconds // 3600
        minutes = (duration.seconds % 3600) // 60
        
        print(f"Punch Out successful at {current_time}")
        print(f"Total time worked: {hours}h {minutes}m")
        return 'success'
        
    except Exception as e:
        print('Error during punch out')
        conn.close()
        return 'error'
    
def auto_attendance(user_id):
    status = check_today_status(user_id)
    
    if not status['punched_in']:
        result = punch_in(user_id)
        
        if result == 'success':
            current_time = datetime.now().strftime('%H:%M:%S')
            return {
                'action': 'punch_in',
                'status': 'success',
                'message': f'✓ Punch In successful at {current_time}',
                'time': current_time,
                'total_hours': None
            }
        else:
            return {
                'action': 'punch_in',
                'status': 'error',
                'message': 'Error during punch in, try again',
                'time': None,
                'total_hours': None
            }
    
    elif status['punched_in'] and not status['punched_out']:
        result = punch_out(user_id)
        
        if result == 'success':
            current_time = datetime.now().strftime('%H:%M:%S')
            
            punch_in_time = datetime.strptime(status['punch_in_time'], '%H:%M:%S')
            punch_out_time = datetime.strptime(current_time, '%H:%M:%S')
            duration = punch_out_time - punch_in_time
            
            hours = duration.seconds // 3600
            minutes = (duration.seconds % 3600) // 60
            
            return {
                'action': 'punch_out',
                'status': 'success',
                'message': f'Punch Out successful at {current_time}. Total: {hours}h {minutes}m',
                'time': current_time,
                'total_hours': f'{hours}h {minutes}m'
            }
        else:
            return {
                'action': 'punch_out',
                'status': 'error',
                'message': 'Error during punch out,try again',
                'time': None,
                'total_hours': None
            }
    
    else:
        return {
            'action': 'complete',
            'status': 'already_complete',
            'message': 'Already completed attendance for today',
            'time': status['punch_out_time'],
            'total_hours': None
        }

def get_attendance_records():
    connection_DB = sqlite3.connect('attendance.db')
    cursor = connection_DB.cursor()
    
    cursor.execute("""
        SELECT u.name, a.date, a.punch_in_time, a.punch_out_time
        FROM attendance a
        JOIN users u ON a.user_id = u.id
        ORDER BY a.date DESC
    """)
    
    records = cursor.fetchall()
    connection_DB.close()
    return records  


    