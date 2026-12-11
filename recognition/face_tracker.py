class FaceTracker:

    def __init__(self, max_disappeared=10):
        self.next_id = 0
        self.tracks = {}
        self.disappeared = {}
        self.max_disappeared = max_disappeared

    def calculate_distance(self, box1, box2):

        center1 = (
            (box1[0] + box1[2]) // 2,
            (box1[1] + box1[3]) // 2
        )

        center2 = (
            (box2[0] + box2[2]) // 2,
            (box2[1] + box2[3]) // 2
        )

        return (
            (center1[0] - center2[0]) ** 2
            +
            (center1[1] - center2[1]) ** 2
        ) ** 0.5

    def update(self, face_locations):

        if not face_locations:
            for track_id in list(self.disappeared):
                self.disappeared[track_id] += 1

                if self.disappeared[track_id] > self.max_disappeared:
                    self.tracks.pop(track_id, None)
                    self.disappeared.pop(track_id, None)

            return self.tracks.copy()

        unmatched_ids = set(self.tracks.keys())

        for location in face_locations:

            best_id = None
            best_distance = float("inf")

            for track_id in unmatched_ids:

                distance = self.calculate_distance(
                    self.tracks[track_id],
                    location
                )

                if distance < best_distance:
                    best_distance = distance
                    best_id = track_id

            if best_id is not None and best_distance < 100:

                self.tracks[best_id] = location
                self.disappeared[best_id] = 0
                unmatched_ids.remove(best_id)

            else:

                track_id = self.next_id
                self.next_id += 1

                self.tracks[track_id] = location
                self.disappeared[track_id] = 0

        for track_id in unmatched_ids:

            self.disappeared[track_id] += 1

            if self.disappeared[track_id] > self.max_disappeared:
                self.tracks.pop(track_id, None)
                self.disappeared.pop(track_id, None)

        return self.tracks.copy()