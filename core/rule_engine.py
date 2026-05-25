# core/rule_engine.py

from core.contracts import RuleViolation


class RuleEngine:

    def __init__(

        self,

        max_people_allowed=2
    ):
        # store configuration
        self.max_people_allowed = max_people_allowed

    # =====================================================
    # EVALUATE RULES
    # Supports two call styles for backward compatibility:
    #  - evaluate(state_manager) -> returns list[RuleViolation]
    #  - evaluate(track_id=..., identity=..., person_count=...) -> returns single event dict or None
    # =====================================================

    def evaluate(self, *args, **kwargs):

        # -------------------------------------------------
        # Old-style: evaluate(state_manager)
        # -------------------------------------------------
        if len(args) == 1 and hasattr(args[0], "get_active_tracks"):

            state_manager = args[0]

            violations = []

            active_tracks = state_manager.get_active_tracks()

            # RULE 1: EXACT OCCUPANCY REQUIRED (0 is allowed)
            # Violate if total_people > 0 and total_people != max_people_allowed
            if state_manager.total_people > 0 and state_manager.total_people != self.max_people_allowed:

                if state_manager.total_people > self.max_people_allowed:

                    violations.append(

                        RuleViolation(

                            rule_name="MAX_OCCUPANCY_EXCEEDED",

                            severity="HIGH",

                            message=(
                                "Too many people inside strong room"
                            ),

                            track_ids=[track.track_id for track in active_tracks],
                        )
                    )

                else:

                    violations.append(

                        RuleViolation(

                            rule_name="MIN_OCCUPANCY_NOT_MET",

                            severity="MEDIUM",

                            message=(

                                f"Not enough people: expected exactly {self.max_people_allowed}"

                            ),

                            track_ids=[track.track_id for track in active_tracks],
                        )
                    )

            # RULE 2: UNKNOWN PERSON (suppress if face not visible)
            for track in active_tracks:

                if not getattr(track, "recognized", False):

                    # Only flag as unknown if face was detected
                    face_visible = getattr(track, "face_visible", False)

                    if face_visible:

                        violations.append(

                            RuleViolation(

                                rule_name="UNKNOWN_PERSON",

                                severity="HIGH",

                                message="Unknown individual detected",

                                track_ids=[track.track_id],
                            )
                        )

            # RULE 3: SPOOF DETECTION
            for track in active_tracks:

                if getattr(track, "spoof_detected", False):

                    violations.append(

                        RuleViolation(

                            rule_name="SPOOF_ATTEMPT",

                            severity="CRITICAL",

                            message="Spoof attempt detected",

                            track_ids=[track.track_id],
                        )
                    )

            # RULE 4: FACE NOT CLEAR (when person detected but no face)
            for track in active_tracks:

                if not getattr(track, "recognized", False) and not getattr(track, "face_visible", False):

                    violations.append(

                        RuleViolation(

                            rule_name="FACE_UNCLEAR",

                            severity="MEDIUM",

                            message="Face not clear for recognition",

                            track_ids=[track.track_id],
                        )
                    )

            return violations

        # -------------------------------------------------
        # New-style: per-track evaluation used by pipeline
        # evaluate(track_id=..., identity=..., person_count=...,
        #          face_clear=bool, recognition_matched=bool,
        #          recognition_confidence=float, recognized=bool,
        #          spoof_detected=bool, identity_stable=bool)
        # Returns a single event dict or None
        # -------------------------------------------------

        track_id = kwargs.get("track_id")

        identity = kwargs.get("identity")

        person_count = kwargs.get("person_count")

        face_clear = kwargs.get("face_clear")

        face_detected = kwargs.get("face_detected")

        recognition_matched = kwargs.get("recognition_matched")

        recognition_confidence = kwargs.get("recognition_confidence")

        recognized = kwargs.get("recognized")

        spoof_detected = kwargs.get("spoof_detected")

        identity_stable = kwargs.get("identity_stable")

        # 1) Occupancy checks (exact match required)
        if person_count is not None and person_count != self.max_people_allowed:

            if person_count < self.max_people_allowed:

                # e.g., only one person detected when two required
                msg = (
                    "Only one person detected"
                    if person_count == 1
                    else f"Only {person_count} people detected"
                )

                return {
                    "event_type": "UNDER_OCCUPANCY",
                    "severity": "WARNING",
                    "message": msg,
                    "track_id": track_id,
                    "metadata": {"people_count": person_count},
                }

            else:

                return {
                    "event_type": "OVER_OCCUPANCY",
                    "severity": "CRITICAL",
                    "message": f"More than {self.max_people_allowed} people detected",
                    "track_id": track_id,
                    "metadata": {"people_count": person_count},
                }

        # 2) Recognition-first logic: if already recognized, prefer authentication
        if recognized:

            # If spoof detected on an authenticated track, escalate
            if spoof_detected:

                return {
                    "event_type": "SPOOF_DETECTED",
                    "severity": "CRITICAL",
                    "message": "Possible spoof detected",
                    "track_id": track_id,
                }

            # Authenticated (logged as INFO; pipeline suppresses INFO alerts)
            return {
                "event_type": "AUTHENTICATED",
                "severity": "INFO",
                "message": "Authenticated",
                "track_id": track_id,
                "metadata": {"confidence": recognition_confidence},
            }

        # If face detected but not clear enough for recognition, warn
        # Skip if face not detected at all
        if face_detected and not face_clear:

            return {
                "event_type": "FACE_UNCLEAR",
                "severity": "WARNING",
                "message": "Face not clear for recognition",
                "track_id": track_id,
            }

        # Unauthorized access not required per user

        # 3) Liveness / spoof checks
        if spoof_detected:

            return {
                "event_type": "SPOOF_DETECTED",
                "severity": "CRITICAL",
                "message": "Possible spoof detected",
                "track_id": track_id,
            }

        return None