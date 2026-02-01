import cv2 , face_recognition , pickle
import numpy as np
import os
from database import init_database , add_user

def register_user():
    init_database()
    name = input("Enter your name: ")
    capture = cv2.VideoCapture(0)

    if not capture.isOpened():
        print("Cannot access camera...")
        return
    
    print(f"\nRegistering {name}")
    print("Press space to capture photos, capturing 3-5 photos from different angles is mandatory...")
    print("Press Q to stop")

    encodings = []
    capture_count = 0

    while True:
        ret,frame = capture.read()

        if not ret:
            print("Cannot capture images")
            break

        cv2.putText(frame ,f"Captured {capture_count}/5 images" ,(10,30) , cv2.FONT_HERSHEY_SIMPLEX , 1 , (0,255,0) , 2)

        cv2.putText(frame,"Press space to capture",(10,70),cv2.FONT_HERSHEY_SIMPLEX , 0.7 , (255,255,255),2)
        cv2.imshow("Registration - Press space to capture" , frame)

        key = cv2.waitKey(1) & 0xFF

        if key==ord(' ') and capture_count<5 :
            rgb_frame = cv2.cvtColor(frame , cv2.COLOR_BGR2RGB)

            face_locations = face_recognition.face_locations(rgb_frame)

            if len(face_locations) == 0:
                print("No face detected")
                continue

            if len(face_locations)>1 :
                print("More than one face detected!!!")
                continue

            face_encodings = face_recognition.face_encodings(rgb_frame , face_locations)

            if len(face_encodings)>0:
                encodings.append(face_encodings[0])
                capture_count+=1
                print(f"Captured {capture_count} out of 5")

        if key==ord('q'):
            break

    capture.release()
    cv2.destroyAllWindows()

    if len(encodings)<3:
        print(f"Needs atleast 3 photos, got only {len(encodings)}")
        return
    
    avg_encoding = sum(encodings)/len(encodings)

    user_data = {
        'name' : name,
        'encoding': avg_encoding
    }

    if os.path.exists('registered_users.pkl'):
        with open('registered_users.pkl' , 'rb') as f:
            all_users = pickle.load(f)
    else:
        all_users = []

    all_users.append(user_data)

    with open('registered_users.pkl','wb') as f:
        pickle.dump(all_users,f)

    add_user(name)

    print(f"User {name} registered successfully")


if __name__== "__main__":
    register_user()
