# recognition/enrollment_manager.py

import os
import cv2
import pickle

import numpy as np

from detectors.face_detector import (
    FaceDetector
)


class EnrollmentManager:

    def __init__(

        self,

        embeddings_dir=
            "storage/embeddings",

        provider=
            "CPUExecutionProvider"
    ):

        self.embeddings_dir = embeddings_dir

        self.face_detector = FaceDetector(
            provider=provider
        )

        # =================================================
        # REQUIRED POSES
        # =================================================

        self.required_poses = [

            "front",

            "left",

            "right",

            "up",

            "down"
        ]

    # =====================================================
    # GET POSE INSTRUCTION
    # =====================================================

    def get_pose_instruction(
        self,
        pose_name
    ):

        instructions = {

            "front":
                "Look straight",

            "left":
                "Turn slightly left",

            "right":
                "Turn slightly right",

            "up":
                "Look slightly up",

            "down":
                "Look slightly down"
        }

        return instructions.get(
            pose_name,
            "Adjust face"
        )

    # =====================================================
    # FACE QUALITY CHECK
    # =====================================================

    def validate_face(
        self,
        face_result
    ):

        if not face_result.detected:

            return (
                False,
                "No face detected"
            )

        x1, y1, x2, y2 = \
            face_result.bbox

        width = x2 - x1
        height = y2 - y1

        # =================================================
        # SMALL FACE
        # =================================================

        if width < 80 or height < 80:

            return (
                False,
                "Move closer"
            )

        # =================================================
        # LOW CONFIDENCE
        # =================================================

        if face_result.confidence < 0.5:

            return (
                False,
                "Face unclear"
            )

        return (
            True,
            "Good capture"
        )

    # =====================================================
    # CAPTURE EMBEDDING
    # =====================================================

    def capture_embedding(
        self,
        frame
    ):

        face_result = \
            self.face_detector.detect_primary_face(
                frame
            )

        valid, message = \
            self.validate_face(
                face_result
            )

        if not valid:

            return (
                False,
                message,
                None
            )

        return (

            True,

            "Capture success",

            face_result.embedding
        )

    # =====================================================
    # COMPUTE AVERAGE EMBEDDING
    # =====================================================

    def compute_average_embedding(
        self,
        embeddings
    ):

        stacked = np.stack(
            embeddings,
            axis=0
        )

        average = np.mean(
            stacked,
            axis=0
        )

        norm = np.linalg.norm(
            average
        )

        if norm > 0:

            average = average / norm

        return average.astype(
            np.float32
        )

    # =====================================================
    # SAVE ENROLLMENT
    # =====================================================

    def save_enrollment(

        self,

        employee_id,

        employee_name,

        pose_embeddings
    ):

        employee_dir = os.path.join(

            self.embeddings_dir,

            employee_id
        )

        os.makedirs(
            employee_dir,
            exist_ok=True
        )

        embeddings = list(
            pose_embeddings.values()
        )

        average_embedding = \
            self.compute_average_embedding(
                embeddings
            )

        save_data = {

            "employee_id":
                employee_id,

            "employee_name":
                employee_name,

            "average_embedding":
                average_embedding,

            "embeddings":
                pose_embeddings
        }

        save_path = os.path.join(

            employee_dir,

            "embeddings.pkl"
        )

        with open(
            save_path,
            "wb"
        ) as f:

            pickle.dump(
                save_data,
                f
            )

        return save_path