# tracking/track.py

from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class PersonTrack:

    # =====================================================
    # CORE TRACK INFO
    # =====================================================

    track_id: int

    bbox: List[int]

    confidence: float

    class_id: int

    # =====================================================
    # TEMPORAL STATE
    # =====================================================

    first_seen_frame: int

    last_seen_frame: int

    total_visible_frames: int = 0

    missed_frames: int = 0

    active: bool = True

    # =====================================================
    # RECOGNITION STATE
    # =====================================================

    recognized: bool = False

    employee_id: Optional[str] = None

    employee_name: Optional[str] = None

    identity_confidence: float = 0.0

    identity_stable: bool = False

    recognition_attempts: int = 0

    successful_recognitions: int = 0

    # =====================================================
    # LIVENESS STATE
    # =====================================================

    spoof_detected: bool = False

    liveness_confidence: float = 0.0

    # =====================================================
    # FACE STATE
    # =====================================================

    face_visible: bool = False

    last_face_bbox: Optional[List[int]] = None

    # =====================================================
    # ALERT STATE
    # =====================================================

    alert_triggered: bool = False

    # =====================================================
    # HISTORY
    # =====================================================

    bbox_history: List[List[int]] = field(
        default_factory=list
    )

    # =====================================================
    # UPDATE TRACK
    # =====================================================

    def update_bbox(self, bbox):

        self.bbox = bbox

        self.bbox_history.append(bbox)

    # =====================================================
    # UPDATE FRAME STATE
    # =====================================================

    def mark_seen(self, frame_number):

        self.last_seen_frame = frame_number

        self.total_visible_frames += 1

        self.missed_frames = 0

        self.active = True

    # =====================================================
    # MISSED FRAME
    # =====================================================

    def mark_missed(self):

        self.missed_frames += 1

    # =====================================================
    # RECOGNITION UPDATE
    # =====================================================

    def update_identity(
        self,
        employee_id,
        employee_name,
        confidence
    ):

        self.recognized = True

        self.employee_id = employee_id

        self.employee_name = employee_name

        self.identity_confidence = confidence

        # count this as a successful recognition
        self.successful_recognitions += 1

        # identity stabilization policy:
        # - immediate stable if confidence >= 0.70
        # - otherwise require 3 successful recognitions (legacy behavior)
        if confidence is not None and confidence >= 0.70:
            self.identity_stable = True
        elif self.successful_recognitions >= 3:
            self.identity_stable = True

    # =====================================================
    # LIVENESS UPDATE
    # =====================================================

    def update_liveness(
        self,
        spoof_detected,
        confidence
    ):

        self.spoof_detected = spoof_detected

        self.liveness_confidence = confidence