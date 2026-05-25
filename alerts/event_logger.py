# alerts/event_logger.py

import os
import json
from datetime import datetime


class EventLogger:

    def __init__(

        self,

        logs_dir="storage/logs"
    ):

        self.logs_dir = logs_dir

        os.makedirs(
            self.logs_dir,
            exist_ok=True
        )

        # =================================================
        # DAILY LOG FILE
        # =================================================

        self.log_file = os.path.join(

            self.logs_dir,

            f"{datetime.now().date()}.jsonl"
        )

    # =====================================================
    # CREATE EVENT
    # =====================================================

    def create_event(

        self,

        event_type,

        severity="INFO",

        camera_id="CAM_1",

        track_id=None,

        identity=None,

        confidence=None,

        message="",

        metadata=None
    ):

        event = {

            "timestamp":
                datetime.utcnow().isoformat(),

            "event_type":
                event_type,

            "severity":
                severity,

            "camera_id":
                camera_id,

            "track_id":
                track_id,

            "identity":
                identity,

            "confidence":
                confidence,

            "message":
                message,

            "metadata":
                metadata or {}
        }

        return event

    # =====================================================
    # WRITE EVENT
    # =====================================================

    def log_event(
        self,
        event
    ):

        try:

            with open(
                self.log_file,
                "a"
            ) as f:

                json.dump(
                    event,
                    f
                )

                f.write("\n")

        except Exception as e:

            print(
                f"[LOGGER ERROR] {e}"
            )

    # =====================================================
    # QUICK LOG
    # =====================================================

    def log(

        self,

        event_type,

        severity="INFO",

        camera_id="CAM_1",

        track_id=None,

        identity=None,

        confidence=None,

        message="",

        metadata=None
    ):

        event = self.create_event(

            event_type=
                event_type,

            severity=
                severity,

            camera_id=
                camera_id,

            track_id=
                track_id,

            identity=
                identity,

            confidence=
                confidence,

            message=
                message,

            metadata=
                metadata
        )

        self.log_event(event)

    # =====================================================
    # SECURITY EVENTS
    # =====================================================

    def log_intrusion(

        self,

        track_id,

        message="Unauthorized person detected"
    ):

        self.log(

            event_type=
                "INTRUSION",

            severity=
                "CRITICAL",

            track_id=
                track_id,

            message=
                message
        )

    def log_recognition(

        self,

        track_id,

        identity,

        confidence
    ):

        self.log(

            event_type=
                "RECOGNITION",

            severity=
                "INFO",

            track_id=
                track_id,

            identity=
                identity,

            confidence=
                confidence,

            message=
                f"Recognized {identity}"
        )

    def log_unknown_person(

        self,

        track_id
    ):

        self.log(

            event_type=
                "UNKNOWN_PERSON",

            severity=
                "WARNING",

            track_id=
                track_id,

            message=
                "Unknown person detected"
        )

    def log_multiple_people(

        self,

        people_count
    ):

        self.log(

            event_type=
                "MULTIPLE_PEOPLE",

            severity=
                "CRITICAL",

            message=
                f"{people_count} people detected",

            metadata={
                "people_count":
                    people_count
            }
        )