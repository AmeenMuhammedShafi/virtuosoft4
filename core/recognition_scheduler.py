# core/recognition_scheduler.py

import numpy as np


class RecognitionScheduler:

    def __init__(self, skip_frames=5):
        self.skip_frames = skip_frames
        self.frame_counter = 0
        self.last_results = {}

    def process(self, frame, tracks, face_detector):

        self.frame_counter += 1

        # reuse last results for stability
        if self.frame_counter % self.skip_frames != 0:
            return self.last_results

        results = {}

        for t in tracks:

            x1, y1, x2, y2 = t["bbox"]

            crop = frame[y1:y2, x1:x2]

            if crop.size == 0:
                continue

            face = face_detector.extract(crop)

            if face is None:
                continue

            results[t["track_id"]] = face

        self.last_results = results

        return results