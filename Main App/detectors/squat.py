from core.base_exercise import BaseExercise


class SquatDetector(BaseExercise):
    DOWN_THRESHOLD = 100   
    UP_THRESHOLD = 160     
    MIN_VISIBILITY = 0.7
    ATTEMPT_THRESHOLD = 140     # bending past this counts as trying to squat
    SHALLOW_HOLD_FRAMES = 30    # how long "TOO HIGH" stays after a shallow squat

    LEFT_HIP = 23
    LEFT_KNEE = 25
    LEFT_ANKLE = 27
    RIGHT_HIP = 24
    RIGHT_KNEE = 26
    RIGHT_ANKLE = 28
    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12

    def __init__(self):
        super().__init__()
        self._reset_depth()

    def reset(self):
        self.reps = 0
        self.stage = None
        self._reset_depth()

    def _reset_depth(self):
        self._lowest_angle = 180
        self._shallow_frames_left = 0
        self._depth_status = "N/A"

    def _update_depth(self, knee_angle):
        if knee_angle < self.UP_THRESHOLD:
            self._lowest_angle = min(self._lowest_angle, knee_angle)
            reached_depth = self._lowest_angle < self.DOWN_THRESHOLD
            self._shallow_frames_left = 0
            self._depth_status = "GOOD DEPTH" if reached_depth else "DESCENDING"
            return

        # Standing again: judge the squat by its lowest point.
        if self.DOWN_THRESHOLD <= self._lowest_angle < self.ATTEMPT_THRESHOLD:
            self._shallow_frames_left = self.SHALLOW_HOLD_FRAMES

        self._lowest_angle = 180

        if self._shallow_frames_left > 0:
            self._shallow_frames_left -= 1
            self._depth_status = "TOO HIGH"
        else:
            self._depth_status = "STANDING"

    def process(self, landmarks):
        left_knee_angle = self.calculate_angle(
            self.get_point(landmarks, self.LEFT_HIP),
            self.get_point(landmarks, self.LEFT_KNEE),
            self.get_point(landmarks, self.LEFT_ANKLE)
        )

        right_knee_angle = self.calculate_angle(
            self.get_point(landmarks, self.RIGHT_HIP),
            self.get_point(landmarks, self.RIGHT_KNEE),
            self.get_point(landmarks, self.RIGHT_ANKLE)
        )

        left_vis = landmarks[self.LEFT_KNEE].visibility
        right_vis = landmarks[self.RIGHT_KNEE].visibility

        if left_vis >= right_vis:
            knee_angle = left_knee_angle
            hip_idx, knee_idx, ankle_idx, shoulder_idx = self.LEFT_HIP, self.LEFT_KNEE, self.LEFT_ANKLE, self.LEFT_SHOULDER
        else:
            knee_angle = right_knee_angle
            hip_idx, knee_idx, ankle_idx, shoulder_idx = self.RIGHT_HIP, self.RIGHT_KNEE, self.RIGHT_ANKLE, self.RIGHT_SHOULDER

        back_angle = self.calculate_angle(
            self.get_point(landmarks, shoulder_idx),
            self.get_point(landmarks, hip_idx),
            self.get_point(landmarks, knee_idx)
        )

        key_landmark_visible = landmarks[hip_idx].visibility >= self.MIN_VISIBILITY and landmarks[knee_idx].visibility >= self.MIN_VISIBILITY and landmarks[ankle_idx].visibility >= self.MIN_VISIBILITY

        if key_landmark_visible:
            self._update_depth(knee_angle)

            if knee_angle < self.DOWN_THRESHOLD:
                self.stage = "down"

            if knee_angle >= self.UP_THRESHOLD and self.stage == "down":
                self.stage = "up"
                self.reps += 1

        return {
            "reps": self.reps,
            "knee_angle": int(knee_angle),
            "back_angle": int(back_angle),
            "depth_status": self._depth_status
        }
    