import cv2
import numpy as np
import os
from pathlib import Path

FACE_DB = Path(__file__).resolve().parent.parent / "face_db"

face_features = {}
face_size = (112, 112)

def extract_feature(face_img):
    gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, face_size)
    return resized.flatten()

def load_face_database():
    for file in os.listdir(FACE_DB):
        img = cv2.imread(str(FACE_DB / file))
        if img is None:
            continue
        name = file.split(".")[0]
        face_features[name] = extract_feature(img)

def recognize_face(face_img, threshold=6000):
    feature = extract_feature(face_img)

    best_match = None
    min_dist = float("inf")

    for name, db_feature in face_features.items():
        dist = np.linalg.norm(feature - db_feature)
        if dist < min_dist:
            min_dist = dist
            best_match = name

    if min_dist < threshold:
        return best_match
    return None

