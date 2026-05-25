# core/overlay_manager.py

import cv2


class OverlayManager:

    def __init__(self):

        self.font = cv2.FONT_HERSHEY_SIMPLEX

    # =====================================================
    # DRAW COMPLETE FRAME
    # =====================================================

    def draw(

        self,

        frame,

        tracks,

        violations,

        state_manager
    ):

        # =================================================
        # DRAW TRACKS
        # =================================================

        for track in tracks:

            self.draw_track(
                frame,
                track
            )

        # =================================================
        # DRAW VIOLATIONS
        # =================================================

        self.draw_violations(
            frame,
            violations
        )

        # =================================================
        # DRAW ROOM STATE
        # =================================================

        self.draw_room_state(
            frame,
            state_manager
        )

        return frame

    # =====================================================
    # DRAW TRACK
    # =====================================================

    def draw_track(
        self,
        frame,
        track
    ):

        x1, y1, x2, y2 = track.bbox

        # =================================================
        # COLOR LOGIC
        # =================================================

        color = (0, 255, 0)

        if not track.recognized:

            color = (0, 165, 255)

        if track.spoof_detected:

            color = (0, 0, 255)

        # =================================================
        # BOX
        # =================================================

        cv2.rectangle(

            frame,

            (x1, y1),

            (x2, y2),

            color,

            2
        )

        # =================================================
        # LABEL
        # =================================================

        label = f"ID {track.track_id}"

        if track.recognized:

            label += (
                f" | "
                f"{track.employee_name}"
            )

            label += (
                f" "
                f"{track.identity_confidence:.2f}"
            )

        else:

            # Check if face is visible
            if not getattr(track, "face_visible", False):
                label += " | Face not clear"
            else:
                label += " | UNKNOWN"

        if track.spoof_detected:

            label += " | SPOOF"

        # debug: show stability status
        if getattr(track, "recognized", False) and not getattr(track, "identity_stable", False):

            label += " [UNSTABLE]"

        # =================================================
        # LABEL BACKGROUND
        # =================================================

        (w, h), _ = cv2.getTextSize(

            label,

            self.font,

            0.6,

            2
        )

        cv2.rectangle(

            frame,

            (x1, y1 - 30),

            (x1 + w + 10, y1),

            color,

            -1
        )

        # =================================================
        # TEXT
        # =================================================

        cv2.putText(

            frame,

            label,

            (x1 + 5, y1 - 8),

            self.font,

            0.6,

            (255, 255, 255),

            2
        )

    # =====================================================
    # DRAW VIOLATIONS
    # =====================================================

    def draw_violations(
        self,
        frame,
        violations
    ):

        start_y = 40

        for violation in violations:

            text = (
                f"[{violation.severity}] "
                f"{violation.message}"
            )

            color = (0, 0, 255)

            if violation.severity == "MEDIUM":
                color = (0, 165, 255)

            if violation.severity == "LOW":
                color = (0, 255, 255)

            cv2.putText(

                frame,

                text,

                (20, start_y),

                self.font,

                0.7,

                color,

                2
            )

            start_y += 35

    # =====================================================
    # DRAW ROOM STATE
    # =====================================================

    def draw_room_state(
        self,
        frame,
        state_manager
    ):

        summary = state_manager.get_summary()

        info_lines = [

            f"People: "
            f"{summary['total_people']}",

            f"Authenticated: "
            f"{summary['authenticated_people']}",

            f"Unknown: "
            f"{summary['unknown_people']}",

            f"Spoofed: "
            f"{summary['spoofed_people']}"
        ]

        start_y = 120

        for line in info_lines:

            cv2.putText(

                frame,

                line,

                (20, start_y),

                self.font,

                0.7,

                (255, 255, 255),

                2
            )

            start_y += 35