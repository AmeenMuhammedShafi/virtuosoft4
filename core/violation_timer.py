import time


class ViolationTimer:

    def __init__(self, max_people=2, grace_seconds=5):
        self.max_people = max_people
        self.grace_seconds = grace_seconds

        self.violation_start = None

    def update(self, people_count):

        if people_count > self.max_people:

            if self.violation_start is None:
                self.violation_start = time.time()

            elapsed = time.time() - self.violation_start

            if elapsed >= self.grace_seconds:
                return True, elapsed

            return False, elapsed

        self.violation_start = None
        return False, 0