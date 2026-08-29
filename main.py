import os
import sys
import time
import math
import cv2
import pygame
import numpy as np

from sound_manager import SoundManager
from gesture_detector import GestureDetector
from ai_robot import AIRobot
from particle_system import ParticleSystem
from clash_animator import ClashAnimator
from posture_graphics import PostureGraphics

# Screen Dimensions
WIDTH = 1280
HEIGHT = 720
FPS = 60

# Color Tokens
COLOR_BG_LEFT = (15, 23, 42)       # Dark Navy Blue for ROBOT
COLOR_BG_RIGHT = (24, 18, 43)      # Dark Purple for User
COLOR_ACCENT_CYAN = (0, 240, 255)  # Electric Cyan
COLOR_ACCENT_PINK = (255, 60, 140) # Neon Pink
COLOR_GOLD = (255, 215, 0)         # Golden Yellow
COLOR_WHITE = (255, 255, 255)
COLOR_TEXT_DIM = (180, 195, 215)

# Game States
STATE_START = "START"
STATE_COUNTDOWN = "COUNTDOWN"
STATE_EVALUATE = "EVALUATE"
STATE_REWARD = "REWARD"
STATE_ROUND_DELAY = "ROUND_DELAY"
STATE_MATCH_OVER = "MATCH_OVER"

