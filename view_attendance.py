from database import init_database , get_attendance_records

def view_attendance():
    init_database()
    records = get_attendance_records()
    print("Attendance records are: ")
    for name,date,punch_in,punch_out in records:
        print(name,date,punch_in,punch_out,"\n")

if __name__ == "__main__":
    view_attendance()
