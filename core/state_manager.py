# core/state_manager.py

from tracking.track import PersonTrack


class StateManager:

    def __init__(self):

        # =================================================
        # ACTIVE TRACKS
        # =================================================

        self.active_tracks = {}

        # =================================================
        # ROOM STATE
        # =================================================

        self.total_people = 0

        self.authenticated_people = 0

        self.unknown_people = 0

        self.spoofed_people = 0

        # =================================================
        # FRAME INFO
        # =================================================

        self.current_frame = 0

    # =====================================================
    # UPDATE STATE
    # =====================================================

    def update_tracks(
        self,
        tracks
    ):

        self.active_tracks = {}

        authenticated = 0

        unknown = 0

        spoofed = 0

        # =================================================
        # PROCESS TRACKS
        # =================================================

        for track in tracks:

            if not track.active:
                continue

            self.active_tracks[
                track.track_id
            ] = track

            # =============================================
            # AUTHENTICATED
            # =============================================

            if (
                track.recognized
                and
                not track.spoof_detected
            ):

                authenticated += 1

            # =============================================
            # UNKNOWN
            # =============================================

            elif not track.recognized:

                unknown += 1

            # =============================================
            # SPOOF
            # =============================================

            if track.spoof_detected:

                spoofed += 1

        # =================================================
        # GLOBAL COUNTS
        # =================================================

        self.total_people = len(
            self.active_tracks
        )

        self.authenticated_people = authenticated

        self.unknown_people = unknown

        self.spoofed_people = spoofed

    # =====================================================
    # BACKWARDS-COMPATIBLE ALIAS
    # =====================================================

    def update(self, tracks):

        """Compatibility wrapper used by older pipeline code.

        Keeps minimal surface changes: delegates to `update_tracks`.
        """

        return self.update_tracks(tracks)

    # =====================================================
    # GET TRACK
    # =====================================================

    def get_track(
        self,
        track_id
    ):

        return self.active_tracks.get(
            track_id
        )

    # =====================================================
    # GET ACTIVE TRACKS
    # =====================================================

    def get_active_tracks(self):

        return list(
            self.active_tracks.values()
        )

    # =====================================================
    # GET ROOM SUMMARY
    # =====================================================

    def get_summary(self):

        return {

            "total_people":
                self.total_people,

            "authenticated_people":
                self.authenticated_people,

            "unknown_people":
                self.unknown_people,

            "spoofed_people":
                self.spoofed_people
        }

    # =====================================================
    # DEBUG PRINT
    # =====================================================

    def print_state(self):

        print("\n========== ROOM STATE ==========")

        print(
            f"Total People: "
            f"{self.total_people}"
        )

        print(
            f"Authenticated: "
            f"{self.authenticated_people}"
        )

        print(
            f"Unknown: "
            f"{self.unknown_people}"
        )

        print(
            f"Spoofed: "
            f"{self.spoofed_people}"
        )

        print("================================\n")