import face_recognition
import numpy as np
import cv2
import os

def encode_face(image_path):
    try:
        # Validate file exists
        if not os.path.exists(image_path):
            print(f"Error encoding face: Image file not found: {image_path}")
            return None
        
        # Load image with error handling
        try:
            image = face_recognition.load_image_file(image_path)
        except Exception as e:
            print(f"Error loading image file: {e}")
            # Try loading with OpenCV as fallback
            try:
                cv_image = cv2.imread(image_path)
                if cv_image is None:
                    print(f"Error encoding face: Could not load image with OpenCV either")
                    return None
                # Convert BGR to RGB
                image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
            except Exception as cv_error:
                print(f"Error loading with OpenCV: {cv_error}")
                return None
        
        # Validate image format
        if image is None or image.size == 0:
            print(f"Error encoding face: Invalid image data")
            return None
            
        encodings = face_recognition.face_encodings(image)
        
        if len(encodings) == 0:
            print(f"Error encoding face: No faces detected in image")
            return None
        
        print(f"Face encoded successfully from {image_path}")
        return encodings[0]
    except Exception as e:
        print(f"Error encoding face: {e}")
        import traceback
        traceback.print_exc()
        return None

def save_face_encoding(encoding, file_path):
    try:
        np.save(file_path, encoding)
        return True
    except Exception as e:
        print(f"Error saving encoding: {e}")
        return False

def load_face_encoding(file_path):
    try:
        return np.load(file_path)
    except Exception as e:
        print(f"Error loading encoding: {e}")
        return None

def compare_faces(known_encoding, unknown_image_path, tolerance=0.6):
    try:
        unknown_image = face_recognition.load_image_file(unknown_image_path)
        unknown_encodings = face_recognition.face_encodings(unknown_image)
        
        if len(unknown_encodings) == 0:
            return False, 0.0
        
        unknown_encoding = unknown_encodings[0]
        
        results = face_recognition.compare_faces([known_encoding], unknown_encoding, tolerance=tolerance)
        
        face_distances = face_recognition.face_distance([known_encoding], unknown_encoding)
        
        match = results[0]
        confidence = 1 - face_distances[0]
        
        return match, confidence
    except Exception as e:
        print(f"Error comparing faces: {e}")
        return False, 0.0

def compare_faces_from_frame(known_encoding, frame, tolerance=0.6):
    try:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        
        if len(face_encodings) == 0:
            return False, 0.0, None
        
        for face_encoding, face_location in zip(face_encodings, face_locations):
            results = face_recognition.compare_faces([known_encoding], face_encoding, tolerance=tolerance)
            face_distances = face_recognition.face_distance([known_encoding], face_encoding)
            
            match = results[0]
            confidence = 1 - face_distances[0]
            
            if match:
                return True, confidence, face_location
        
        return False, 0.0, None
    except Exception as e:
        print(f"Error comparing faces from frame: {e}")
        return False, 0.0, None

def detect_face_in_frame(frame):
    try:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame)
        return len(face_locations) > 0
    except Exception as e:
        print(f"Error detecting face: {e}")
        return False
