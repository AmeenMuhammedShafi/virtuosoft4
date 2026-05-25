# tracking/tracker_manager.py

from ultralytics import YOLO

from tracking.track import PersonTrack


class TrackerManager:

    def __init__(self, model_path):

        # =================================================
        # YOLO TRACKER
        # =================================================

        self.model = YOLO(
            model_path,
            task="detect"
        )

        # =================================================
        # TRACK MEMORY
        # =================================================

        self.active_tracks = {}

        self.max_missing_frames = 30

    # =====================================================
    # UPDATE TRACKS
    # =====================================================

    def update(
        self,
        frame,
        frame_number
    ):

        results = self.model.track(
            frame,
            persist=True,
            tracker="bytetrack.yaml",
            verbose=False
        )[0]

        updated_track_ids = set()

        # =================================================
        # NO DETECTIONS
        # =================================================

        if results.boxes is None:

            self._handle_missing_tracks()

            return list(
                self.active_tracks.values()
            )

        # =================================================
        # PROCESS TRACKS
        # =================================================

        for box in results.boxes:

            if box.id is None:
                continue

            class_id = int(box.cls[0])

            # person only
            if class_id != 0:
                continue

            track_id = int(box.id[0])

            confidence = float(box.conf[0])

            x1, y1, x2, y2 = map(
                int,
                box.xyxy[0]
            )

            bbox = [x1, y1, x2, y2]

            updated_track_ids.add(track_id)

            # =============================================
            # EXISTING TRACK
            # =============================================

            if track_id in self.active_tracks:

                track = self.active_tracks[track_id]

                track.update_bbox(bbox)

                track.mark_seen(frame_number)

                track.confidence = confidence

            # =============================================
            # NEW TRACK
            # =============================================

            else:

                track = PersonTrack(

                    track_id=track_id,

                    bbox=bbox,

                    confidence=confidence,

                    class_id=class_id,

                    first_seen_frame=frame_number,

                    last_seen_frame=frame_number
                )

                track.total_visible_frames = 1

                self.active_tracks[track_id] = track

        # =================================================
        # HANDLE LOST TRACKS
        # =================================================

        self._update_missing_tracks(
            updated_track_ids
        )

        return list(
            self.active_tracks.values()
        )

    # =====================================================
    # HANDLE MISSING TRACKS
    # =====================================================

    def _update_missing_tracks(
        self,
        updated_track_ids
    ):

        remove_ids = []

        for track_id, track in \
                self.active_tracks.items():

            if track_id not in updated_track_ids:

                track.mark_missed()

                if (
                    track.missed_frames >
                    self.max_missing_frames
                ):

                    track.active = False

                    remove_ids.append(track_id)

        # =============================================
        # REMOVE DEAD TRACKS
        # =============================================

        for track_id in remove_ids:

            del self.active_tracks[track_id]

    # =====================================================
    # HANDLE COMPLETE DETECTION LOSS
    # =====================================================

    def _handle_missing_tracks(self):

        remove_ids = []

        for track_id, track in \
                self.active_tracks.items():

            track.mark_missed()

            if (
                track.missed_frames >
                self.max_missing_frames
            ):

                track.active = False

                remove_ids.append(track_id)

        for track_id in remove_ids:

            del self.active_tracks[track_id]