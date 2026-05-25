from tracking.track import PersonTrack
from tracking.association import compute_iou


class ByteTrackWrapper:

    def __init__(self, track_activation_threshold=0.25, iou_threshold=0.3, max_age=30):

        self.track_activation_threshold = (
            track_activation_threshold
        )

        self.iou_threshold = iou_threshold
        self.max_age = max_age

        self.next_id = 1

        self.active_tracks = {}

        self.frame_number = 0

    # =====================================================
    # COMPUTE IOU FOR MATCHING
    # =====================================================

    def match_detections_to_tracks(self, detections):
        """Match detections to existing tracks using IoU"""
        matched_tracks = []
        unmatched_detections = list(range(len(detections)))
        
        # For each active track, find best matching detection
        for track_id, track in list(self.active_tracks.items()):
            best_iou = 0.0
            best_det_idx = -1
            
            for det_idx in unmatched_detections:
                det = detections[det_idx]
                iou = compute_iou(track.bbox, det.get("bbox"))
                
                if iou > best_iou:
                    best_iou = iou
                    best_det_idx = det_idx
            
            # Match if IoU exceeds threshold
            if best_iou >= self.iou_threshold and best_det_idx >= 0:
                matched_tracks.append((track_id, best_det_idx, best_iou))
                unmatched_detections.remove(best_det_idx)
        
        return matched_tracks, unmatched_detections

    # =====================================================
    # UPDATE WITH TRACK ASSOCIATION
    # =====================================================

    def update(self, detections):

        self.frame_number += 1

        # Match detections to existing tracks
        matched_tracks, unmatched_detections = self.match_detections_to_tracks(detections)
        
        tracks = []

        # =====================================================
        # UPDATE MATCHED TRACKS
        # =====================================================
        
        for track_id, det_idx, iou in matched_tracks:
            det = detections[det_idx]
            track = self.active_tracks[track_id]
            
            # Update track with new detection
            track.bbox = det.get("bbox")
            track.confidence = det.get("confidence", 0.0)
            track.last_seen_frame = self.frame_number
            
            tracks.append(track)

        # =====================================================
        # CREATE NEW TRACKS FOR UNMATCHED DETECTIONS
        # =====================================================
        
        for det_idx in unmatched_detections:
            det = detections[det_idx]
            
            bbox = det.get("bbox")
            confidence = det.get("confidence", 0.0)
            class_id = det.get("class_id", 0)

            track_id = self.next_id
            self.next_id += 1

            track = PersonTrack(

                track_id=track_id,

                bbox=bbox,

                confidence=confidence,

                class_id=class_id,

                first_seen_frame=self.frame_number,

                last_seen_frame=self.frame_number
            )

            self.active_tracks[track_id] = track

            tracks.append(track)

        # =====================================================
        # REMOVE STALE TRACKS
        # =====================================================
        
        stale_ids = []
        for track_id, track in self.active_tracks.items():
            age = self.frame_number - track.last_seen_frame
            if age > self.max_age:
                stale_ids.append(track_id)
        
        for track_id in stale_ids:
            del self.active_tracks[track_id]

        return tracks
