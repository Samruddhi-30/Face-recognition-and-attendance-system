# Face Recognition Attendance System

A real-time face recognition system built for automated attendance tracking. This project uses computer vision and machine learning to identify users through their webcam and automatically log their punch-in and punch-out times.
Built as part of an AI/ML internship assignment to demonstrate practical computer vision and system integration skills.

## What Does This Project Do?

Imagine walking up to your computer, looking at the camera, and your attendance gets marked automatically. That's exactly what this system does! It learns what you look like during registration and then recognizes you whenever you show up for work or class.

**The flow is simple:**
1. **First time?** Register your face by capturing 3-5 photos
2. **Coming to work/class?** Look at the camera → System recognizes you → Punch-in recorded
3. **Leaving?** Look at the camera again → Punch-out recorded with total hours worked

## Key Features

### What Works Well

**Face Registration**
- Captures multiple photos from different angles for better accuracy
- Creates a unique 128-dimensional "fingerprint" of your face
- Stores this data securely for future recognition

**Smart Recognition**
- Compares new faces against stored data in real-time
- Works through a webcam with reasonable accuracy
- Shows confidence scores so you know how certain the system is

**Automatic Attendance Tracking**
- First recognition of the day = Punch In
- Second recognition = Punch Out with total hours calculated
- All records saved in a SQLite database

**Lighting Adjustment**
- Automatically brightens images in low-light conditions
- Uses `convertScaleAbs` to enhance contrast
- Makes recognition more reliable in different environments

**Basic Anti-Spoofing Protection**
- Checks for face size changes between frames
- Helps prevent someone from using a static photo to fool the system
- Simple but effective for basic security

## How It Works - The Technical Side

### The Brain: Face Recognition Library

This project uses the `face_recognition` library, which is built on top of dlib's state-of-the-art face recognition model. Here's what happens under the hood:

**Step 1: Face Detection**
The system first finds where faces are in the image using a technique called Histogram of Oriented Gradients (HOG). Think of it like the system learning what "face-shaped" things look like.

**Step 2: Face Alignment**
Once a face is found, the system identifies 68 facial landmarks (like corners of eyes, nose tip, mouth edges). It uses these points to align the face properly, kind of like rotating a photo so the face is straight.

**Step 3: Face Encoding**
This is the clever part! The system uses a deep neural network (specifically, a ResNet model trained by dlib) to convert the face into 128 numbers - a "face encoding." These 128 numbers capture what makes your face unique. Two photos of the same person will have very similar numbers, while different people will have different numbers.

**Step 4: Recognition**
When you try to authenticate, the system:
- Creates a new face encoding from the webcam image
- Compares it with all stored encodings using Euclidean distance (basically measuring how "far apart" the number sets are)
- If the distance is less than 0.55, it's probably you!
- If the distance is greater, you're not recognized

### Why This Model?

I used the pre-trained dlib ResNet model (via the face_recognition library) because it provides reliable face embeddings without requiring training from scratch. This allowed me to focus on building the end-to-end attendance system.

## Project Structure

```
Face-Recognition-Attendance/
│
├── face_registration.py          # Register new users
├── face_recognition_practice.py  # Main recognition + attendance
├── database.py                   # Database operations
├── view_attendance.py            # View attendance records
├── registered_users.pkl          # Stored face encodings
├── attendance.db                 # SQLite database
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## Installation Guide

### Prerequisites

Make sure you have:
- Python 3.7 or higher
- A working webcam
- Windows, Mac, or Linux

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

**If you get errors installing dlib or face_recognition:**

These libraries can be tricky. Try this:

```bash
# For Windows users
pip install cmake
pip install dlib
pip install face_recognition

# For Mac users
brew install cmake
pip install dlib
pip install face_recognition

# For Linux users
sudo apt-get install cmake
sudo apt-get install libopenblas-dev liblapack-dev
pip install dlib
pip install face_recognition
```

### Step 2: Verify Installation

```bash
python -c "import face_recognition; print('Success!')"
```

If you see "Success!" you're ready to go!

## How to Use

### 1. Register Your Face (First Time)

```bash
python face_registration.py
```

What happens:
- You'll be asked to enter your name
- Your webcam will open
- Press **SPACE** to capture a photo
- Capture 3-5 photos from different angles (turn your head slightly left, right, up, down)
- Press **Q** when done
- Your face data gets saved

**Tips for good registration:**
- Make sure your face is well-lit
- Look directly at the camera for at least one photo
- Avoid wearing hats or sunglasses
- Try different expressions (neutral, slight smile)

### 2. Mark Attendance

```bash
python face_recognition_practice.py
```

What happens:
- Webcam opens
- Press **SPACE** to capture and verify your identity
- If recognized: Attendance marked (punch-in or punch-out)
- If not recognized: Try again with better lighting or angle
- Press **Q** to exit

**Punch-in or Punch-out?**
The system automatically decides:
- First recognition of the day → Punch-in
- Already punched in → Punch-out (shows total hours worked)
- Already punched out → Won't let you punch again (prevents duplicate entries)

### 3. View Attendance Records

```bash
python view_attendance.py
```

See all attendance records with names, dates, and times.

## Understanding Accuracy

### When It Works Best

The system works best in good lighting with a clear front-facing image. Performance drops in low light, extreme angles, or when the face is partially covered. Similar-looking individuals may cause confusion.

### When It Struggles

Recognition may fail or be inaccurate when:

Poor Lighting
- Very dark rooms (accuracy drops to ~70%)
- Harsh backlighting (like sitting in front of a bright window)
- Solution: Use front lighting or lamp facing you

Physical Changes
- Grew a beard or shaved since registration
- Changed hairstyle dramatically
- Wearing glasses if you didn't have them during registration
- Solution: Re-register with updated photos

Camera Issues
- Low-quality webcam (below 720p)
- Dirty camera lens
- Solution: Clean lens, use better camera if possible


## Known Limitations & Future Improvements

### Current Limitations

Basic liveness detection may not stop advanced spoofing
Performance depends on camera quality and lighting
Not designed for large-scale deployment
Face data is stored locally without encryption

## Technology Stack

Component - Technology 
Programming Language - Python 3.8+  
Computer Vision - OpenCV  
Face Recognition - face_recognition (dlib)  
Database - SQLite  
Data Storage - Pickle 

