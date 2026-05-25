# alerts/alert_manager.py

import time


class AlertManager:

    def __init__(

        self,

        notifier=None,

        cooldown_seconds=10
    ):

        self.notifier = notifier

        self.cooldown_seconds = \
            cooldown_seconds

        # =================================================
        # ALERT COOLDOWN TRACKING
        # =================================================

        self.last_alert_times = {}

    # =====================================================
    # CAN ALERT
    # =====================================================

    def can_trigger(
        self,
        alert_key
    ):

        current_time = time.time()

        last_time = self.last_alert_times.get(
            alert_key,
            0
        )

        elapsed = (
            current_time -
            last_time
        )

        return elapsed >= self.cooldown_seconds

    # =====================================================
    # MARK ALERT
    # =====================================================

    def mark_triggered(
        self,
        alert_key
    ):

        self.last_alert_times[
            alert_key
        ] = time.time()

    # =====================================================
    # TRIGGER ALERT
    # =====================================================

    def trigger(

        self,

        event_type,

        severity="INFO",

        message="",

        metadata=None
    ):

        alert_key = f"{event_type}"

        # =================================================
        # COOLDOWN PROTECTION
        # =================================================

        if not self.can_trigger(
            alert_key
        ):

            return False

        self.mark_triggered(
            alert_key
        )

        # =================================================
        # ALERT OBJECT
        # =================================================

        alert = {

            "event_type":
                event_type,

            "severity":
                severity,

            "message":
                message,

            "metadata":
                metadata or {}
        }

        # =================================================
        # CONSOLE
        # =================================================

        import logging

        logging.info(
            "[ALERT] %s | %s | %s",
            severity,
            event_type,
            message,
        )

        # =================================================
        # NOTIFIER
        # =================================================

        if self.notifier:

            self.notifier.send(
                alert
            )

        return True

    # =====================================================
    # SECURITY HELPERS
    # =====================================================

    def intrusion_alert(
        self,
        track_id
    ):

        return self.trigger(

            event_type=
                "INTRUSION",

            severity=
                "CRITICAL",

            message=
                f"Unauthorized "
                f"person detected "
                f"(Track {track_id})"
        )

    def unknown_person_alert(
        self,
        track_id
    ):

        return self.trigger(

            event_type=
                "UNKNOWN_PERSON",

            severity=
                "WARNING",

            message=
                f"Unknown person "
                f"(Track {track_id})"
        )

    def multiple_people_alert(
        self,
        people_count
    ):

        return self.trigger(

            event_type=
                "MULTIPLE_PEOPLE",

            severity=
                "CRITICAL",

            message=
                f"{people_count} people detected"
        )

    def spoof_alert(
        self,
        track_id
    ):

        return self.trigger(

            event_type=
                "SPOOF_DETECTED",

            severity=
                "CRITICAL",

            message=
                f"Possible spoof "
                f"attack "
                f"(Track {track_id})"
        )