class RockPaperScissorsGame:
    def __init__(self):
        pygame.init()
        pygame.font.init()
        pygame.display.set_caption("AI Rock Paper Scissors Championship 🤖 🪨✊ 📄✋ ✂️✌️")
        
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        
        # Load Fonts
        try:
            self.font_title = pygame.font.SysFont("arial", 46, bold=True)
            self.font_large = pygame.font.SysFont("arial", 34, bold=True)
            self.font_medium = pygame.font.SysFont("arial", 24, bold=True)
            self.font_small = pygame.font.SysFont("arial", 18, bold=True)
            self.font_countdown = pygame.font.SysFont("arial", 110, bold=True)
            self.font_emoji = pygame.font.SysFont("segoe ui emoji", 32)
        except Exception:
            self.font_title = pygame.font.Font(None, 46)
            self.font_large = pygame.font.Font(None, 34)
            self.font_medium = pygame.font.Font(None, 24)
            self.font_small = pygame.font.Font(None, 18)
            self.font_countdown = pygame.font.Font(None, 110)
            self.font_emoji = pygame.font.Font(None, 32)

        # Modules
        self.sound_mgr = SoundManager()
        self.gesture_detector = GestureDetector()
        self.particle_sys = ParticleSystem()
        self.clash_animator = ClashAnimator()
        self.posture_gfx = PostureGraphics()
        
        # Webcam Setup
        self.cap = cv2.VideoCapture(0)
        if self.cap.isOpened():
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        # Left & Right split rects
        self.left_rect = pygame.Rect(0, 0, WIDTH // 2, HEIGHT)
        self.right_rect = pygame.Rect(WIDTH // 2, 0, WIDTH // 2, HEIGHT)
        
        # AI Robot instance
        self.ai_robot = AIRobot(self.left_rect)
        self.ai_name = "ROBOT"

        # User Name Input
        self.player_name = "Pranava"
        self.input_active = True
        
        # Game Logic Variables
        self.state = STATE_START
        self.current_round = 1
        self.max_rounds = 5
        self.score_ai = 0
        self.score_user = 0
        
        self.countdown_val = 5
        self.countdown_start_time = 0
        self.last_beep_digit = 6
        
        self.countdown_gestures_buffer = []
        self.user_gesture = "NONE"
        self.ai_gesture = "NONE"
        self.round_winner = None  # 'AI', 'USER', 'DRAW'
        self.match_winner = None  # 'AI', 'USER', 'TIE'
        self.delay_timer = 0
        
        # Start Continuous Mild BGM
        self.sound_mgr.play_bgm()

    def draw_vibrant_background(self):
        """Renders ultra vibrant neon glassmorphic panels and corner accents."""
        # Left Panel (ROBOT)
        pygame.draw.rect(self.screen, COLOR_BG_LEFT, self.left_rect)
        # Right Panel (USER)
        pygame.draw.rect(self.screen, COLOR_BG_RIGHT, self.right_rect)

        # Cyber Corner Brackets on Camera View (Right Screen)
        rx, ry, rw, rh = WIDTH // 2, 0, WIDTH // 2, HEIGHT
        c_len = 30
        c_thick = 4
        # Top-Left
        pygame.draw.line(self.screen, COLOR_ACCENT_PINK, (rx + 20, ry + 20), (rx + 20 + c_len, ry + 20), c_thick)
        pygame.draw.line(self.screen, COLOR_ACCENT_PINK, (rx + 20, ry + 20), (rx + 20, ry + 20 + c_len), c_thick)
        # Top-Right
        pygame.draw.line(self.screen, COLOR_ACCENT_PINK, (rx + rw - 20, ry + 20), (rx + rw - 20 - c_len, ry + 20), c_thick)
        pygame.draw.line(self.screen, COLOR_ACCENT_PINK, (rx + rw - 20, ry + 20), (rx + rw - 20, ry + 20 + c_len), c_thick)

    def get_webcam_surface(self):
        """Fetches webcam frame, overlays hand tracking landmarks & posture indicator."""
        frame_surface = pygame.Surface((WIDTH // 2, HEIGHT))
        frame_surface.fill((20, 15, 35))
        
        raw_gesture = "NONE"
        hand_landmarks = None

        if self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                raw_gesture, hand_landmarks = self.gesture_detector.detect_gesture(rgb_frame)
                if hand_landmarks:
                    rgb_frame = self.gesture_detector.draw_styled_landmarks(rgb_frame, hand_landmarks)
                
                h, w, c = rgb_frame.shape
                cam_surf = pygame.image.frombuffer(rgb_frame.tobytes(), (w, h), "RGB")
                scaled_cam = pygame.transform.smoothscale(cam_surf, (WIDTH // 2, HEIGHT))
                frame_surface.blit(scaled_cam, (0, 0))

        # Overlay Glassmorphic Tint
        overlay = pygame.Surface((WIDTH // 2, HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (15, 10, 30, 40), overlay.get_rect())
        frame_surface.blit(overlay, (0, 0))

        return frame_surface, raw_gesture

    def evaluate_rps(self, robot_move, user_move):
        """
        EXACT GAME RULES:
        - 🪨 ✊ Rock beats ✂️ ✌️ Scissors
        - ✂️ ✌️ Scissors beats 📄 ✋ Paper
        - 📄 ✋ Paper beats 🪨 ✊ Rock
        - Same gesture = DRAW
        """
        if robot_move == user_move:
            return 'DRAW'

        if robot_move == "ROCK" and user_move == "SCISSORS":
            return 'AI'
        elif robot_move == "SCISSORS" and user_move == "ROCK":
            return 'USER'

        elif robot_move == "SCISSORS" and user_move == "PAPER":
            return 'AI'
        elif robot_move == "PAPER" and user_move == "SCISSORS":
            return 'USER'

        elif robot_move == "PAPER" and user_move == "ROCK":
            return 'AI'
        elif robot_move == "ROCK" and user_move == "PAPER":
            return 'USER'

        return 'DRAW'

    def start_new_round(self):
        if not self.player_name.strip():
            self.player_name = "PLAYER"
        self.state = STATE_COUNTDOWN
        self.countdown_start_time = time.time()
        self.last_beep_digit = 6
        self.countdown_gestures_buffer.clear()
        self.user_gesture = "NONE"
        self.clash_animator.reset()
        self.ai_robot.set_state("COUNTDOWN", f"Scanning {self.player_name.upper()}...")
        self.sound_mgr.play_sfx("click")

    def reset_match(self):
        self.current_round = 1
        self.score_ai = 0
        self.score_user = 0
        self.round_winner = None
        self.match_winner = None
        self.ai_robot.set_state("IDLE", f"Ready for round 1, {self.player_name}!")
        self.state = STATE_START
        self.sound_mgr.play_sfx("click")

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            mouse_pos = pygame.mouse.get_pos()
            mouse_clicked = False

            # Ensure continuous mild BGM is active
            self.sound_mgr.play_bgm()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_clicked = True
                    input_box = pygame.Rect(WIDTH // 2 - 160, HEIGHT // 2 - 50, 320, 55)
                    if input_box.collidepoint(mouse_pos):
                        self.input_active = True
                    else:
                        self.input_active = False

                elif event.type == pygame.KEYDOWN:
                    if self.state == STATE_START and self.input_active:
                        if event.key == pygame.K_RETURN:
                            self.start_new_round()
                        elif event.key == pygame.K_BACKSPACE:
                            self.player_name = self.player_name[:-1]
                        else:
                            if len(self.player_name) < 15 and event.unicode.isprintable():
                                self.player_name += event.unicode
                    else:
                        if event.key == pygame.K_SPACE:
                            if self.state == STATE_START:
                                self.start_new_round()
                            elif self.state == STATE_REWARD:
                                self.advance_round()
                            elif self.state == STATE_MATCH_OVER:
                                self.reset_match()

            # --- Render Base Split-Screen & Background ---
            self.draw_vibrant_background()
            
            webcam_surf, detected_gesture = self.get_webcam_surface()
            self.screen.blit(webcam_surf, self.right_rect.topleft)
            
            if self.state == STATE_COUNTDOWN:
                if detected_gesture != "NONE":
                    self.countdown_gestures_buffer.append(detected_gesture)
                    self.user_gesture = detected_gesture

            self.ai_robot.draw(self.screen, self.font_small, self.font_medium)
            self.draw_headers_and_scores()

            # Vertical Separator & VS Emblem
            pygame.draw.line(self.screen, COLOR_ACCENT_CYAN, (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 4)
            vs_circle_r = 38
            pygame.draw.circle(self.screen, (15, 20, 35), (WIDTH // 2, HEIGHT // 2), vs_circle_r)
            pygame.draw.circle(self.screen, COLOR_GOLD, (WIDTH // 2, HEIGHT // 2), vs_circle_r, width=3)
            vs_txt = self.font_large.render("VS", True, COLOR_GOLD)
            self.screen.blit(vs_txt, vs_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

            # State Machine Logic
            if self.state == STATE_START:
                self.draw_start_screen(mouse_pos, mouse_clicked)

            elif self.state == STATE_COUNTDOWN:
                elapsed = time.time() - self.countdown_start_time
                remaining = max(0, 5.0 - elapsed)
                digit = int(math.ceil(remaining))
                if digit == 0 and elapsed >= 5.0:
                    digit = 0
                
                if digit != self.last_beep_digit and digit in [5, 4, 3, 2, 1]:
                    self.sound_mgr.play_sfx("countdown")
                    self.last_beep_digit = digit

                self.draw_countdown_overlay(digit)

                if remaining <= 0:
                    self.sound_mgr.play_sfx("reveal")
                    self.state = STATE_EVALUATE

            elif self.state == STATE_EVALUATE:
                # Fair Competitor AI engine picks move independently
                self.ai_gesture = self.ai_robot.pick_choice(self.user_gesture)
                
                if self.countdown_gestures_buffer:
                    counts = {}
                    for g in self.countdown_gestures_buffer:
                        counts[g] = counts.get(g, 0) + 1
                    self.user_gesture = max(counts, key=counts.get)
                elif self.user_gesture == "NONE":
                    if self.gesture_detector.last_gesture != "NONE":
                        self.user_gesture = self.gesture_detector.last_gesture
                    else:
                        self.user_gesture = "ROCK"
                    
                self.round_winner = self.evaluate_rps(self.ai_gesture, self.user_gesture)
                
                start_p = (WIDTH // 2, HEIGHT // 2)
                pname = self.player_name.strip() or "PLAYER"

                if self.round_winner == 'AI':
                    self.score_ai += 1
                    target_p = (160, 60)
                    self.ai_robot.set_state("WIN", f"ROBOT WINS ROUND {self.current_round}!")
                    self.particle_sys.spawn_round_reward(start_p, target_p, False, "ROBOT")
                    self.sound_mgr.play_sfx("win")
                elif self.round_winner == 'USER':
                    self.score_user += 1
                    target_p = (WIDTH - 160, 60)
                    self.ai_robot.set_state("LOSE", f"NOOO! {pname.upper()} WINS!")
                    self.particle_sys.spawn_round_reward(start_p, target_p, True, pname)
                    self.particle_sys.spawn_robot_sad_emojis(self.left_rect.centerx, self.left_rect.centery)
                    self.sound_mgr.play_sfx("win")
                else:
                    target_p = (WIDTH // 2, HEIGHT // 2)
                    self.ai_robot.set_state("DRAW", f"ROUND {self.current_round} IS A TIE!")
                    self.sound_mgr.play_sfx("draw")

                self.delay_timer = time.time()
                self.state = STATE_REWARD

            elif self.state == STATE_REWARD:
                self.draw_round_result_overlay(mouse_pos, mouse_clicked)
                if time.time() - self.delay_timer > 6.0:
                    self.advance_round()

            elif self.state == STATE_MATCH_OVER:
                self.draw_match_over_screen(mouse_pos, mouse_clicked)

            # Update & Draw particle animations
            self.particle_sys.update()
            self.particle_sys.draw(self.screen, self.font_large, self.font_emoji)

            pygame.display.flip()

        if self.cap and self.cap.isOpened():
            self.cap.release()
        pygame.quit()
        sys.exit()

    def advance_round(self):
        if self.current_round < self.max_rounds:
            self.current_round += 1
            self.user_gesture = "NONE"
            self.start_new_round()
        else:
            pname = self.player_name.strip() or "PLAYER"
            if self.score_user > self.score_ai:
                self.match_winner = 'USER'
                self.ai_robot.set_state("LOSE", f"TROPHY FOR {pname.upper()}! 🏆")
                self.sound_mgr.play_sfx("victory")
            elif self.score_ai > self.score_user:
                self.match_winner = 'AI'
                self.ai_robot.set_state("WIN", "ROBOT IS THE CHAMPION! BEEP BOOP! 🏆")
                self.sound_mgr.play_sfx("lose")
            else:
                self.match_winner = 'TIE'
                self.ai_robot.set_state("DRAW", "PERFECT TIE CHAMPIONSHIP!")
                self.sound_mgr.play_sfx("draw")

            self.particle_sys.spawn_victory_celebration(WIDTH, HEIGHT)
            self.state = STATE_MATCH_OVER

    def draw_headers_and_scores(self):
        pname = (self.player_name.strip() or "PLAYER").upper()

        # ROBOT Header
        p1_card = pygame.Rect(40, 20, 260, 60)
        pygame.draw.rect(self.screen, (25, 35, 55), p1_card, border_radius=15)
        pygame.draw.rect(self.screen, COLOR_ACCENT_CYAN, p1_card, width=2, border_radius=15)
        
        p1_title = self.font_medium.render("🤖 ROBOT", True, COLOR_ACCENT_CYAN)
        self.screen.blit(p1_title, (55, 26))
        score1_txt = self.font_large.render(f"⭐ {self.score_ai}", True, COLOR_GOLD)
        self.screen.blit(score1_txt, (60, 48))

        # USER Header
        p2_card = pygame.Rect(WIDTH - 300, 20, 260, 60)
        pygame.draw.rect(self.screen, (35, 25, 55), p2_card, border_radius=15)
        pygame.draw.rect(self.screen, COLOR_ACCENT_PINK, p2_card, width=2, border_radius=15)
        
        p2_title = self.font_medium.render(f"👤 {pname[:12]}", True, COLOR_ACCENT_PINK)
        self.screen.blit(p2_title, (WIDTH - 285, 26))
        score2_txt = self.font_large.render(f"⭐ {self.score_user}", True, COLOR_GOLD)
        self.screen.blit(score2_txt, (WIDTH - 280, 48))

        # Center Round Card
        round_card = pygame.Rect(WIDTH // 2 - 90, 20, 180, 45)
        pygame.draw.rect(self.screen, (20, 25, 40), round_card, border_radius=20)
        pygame.draw.rect(self.screen, COLOR_GOLD, round_card, width=2, border_radius=20)
        
        r_txt = self.font_medium.render(f"ROUND {self.current_round} / {self.max_rounds}", True, COLOR_GOLD)
        self.screen.blit(r_txt, r_txt.get_rect(center=round_card.center))

        # User Gesture Indicator with Emojis
        self.posture_gfx.draw_posture_card(
            self.screen, WIDTH - 320, HEIGHT - 105, 290, 85,
            self.user_gesture, f"👤 {pname}'s HAND", COLOR_ACCENT_PINK
        )

    def draw_start_screen(self, mouse_pos, mouse_clicked):
        """Renders Welcome banner, Player Name input box, graphic rules, and PLAY button."""
        banner_rect = pygame.Rect(WIDTH // 2 - 340, HEIGHT // 2 - 230, 680, 110)
        pygame.draw.rect(self.screen, (15, 20, 35), banner_rect, border_radius=20)
        pygame.draw.rect(self.screen, COLOR_GOLD, banner_rect, width=2, border_radius=20)
        
        t1 = self.font_title.render("ROCK PAPER SCISSORS", True, COLOR_GOLD)
        t2 = self.font_small.render("🪨 ✊ ROCK  |  📄 ✋ PAPER  |  ✂️ ✌️ SCISSORS", True, COLOR_WHITE)
        t3 = self.font_small.render("🪨✊ Beats ✂️✌️  |  ✂️✌️ Beats 📄✋  |  📄✋ Beats 🪨✊", True, COLOR_ACCENT_CYAN)
        
        self.screen.blit(t1, t1.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 200)))
        self.screen.blit(t2, t2.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 165)))
        self.screen.blit(t3, t3.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 140)))

        # Name Input Box Container
        lbl_input = self.font_medium.render("ENTER YOUR PLAYER NAME:", True, COLOR_ACCENT_CYAN)
        self.screen.blit(lbl_input, lbl_input.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 80)))

        input_box = pygame.Rect(WIDTH // 2 - 160, HEIGHT // 2 - 50, 320, 55)
        box_border_color = (0, 255, 180) if self.input_active else (80, 100, 140)
        
        pygame.draw.rect(self.screen, (20, 30, 50), input_box, border_radius=15)
        pygame.draw.rect(self.screen, box_border_color, input_box, width=3, border_radius=15)
        
        cursor_str = "|" if (int(time.time() * 2) % 2 == 0 and self.input_active) else ""
        disp_name = self.player_name + cursor_str
        txt_name = self.font_large.render(disp_name, True, COLOR_GOLD)
        self.screen.blit(txt_name, txt_name.get_rect(center=input_box.center))

        # PLAY Button
        btn_w, btn_h = 240, 75
        btn_rect = pygame.Rect(WIDTH // 2 - btn_w // 2, HEIGHT // 2 + 50, btn_w, btn_h)
        
        is_hover = btn_rect.collidepoint(mouse_pos)
        btn_color = (0, 255, 180) if is_hover else COLOR_ACCENT_CYAN
        
        glow_surf = pygame.Surface((btn_w + 20, btn_h + 20), pygame.SRCALPHA)
        pygame.draw.rect(glow_surf, (*btn_color, 60), glow_surf.get_rect(), border_radius=25)
        self.screen.blit(glow_surf, (btn_rect.x - 10, btn_rect.y - 10))

        pygame.draw.rect(self.screen, (15, 25, 45), btn_rect, border_radius=20)
        pygame.draw.rect(self.screen, btn_color, btn_rect, width=4, border_radius=20)
        
        play_txt = self.font_large.render("▶ START GAME", True, btn_color)
        self.screen.blit(play_txt, play_txt.get_rect(center=btn_rect.center))

        if is_hover and mouse_clicked:
            self.start_new_round()

    def draw_countdown_overlay(self, digit):
        """Displays 5, 4, 3, 2, 1 countdown."""
        cd_surf = pygame.Surface((300, 300), pygame.SRCALPHA)
        scale = 1.0 + 0.1 * math.sin(time.time() * 15)
        pygame.draw.circle(cd_surf, (255, 215, 0, 45), (150, 150), int(120 * scale))
        pygame.draw.circle(cd_surf, COLOR_GOLD, (150, 150), 100, width=4)
        
        num_txt = self.font_countdown.render(str(digit), True, COLOR_GOLD)
        cd_surf.blit(num_txt, num_txt.get_rect(center=(150, 150)))
        self.screen.blit(cd_surf, (WIDTH // 2 - 150, HEIGHT // 2 - 150))
        
        lbl = self.font_medium.render("SHOW YOUR HAND POSTURE!", True, COLOR_ACCENT_CYAN)
        self.screen.blit(lbl, lbl.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 130)))

    def draw_round_result_overlay(self, mouse_pos, mouse_clicked):
        """Renders live interactive clash animation with explicit posture emojis."""
        pname = (self.player_name.strip() or "PLAYER").upper()
        
        # Clash Animation & Emojis
        action_desc = self.clash_animator.draw_clash_animation(
            self.screen, WIDTH // 2, HEIGHT // 2 - 20,
            self.ai_gesture, self.user_gesture, self.round_winner, pname
        )

        if self.round_winner == 'USER':
            w_msg = f"🎉 {pname} WINS ROUND {self.current_round}! 🎉"
            w_color = COLOR_ACCENT_PINK
        elif self.round_winner == 'AI':
            w_msg = f"🤖 ROBOT WINS ROUND {self.current_round}! ⚡"
            w_color = COLOR_ACCENT_CYAN
        else:
            w_msg = f"🤝 ROUND {self.current_round} IS A DRAW! 🤝"
            w_color = COLOR_GOLD

        w_txt = self.font_medium.render(w_msg, True, w_color)
        self.screen.blit(w_txt, w_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 120)))

        # Next Round Button
        next_btn = pygame.Rect(WIDTH // 2 - 110, HEIGHT // 2 + 165, 220, 50)
        is_hover = next_btn.collidepoint(mouse_pos)
        n_color = (0, 255, 180) if is_hover else COLOR_GOLD
        
        pygame.draw.rect(self.screen, (20, 30, 50), next_btn, border_radius=15)
        pygame.draw.rect(self.screen, n_color, next_btn, width=3, border_radius=15)
        
        btn_label = "NEXT ROUND ▶" if self.current_round < self.max_rounds else "FINAL RESULTS 🏆"
        nxt_txt = self.font_medium.render(btn_label, True, n_color)
        self.screen.blit(nxt_txt, nxt_txt.get_rect(center=next_btn.center))

        if is_hover and mouse_clicked:
            self.advance_round()

    def draw_match_over_screen(self, mouse_pos, mouse_clicked):
        """Displays 3D Golden Trophy, final match winner fanfare, and PLAY AGAIN button."""
        pname = (self.player_name.strip() or "PLAYER").upper()
        self.particle_sys.draw_trophy(self.screen, WIDTH // 2, HEIGHT // 2 - 40, self.font_large)

        if self.match_winner == 'USER':
            title_str = f"🎉 {pname} WINS THE CHAMPIONSHIP! 🏆"
            title_color = COLOR_GOLD
        elif self.match_winner == 'AI':
            title_str = "🤖 ROBOT WINS THE CHAMPIONSHIP! 🤖"
            title_color = COLOR_ACCENT_CYAN
        else:
            title_str = "🤝 MATCH TIED! GREAT GAME! 🤝"
            title_color = COLOR_WHITE

        t_txt = self.font_title.render(title_str, True, title_color)
        t_bg = self.font_title.render(title_str, True, (0, 0, 0))
        self.screen.blit(t_bg, t_bg.get_rect(center=(WIDTH // 2 + 3, HEIGHT // 2 - 177)))
        self.screen.blit(t_txt, t_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 180)))

        score_str = f"FINAL SCORE — {pname}: {self.score_user}  |  ROBOT: {self.score_ai}"
        s_txt = self.font_medium.render(score_str, True, COLOR_WHITE)
        self.screen.blit(s_txt, s_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 130)))

        btn_w, btn_h = 240, 65
        btn_rect = pygame.Rect(WIDTH // 2 - btn_w // 2, HEIGHT // 2 + 180, btn_w, btn_h)
        
        is_hover = btn_rect.collidepoint(mouse_pos)
        btn_color = (0, 255, 180) if is_hover else COLOR_GOLD
        
        pygame.draw.rect(self.screen, (20, 25, 40), btn_rect, border_radius=18)
        pygame.draw.rect(self.screen, btn_color, btn_rect, width=3, border_radius=18)
        
        pa_txt = self.font_large.render("🔄 PLAY AGAIN", True, btn_color)
        self.screen.blit(pa_txt, pa_txt.get_rect(center=btn_rect.center))

        if is_hover and mouse_clicked:
            self.reset_match()

if __name__ == "__main__":
    game = RockPaperScissorsGame()
    game.run()
