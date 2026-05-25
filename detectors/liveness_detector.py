# detectors/liveness_detector.py

from core.contracts import (
    LivenessResult
)


class LivenessDetector:

    def __init__(

        self,

        enabled=False,

        confidence_threshold=0.5
    ):

        self.enabled = enabled

        self.confidence_threshold = \
            confidence_threshold

    # =====================================================
    # CHECK LIVENESS
    # =====================================================

    def check(
        self,
        frame,
        face_result
    ):

        # =================================================
        # DISABLED MODE
        # =================================================

        if not self.enabled:

            return LivenessResult(

                is_live=True,

                confidence=1.0,

                reason="disabled"
            )

        # =================================================
        # FACE REQUIRED
        # =================================================

        if not face_result.detected:

            return LivenessResult(

                is_live=False,

                confidence=0.0,

                reason="no_face"
            )

        # =================================================
        # PLACEHOLDER LOGIC
        # =================================================
        #
        # Production systems later replace this with:
        #
        # - blink analysis
        # - depth estimation
        # - texture analysis
        # - challenge-response
        # - temporal analysis
        # - CNN anti-spoof model
        #
        # ================================================

        confidence = 0.95

        is_live = (
            confidence >=
            self.confidence_threshold
        )

        return LivenessResult(

            is_live=is_live,

            confidence=confidence,

            reason=(
                "live"
                if is_live
                else
                "spoof_detected"
            )
        )