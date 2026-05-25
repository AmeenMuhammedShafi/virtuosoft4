from collections import defaultdict, deque
import time


class IdentityStabilizer:

    def __init__(self, window=10, min_confirm=6):
        self.window = window
        self.min_confirm = min_confirm

        self.history = defaultdict(lambda: deque(maxlen=window))
        self.final_identity = {}

    def update(self, track_id, name):

        self.history[track_id].append(name)

        # majority vote
        counts = {}
        for n in self.history[track_id]:
            counts[n] = counts.get(n, 0) + 1

        best_name = max(counts, key=counts.get)
        best_count = counts[best_name]

        if best_count >= self.min_confirm:
            self.final_identity[track_id] = best_name

        return self.final_identity.get(track_id, "Unstable")