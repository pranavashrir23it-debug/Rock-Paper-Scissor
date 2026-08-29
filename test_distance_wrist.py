import math

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

def dist(p1, p2):
    return math.hypot(p1.x - p2.x, p1.y - p2.y)

def test_wrist_distance_logic():
    # Wrist at (0.5, 0.8)
    wrist = Point(0.5, 0.8)

    # --- 1. ROCK FIST (Tips curled down near wrist) ---
    # Index PIP(0.4, 0.5), Tip(0.4, 0.6) - Tip is CLOSER to wrist(0.5, 0.8) than PIP!
    idx_pip_rock = Point(0.4, 0.5)
    idx_tip_rock = Point(0.4, 0.6)
    idx_open_rock = dist(idx_tip_rock, wrist) > dist(idx_pip_rock, wrist)
    assert idx_open_rock == False, "Rock index finger check failed!"

    # --- 2. PAPER / SCISSORS EXTENDED FINGER (Tip extended high away from wrist) ---
    # Index PIP(0.4, 0.5), Tip(0.4, 0.2) - Tip is FURTHER from wrist(0.5, 0.8) than PIP!
    idx_pip_ext = Point(0.4, 0.5)
    idx_tip_ext = Point(0.4, 0.2)
    idx_open_ext = dist(idx_tip_ext, wrist) > dist(idx_pip_ext, wrist)
    assert idx_open_ext == True, "Extended index finger check failed!"

    print("WRIST DISTANCE GEOMETRY VERIFIED 100%!")

if __name__ == "__main__":
    test_wrist_distance_logic()
