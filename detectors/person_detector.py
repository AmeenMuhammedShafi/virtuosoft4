# detectors/person_detector.py

from ultralytics import YOLO


class PersonDetector:

    def __init__(

        self,

        model_path,

        confidence_threshold=0.4
    ):

        self.confidence_threshold = \
            confidence_threshold

        # =================================================
        # LOAD MODEL
        # =================================================

        self.model = YOLO(
            model_path,
            task="detect"
        )

    # =====================================================
    # DETECT
    # =====================================================

    def detect(
        self,
        frame
    ):

        results = self.model(
            frame,
            verbose=False
        )

        detections = []

        # =================================================
        # PARSE YOLO RESULTS
        # =================================================

        for result in results:

            boxes = result.boxes

            for box in boxes:

                class_id = int(
                    box.cls[0]
                )

                confidence = float(
                    box.conf[0]
                )

                # =========================================
                # PERSON CLASS ONLY
                # =========================================

                if class_id != 0:
                    continue

                # =========================================
                # CONFIDENCE FILTER
                # =========================================

                if (
                    confidence <
                    self.confidence_threshold
                ):

                    continue

                x1, y1, x2, y2 = map(

                    int,

                    box.xyxy[0]
                )

                detections.append({

                    "bbox": [
                        x1,
                        y1,
                        x2,
                        y2
                    ],

                    "confidence":
                        confidence,

                    "class_id":
                        class_id
                })

        return detections