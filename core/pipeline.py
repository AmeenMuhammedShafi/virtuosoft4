# core/pipeline.py

import cv2
import logging
import time


class SurveillancePipeline:

    def __init__(

        self,

        detector,
        tracker,
        face_detector,
        recognizer,
        state_manager,
        rule_engine,
        overlay_manager,
        event_logger,
        alert_manager
        ,
        detection_interval=1,
        recognition_cooldown_seconds=5,
    ):

        self.detector = detector
        self.tracker = tracker

        self.face_detector = face_detector
        self.recognizer = recognizer

        self.state_manager = state_manager
        self.rule_engine = rule_engine

        self.overlay_manager = overlay_manager

        self.event_logger = event_logger
        self.alert_manager = alert_manager

        # face confidence threshold to consider "clear" for recognition
        # lowered to reduce false FACE_UNCLEAR warnings
        self.face_confidence_threshold = 0.4
        # =================================================
        # TRACK CACHE (avoid repeated recognition)
        # =================================================

        self.recognition_cache = {}

        # =================================================
        # PERFORMANCE TUNING
        # detection_interval: run detector every N frames (1 == every frame)
        # recognition_cooldown_seconds: do not re-run recognition for a track
        # within this many seconds (reduces expensive face model calls)
        # =================================================

        self.detection_interval = detection_interval

        self.recognition_cooldown_seconds = recognition_cooldown_seconds

        self.last_detections = []

    # =====================================================
    # MAIN RUN LOOP
    # =====================================================

    def run(self, camera_index=0, show=True):

        # accept both names for compatibility
        cap = cv2.VideoCapture(camera_index)

        if not cap.isOpened():

            logging.error("Camera not accessible")

            return

        logging.info("Pipeline started")

        frame_id = 0

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            frame_id += 1

            # =================================================
            # 1. DETECTION (throttled)
            # =================================================

            if (
                self.detection_interval <= 1
                or frame_id % self.detection_interval == 0
            ):

                detections = self.detector.detect(frame)

                self.last_detections = detections

            else:

                # reuse previous detections to keep tracker fed
                detections = list(self.last_detections)

            # =================================================
            # 2. TRACKING
            # =================================================

            tracks = self.tracker.update(detections)

            person_count = len(tracks)

            logging.debug(
                "[FRAME %d] persons=%d tracks=%d",
                frame_id,
                person_count,
                len(tracks),
            )

            # =================================================
            # 3. STATE UPDATE
            # NOTE: state is updated after per-track recognition so
            # authenticated counts reflect newly recognized identities.
            # =================================================

            # =================================================
            # 4. PROCESS EACH TRACK
            # =================================================

            for track in tracks:

                track_id = track.track_id
                bbox = track.bbox

                # ensure integer bbox (fixes your slicing crash)
                x1, y1, x2, y2 = map(int, bbox)

                # clamp safety
                x1 = max(0, x1)
                y1 = max(0, y1)

                x2 = max(x1 + 1, x2)
                y2 = max(y1 + 1, y2)

                crop = frame[y1:y2, x1:x2]

                # =================================================
                # 4A. FACE DETECTION
                # =================================================

                face = self.face_detector.detect_primary_face(crop)

                identity = None
                confidence = None

                # =================================================
                # 4B. RECOGNITION (THROTTLED PER TRACK)
                # =================================================

                if face.detected:

                    now = time.time()

                    cache = self.recognition_cache.get(track_id)

                    should_recognize = False

                    if cache is None:

                        should_recognize = True

                    else:

                        last_time = cache.get("time", 0)

                        if (now - last_time) >= self.recognition_cooldown_seconds:

                            should_recognize = True

                    if should_recognize:

                        result = self.recognizer.recognize(crop)

                        identity = result.get("identity")

                        confidence = result.get("confidence")

                        employee_id = result.get("employee_id")

                        # cache a small record with timestamp
                        self.recognition_cache[track_id] = {
                            "identity": identity,
                            "employee_id": employee_id,
                            "confidence": confidence,
                            "time": now,
                        }

                        # LOG RECOGNITION
                        if identity:

                            self.event_logger.log_recognition(
                                track_id,
                                identity,
                                confidence,
                            )

                            # update track identity state
                            track.update_identity(employee_id, identity, confidence)

                    else:

                        # reuse cache
                        identity = cache.get("identity")

                        confidence = cache.get("confidence") if cache else None

                        employee_id = cache.get("employee_id") if cache else None

                        if identity:

                            track.update_identity(employee_id, identity, confidence)

                # =================================================
                # 5. RULE ENGINE (per-track)
                # Pass richer context for decisions: face clarity,
                # recognition match, spoof status, and identity stability
                # =================================================

                face_clear = False

                face_detected = False

                if face.detected:

                    face_detected = True

                    face_conf = getattr(face, "confidence", None)

                    if face_conf is None:

                        # treat detected face as clear when no confidence available
                        face_clear = True

                    else:

                        face_clear = face_conf >= self.face_confidence_threshold

                    # mark face as visible on track for violation logic
                    track.face_visible = True

                else:

                    track.face_visible = False

                recognition_matched = False

                if identity is not None:

                    recognition_matched = True

                recognition_confidence = confidence

                event = self.rule_engine.evaluate(
                    track_id=track_id,
                    identity=identity,
                    person_count=person_count,
                    face_clear=face_clear,
                    face_detected=face_detected,
                    recognition_matched=recognition_matched,
                    recognition_confidence=recognition_confidence,
                    recognized=getattr(track, "recognized", False),
                    spoof_detected=getattr(track, "spoof_detected", False),
                    identity_stable=getattr(track, "identity_stable", False),
                )

                if event:

                    self.event_logger.log_event(event)

                    # send alerts only for non-INFO severities (authenticated events are INFO)
                    sev = event.get("severity", "INFO")

                    if sev != "INFO":

                        self.alert_manager.trigger(
                            event_type=event.get("event_type"),
                            severity=sev,
                            message=event.get("message", ""),
                            metadata=event.get("metadata"),
                        )

                # =================================================
                # 7. PER-TRACK EVENTS (ALERTS) -- pipeline-level
                # =================================================

                event = self.rule_engine.evaluate(
                    track_id=track_id,
                    identity=identity,
                    person_count=person_count,
                )

                # =================================================
                # 8. EVENTS + ALERTS (per-track)
                # =================================================

                if event:

                    self.event_logger.log_event(event)

                    if event["event_type"] == "INTRUSION":

                        self.alert_manager.intrusion_alert(track_id)

                    elif event["event_type"] == "UNKNOWN_PERSON":

                        self.alert_manager.unknown_person_alert(track_id)

                    elif event["event_type"] == "MULTIPLE_PEOPLE":

                        self.alert_manager.multiple_people_alert(person_count)


            # =================================================
            # AFTER PROCESSING TRACKS: update state and compute violations
            # so counts and overlays reflect recognition performed above.
            # =================================================

            self.state_manager.update(tracks)

            violations = self.rule_engine.evaluate(self.state_manager)

            # =================================================
            # 9. OVERLAY (draw whole frame once)
            # =================================================

            frame = self.overlay_manager.draw(
                frame, tracks, violations, self.state_manager
            )

            # =================================================
            # 10. DISPLAY (optional)
            # =================================================

            if show:

                try:

                    cv2.imshow("Surveillance", frame)

                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break

                except cv2.error as e:

                    logging.warning(
                        "cv2.imshow failed (disabling display): %s", e
                    )

                    show = False

        cap.release()
        cv2.destroyAllWindows()