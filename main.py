# main.py

from detectors.person_detector import PersonDetector
from detectors.face_detector import FaceDetector

from tracking.bytetrack_wrapper import (
    ByteTrackWrapper
)

from recognition.embedding_database import (
    EmbeddingDatabase
)

from recognition.face_recognizer import (
    FaceRecognizer
)

from alerts.event_logger import EventLogger
from alerts.notifier import Notifier
from alerts.alert_manager import AlertManager
import logging
import os

# basic logging for the application
logging.basicConfig(
    level=logging.INFO,
    format="[%(levelname)s] %(asctime)s %(message)s"
)

from core.state_manager import (
    StateManager
)

from core.rule_engine import (
    RuleEngine
)

from core.overlay_manager import (
    OverlayManager
)

from core.pipeline import (
    SurveillancePipeline
)


# =========================================================
# BUILD SYSTEM
# =========================================================

def build_pipeline():

    # =====================================================
    # DETECTOR
    # =====================================================

    detector = PersonDetector(

        model_path=
            "models/yolov8n.onnx",

        confidence_threshold=0.4
    )

    # =====================================================
    # TRACKER
    # =====================================================

    tracker = ByteTrackWrapper(

        track_activation_threshold=0.25
    )

    # =====================================================
    # FACE DETECTOR
    # =====================================================

    face_detector = FaceDetector(

        provider="CPUExecutionProvider"
    )

    # =====================================================
    # DATABASE
    # =====================================================

    database = EmbeddingDatabase(

        embeddings_dir=
            "storage/embeddings",

        similarity_threshold=0.50
    )

    # =====================================================
    # RECOGNIZER
    # =====================================================

    recognizer = FaceRecognizer(

        embedding_database=database,

        provider="CPUExecutionProvider"
    )

    # =====================================================
    # STATE MANAGER
    # =====================================================

    state_manager = StateManager()

    # =====================================================
    # EVENT LOGGER + ALERTS
    # =====================================================

    event_logger = EventLogger()

    notifier = Notifier(enable_console=True)

    alert_manager = AlertManager(notifier=notifier)

    # =====================================================
    # RULE ENGINE
    # =====================================================

    rule_engine = RuleEngine(

        max_people_allowed=2
    )

    # =====================================================
    # OVERLAY MANAGER
    # =====================================================

    overlay_manager = OverlayManager()

    # =====================================================
    # PIPELINE
    # =====================================================

    pipeline = SurveillancePipeline(

        detector=detector,

        tracker=tracker,

        face_detector=face_detector,

        recognizer=recognizer,

        state_manager=state_manager,

        rule_engine=rule_engine,

        overlay_manager=overlay_manager,

        event_logger=event_logger,

        alert_manager=alert_manager
    )

    return pipeline


# =========================================================
# ENTRYPOINT
# =========================================================

if __name__ == "__main__":

    pipeline = build_pipeline()

    # support headless runs via env var `HEADLESS=1`
    headless = os.environ.get("HEADLESS", "0") in ("1", "true", "True")

    pipeline.run(camera_index=0, show=not headless)