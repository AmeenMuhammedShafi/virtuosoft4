# detectors/face_detector.py

import numpy as np
import insightface

from core.contracts import (
    FaceResult
)


class FaceDetector:

    def __init__(
        self,
        provider="CPUExecutionProvider"
    ):

        # =================================================
        # LOAD INSIGHTFACE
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
    # DETECT FACES
    # =====================================================

    def detect(
        self,
        frame
    ):

        faces = self.app.get(frame)

        results = []

        for face in faces:

            x1, y1, x2, y2 = map(
                int,
                face.bbox
            )

            embedding = np.array(
                face.embedding,
                dtype=np.float32
            )

            confidence = getattr(
                face,
                "det_score",
                1.0
            )

            result = FaceResult(

                detected=True,

                bbox=[
                    x1,
                    y1,
                    x2,
                    y2
                ],

                embedding=embedding,

                confidence=float(
                    confidence
                )
            )

            results.append(result)

        return results

    # =====================================================
    # DETECT LARGEST FACE
    # =====================================================

    def detect_primary_face(
        self,
        frame
    ):

        faces = self.detect(frame)

        if len(faces) == 0:

            return FaceResult(
                detected=False
            )

        largest_face = max(

            faces,

            key=lambda face:

                (
                    face.bbox[2] -
                    face.bbox[0]
                ) *

                (
                    face.bbox[3] -
                    face.bbox[1]
                )
        )

        return largest_face