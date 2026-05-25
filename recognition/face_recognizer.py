# recognition/face_recognizer.py

import cv2
import numpy as np
import insightface

from core.contracts import (
    FaceResult,
    RecognitionResult
)


class FaceRecognizer:

    def __init__(
        self,
        embedding_database,
        provider="CPUExecutionProvider"
    ):

        self.database = embedding_database

        # =================================================
        # INSIGHTFACE MODEL
        # =================================================

        self.app = insightface.app.FaceAnalysis(

            name="buffalo_l",

            providers=[provider]
        )

        self.app.prepare(
            ctx_id=0,
            det_size=(640, 640)
        )

    # =====================================================
    # DETECT FACE
    # =====================================================

    def detect_face(
        self,
        frame
    ):

        faces = self.app.get(frame)

        if len(faces) == 0:

            return FaceResult(
                detected=False
            )

        # =================================================
        # LARGEST FACE
        # =================================================

        largest_face = max(

            faces,

            key=lambda face:
                (
                    face.bbox[2] - face.bbox[0]
                ) *
                (
                    face.bbox[3] - face.bbox[1]
                )
        )

        x1, y1, x2, y2 = map(
            int,
            largest_face.bbox
        )

        embedding = np.array(
            largest_face.embedding,
            dtype=np.float32
        )

        return FaceResult(

            detected=True,

            bbox=[x1, y1, x2, y2],

            embedding=embedding,

            confidence=1.0
        )

    # =====================================================
    # RECOGNIZE
    # =====================================================

    def recognize(
        self,
        frame
    ):

        # =================================================
        # FACE DETECTION
        # =================================================

        face_result = self.detect_face(
            frame
        )

        if not face_result.detected:
            return {
                "face": face_result,
                "identity": None,
                "employee_id": None,
                "confidence": 0.0,
                "matched": False,
            }

        # =================================================
        # DATABASE MATCHING
        # =================================================

        recognition_result = \
            self.database.find_best_match(
                face_result.embedding
            )
        if recognition_result.matched:

            identity = recognition_result.employee_name

            employee_id = recognition_result.employee_id

            confidence = recognition_result.confidence

        else:

            identity = None

            employee_id = None

            confidence = recognition_result.confidence

        return {
            "face": face_result,
            "identity": identity,
            "employee_id": employee_id,
            "confidence": confidence,
            "matched": recognition_result.matched,
        }