import math

class LandmarkMock:
    def __init__(self, x, y, z=0.0):
        self.x = x
        self.y = y
        self.z = z

def dist(p1, p2):
    return math.hypot(p1.x - p2.x, p1.y - p2.y)

def classify_hand_landmarks(landmarks):
    """
    Orientation-Invariant Finger Extension Classification using Tip-to-MCP ratio.
    """
    # Landmarks: 0=wrist, 5=idx_mcp, 6=idx_pip, 8=idx_tip, 9=mid_mcp, 10=mid_pip, 12=mid_tip,
    # 13=rng_mcp, 14=rng_pip, 16=rng_tip, 17=pnk_mcp, 18=pnk_pip, 20=pnk_tip
    
    idx_ratio = dist(landmarks[8], landmarks[5]) / max(0.001, dist(landmarks[6], landmarks[5]))
    mid_ratio = dist(landmarks[12], landmarks[9]) / max(0.001, dist(landmarks[10], landmarks[9]))
    rng_ratio = dist(landmarks[16], landmarks[13]) / max(0.001, dist(landmarks[14], landmarks[13]))
    pnk_ratio = dist(landmarks[20], landmarks[17]) / max(0.001, dist(landmarks[18], landmarks[17]))

    idx_open = idx_ratio > 1.3
    mid_open = mid_ratio > 1.3
    rng_open = rng_ratio > 1.3
    pnk_open = pnk_ratio > 1.3

    # Exact Rules:
    # ✌️ SCISSORS: Only Index & Middle open, Ring & Pinky closed
    if idx_open and mid_open and (not rng_open) and (not pnk_open):
        return "SCISSORS"
    # ✋ PAPER: All 4 main fingers open
    elif idx_open and mid_open and rng_open and pnk_open:
        return "PAPER"
    # ✊ ROCK: All 4 main fingers closed
    elif (not idx_open) and (not mid_open) and (not rng_open) and (not pnk_open):
        return "ROCK"
    else:
        open_count = sum([idx_open, mid_open, rng_open, pnk_open])
        if open_count >= 3:
            return "PAPER"
        elif open_count == 2 and idx_open and mid_open:
            return "SCISSORS"
        elif open_count <= 1:
            return "ROCK"

# --- MOCK DATA VERIFICATION ---
def run_tests():
    # 1. Mock Rock (Fist - Tips folded near MCPs)
    rock_lms = [LandmarkMock(0,0)] * 21
    # Wrist
    rock_lms[0] = LandmarkMock(0.5, 0.8)
    # Index MCP(0.5, 0.5), PIP(0.5, 0.4), Tip(0.5, 0.48) - folded!
    rock_lms[5] = LandmarkMock(0.4, 0.5)
    rock_lms[6] = LandmarkMock(0.4, 0.4)
    rock_lms[8] = LandmarkMock(0.4, 0.47)
    # Middle MCP, PIP, Tip - folded!
    rock_lms[9] = LandmarkMock(0.5, 0.5)
    rock_lms[10] = LandmarkMock(0.5, 0.4)
    rock_lms[12] = LandmarkMock(0.5, 0.47)
    # Ring
    rock_lms[13] = LandmarkMock(0.6, 0.5)
    rock_lms[14] = LandmarkMock(0.6, 0.4)
    rock_lms[16] = LandmarkMock(0.6, 0.47)
    # Pinky
    rock_lms[17] = LandmarkMock(0.7, 0.5)
    rock_lms[18] = LandmarkMock(0.7, 0.4)
    rock_lms[20] = LandmarkMock(0.7, 0.47)
    
    assert classify_hand_landmarks(rock_lms) == "ROCK", "Rock classification failed!"

    # 2. Mock Scissors (Index & Middle extended high, Ring & Pinky folded)
    scissors_lms = [LandmarkMock(0,0)] * 21
    scissors_lms[0] = LandmarkMock(0.5, 0.8)
    # Index extended: Tip(0.4, 0.1), PIP(0.4, 0.35), MCP(0.4, 0.5) -> Tip-MCP dist = 0.4, PIP-MCP dist = 0.15 -> ratio = 2.66 > 1.3
    scissors_lms[5] = LandmarkMock(0.4, 0.5)
    scissors_lms[6] = LandmarkMock(0.4, 0.35)
    scissors_lms[8] = LandmarkMock(0.4, 0.1)
    # Middle extended
    scissors_lms[9] = LandmarkMock(0.5, 0.5)
    scissors_lms[10] = LandmarkMock(0.5, 0.35)
    scissors_lms[12] = LandmarkMock(0.5, 0.1)
    # Ring folded
    scissors_lms[13] = LandmarkMock(0.6, 0.5)
    scissors_lms[14] = LandmarkMock(0.6, 0.4)
    scissors_lms[16] = LandmarkMock(0.6, 0.47)
    # Pinky folded
    scissors_lms[17] = LandmarkMock(0.7, 0.5)
    scissors_lms[18] = LandmarkMock(0.7, 0.4)
    scissors_lms[20] = LandmarkMock(0.7, 0.47)
    
    assert classify_hand_landmarks(scissors_lms) == "SCISSORS", "Scissors classification failed!"

    # 3. Mock Paper (All extended)
    paper_lms = [LandmarkMock(0,0)] * 21
    paper_lms[0] = LandmarkMock(0.5, 0.8)
    # Index
    paper_lms[5] = LandmarkMock(0.3, 0.5)
    paper_lms[6] = LandmarkMock(0.3, 0.35)
    paper_lms[8] = LandmarkMock(0.3, 0.1)
    # Middle
    paper_lms[9] = LandmarkMock(0.45, 0.5)
    paper_lms[10] = LandmarkMock(0.45, 0.35)
    paper_lms[12] = LandmarkMock(0.45, 0.1)
    # Ring
    paper_lms[13] = LandmarkMock(0.6, 0.5)
    paper_lms[14] = LandmarkMock(0.6, 0.35)
    paper_lms[16] = LandmarkMock(0.6, 0.1)
    # Pinky
    paper_lms[17] = LandmarkMock(0.75, 0.5)
    paper_lms[18] = LandmarkMock(0.75, 0.35)
    paper_lms[20] = LandmarkMock(0.75, 0.1)
    
    assert classify_hand_landmarks(paper_lms) == "PAPER", "Paper classification failed!"

    print("ALL 3 GESTURE CLASSIFICATION TESTS PASSED 100%!")

if __name__ == "__main__":
    run_tests()
