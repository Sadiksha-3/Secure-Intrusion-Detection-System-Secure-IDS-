# agent/detection/brute_force.py

import time
from collections import defaultdict

class BruteForceDetector:
    def __init__(self, threshold=5, time_window=60):
        self.threshold = threshold
        self.time_window = time_window
        self.attempts = defaultdict(list)

    def check(self, ip):
        current_time = time.time()

        # add attempt
        self.attempts[ip].append(current_time)

        # remove old attempts
        self.attempts[ip] = [
            t for t in self.attempts[ip]
            if current_time - t <= self.time_window
        ]

        # detect brute force
        if len(self.attempts[ip]) >= self.threshold:
            return True

        return False
