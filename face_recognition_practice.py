import cv2 , face_recognition , pickle
import numpy as np
import os
from database import init_database , get_user_id ,  auto_attendance


def recognize_user():
    init_database()
    if not os.path.exists("registered_users.pkl"):
        print("No user data found")
        return

    with open("registered_users.pkl" , "rb") as f :
        all_users = pickle.load(f)

    if len(all_users)<1:
        print("No user data stored")
        return
    
    print(f"Loaded {len(all_users)} data successfully")

    capture = cv2.VideoCapture(0)

    if not capture.isOpened():
        print("Camera cannot be accessed")
        return
    
    print("\nPress space to capture photo")
    print("\nPress Q to exit")

    # prev_face_area = None     
    # is_live = False
   

    while True:
        ret,frame = capture.read()
        frame = cv2.convertScaleAbs(frame, alpha=1.2, beta=30)

        if not ret:
            print("Cannot capture image, try again")
            break

        cv2.putText(frame , "Press space to capture image" , (10,30) ,cv2.FONT_HERSHEY_SIMPLEX , 0.7 , (0,255,0),2)
        cv2.imshow("FACE RECOGNITION" , frame)

        key = cv2.waitKey(1) & 0xFF

        if key==ord(' '):
            rgb_frame = cv2.cvtColor(frame , cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)

            if len(face_locations)==0:
                print("No face captured")
                continue

            if len(face_locations)>1:
                print("More than one face detected, retry...")
                continue

            face_encodings = face_recognition.face_encodings(rgb_frame , face_locations)

            if len(face_encodings)>0:
                captured_encoding = face_encodings[0]

            best_match_name = None
            min_distance = float('inf')
            threshold = 0.55

            for user in all_users:
                user_name = user['name']
                user_encoding = user['encoding']

                distance = face_recognition.face_distance([user_encoding] ,captured_encoding)[0]
                if distance<min_distance:
                    min_distance=distance
                    best_match_name = user_name

            result_frame = frame.copy()
            top, right, bottom, left = face_locations[0]
            cv2.rectangle(result_frame, (left, top), (right, bottom), (0, 255, 0), 2)

            # face_width = right - left
            # face_height = bottom - top
            # current_face_area = face_width * face_height
            

            # is_live = False

            # if prev_face_area is not None:
            #     area_change = abs(current_face_area - prev_face_area)

            #     if area_change > 1500:   # small natural movement
            #         is_live = True

            # prev_face_area = current_face_area

            if min_distance < threshold : #and is_live
                print(f"\nRECOGNIZED: {best_match_name} (confidence: {1-min_distance:.2%})")
                user_id = get_user_id(best_match_name)
                if user_id :
                    result = auto_attendance(user_id)
                    print(result['message'])
                cv2.putText(result_frame , f"{best_match_name} Detected" , (left,top-10) , cv2.FONT_HERSHEY_SIMPLEX , 0.7 , (0,255,0),2)
            # elif min_distance< threshold and not is_live:
            #     print("Liveness check failed...")
            else :
                cv2.putText(result_frame , "Not recognized!!!" , (10,30) ,cv2.FONT_HERSHEY_SIMPLEX , 0.7,(0,255,0),2)
                print(f"\nNOT RECOGNIZED: Unknown person (best match was {best_match_name} with distance {min_distance})")
                print("Identity check failed")
                
            cv2.imshow("Result image" , result_frame)
            cv2.waitKey(3000)
            print("\nPress SPACE to try again or Q to quit")

        if key==ord('q'):
            break

    capture.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    recognize_user()  
 