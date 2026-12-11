
import pickle
import numpy as np

from database.student_queries import get_all_students_with_encoding

from recognition.face_encoder import generate_face_encoding
from recognition.face_matcher import match_face


class RecognitionEngine:

    def __init__(self, tolerance=0.45):

        self.tolerance = tolerance

        self.students = []
        self.known_encodings = []

        self.load_registered_students()

    def load_registered_students(self):
        """
        Load registered students and their face encodings.
        """

        records = get_all_students_with_encoding()

        students = []
        encodings = []

        for student in records:

            try:
                encoding = pickle.loads(
                    student["face_encoding"]
                )

                encoding = np.asarray(
                    encoding,
                    dtype=np.float64
                )

                if encoding.shape != (128,):
                    continue

                students.append(student)
                encodings.append(encoding)

            except Exception as e:
                print(f"Encoding load error: {e}")

        self.students = students
        self.known_encodings = encodings

        print(
            f"Loaded {len(self.students)} registered students."
        )

    def recognize(self, frame, face_locations):
        """
        Recognize a face using locations detected by the pipeline.
        """

        if not face_locations or len(face_locations) != 1:
            return None

        if not self.known_encodings:
            return None

        unknown_encoding = generate_face_encoding(
            frame,
            face_locations
        )

        if unknown_encoding is None:
            return None

        match_index = match_face(
            self.known_encodings,
            unknown_encoding,
            self.tolerance
        )

        if match_index is None:
            return None

        return self.students[match_index]
