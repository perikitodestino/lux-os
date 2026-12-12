"""Recognise a pair of short pulses in timestamped HW-484 amplitude samples."""


class ClapDetector:
    def __init__(self):
        self.hits = 0
        self.pairs = 0
        self.reset_sequence()

    def reset_sequence(self):
        self.previous = None
        self.last_loud = None
        self.start = None
        self.first = None

    def feed(self, now, loud):
        """Return True once per pair, after 200 ms of quiet following the second hit."""
        if self.previous == now:
            return False
        if self.previous is None or not 0 < now - self.previous <= 180:
            self.reset_sequence()
            self.last_loud = now
        self.previous = now

        if loud:
            if now - self.last_loud > 200:
                self.hits += 1
                self.start = now
            self.last_loud = now
            if self.start is not None and now - self.start > 200:
                self.first = self.start = None
            return False

        if self.start is None or now - self.last_loud <= 200:
            if self.start is None and self.first is not None and now - self.first > 1500:
                self.first = None
            return False

        hit = self.start
        self.start = None
        if self.first is not None and 500 <= hit - self.first <= 1500:
            self.first = None
            self.pairs += 1
            return True
        self.first = hit
        return False
