import math
import random
import pygame

class AIRobot:
    def __init__(self, bounds_rect):
        """
        bounds_rect: pygame.Rect defining left screen area reserved for ROBOT (Player 1)
        """
        self.rect = bounds_rect
        self.state = "IDLE"  # IDLE, COUNTDOWN, REVEAL, WIN, LOSE, DRAW
        self.choice = None   # "ROCK", "PAPER", "SCISSORS"
        self.last_choice = None
        self.name = "ROBOT"
        self.speech_text = "BEEP BOOP! Ready to play?"
        self.speech_timer = 0
        self.tick = 0
        
        # Ultra Vibrant Neon Color Palette
        self.COLOR_CHASSIS = (20, 32, 55)
        self.COLOR_PLATE = (40, 65, 100)
        self.COLOR_GLOW = (0, 240, 255)       # Electric Cyan
        self.COLOR_GOLD = (255, 215, 0)        # Gold
        self.COLOR_PINK = (255, 60, 140)       # Neon Pink
        self.COLOR_EYE_IDLE = (0, 255, 200)
        self.COLOR_EYE_WIN = (255, 220, 30)
        self.COLOR_EYE_LOSE = (255, 50, 90)

    def pick_choice(self, user_last_gesture=None):
        """
        Fair Competitor AI Engine:
        Picks move independently WITHOUT reading live user camera input.
        Avoids repeating consecutive draw moves to keep rounds fast & exciting!
        """
        choices = ["ROCK", "PAPER", "SCISSORS"]
        
        # If last round was a draw, filter out the tie gesture to ensure decisive gameplay
        if self.state == "DRAW" and self.choice in choices:
            available = [c for c in choices if c != self.choice]
            new_choice = random.SystemRandom().choice(available)
        else:
            new_choice = random.SystemRandom().choice(choices)
            
        self.last_choice = self.choice
        self.choice = new_choice
        return self.choice

    def set_state(self, state, text=None):
        self.state = state
        if text:
            self.speech_text = text
            self.speech_timer = 180

    def update(self):
        self.tick += 1
        if self.speech_timer > 0:
            self.speech_timer -= 1

    def draw_robotic_hand(self, surface, cx, cy, posture):
        """Renders explicit metallic mechanical hand posture for ROBOT."""
        hand_surf = pygame.Surface((190, 190), pygame.SRCALPHA)
        hcx, hcy = 95, 95
        
        # Metallic Palm Base
        pygame.draw.ellipse(hand_surf, (35, 55, 85), (hcx - 38, hcy - 22, 76, 70))
        pygame.draw.ellipse(hand_surf, (0, 240, 255), (hcx - 38, hcy - 22, 76, 70), width=3)
        pygame.draw.circle(hand_surf, (255, 215, 0), (hcx, hcy + 12), 11) # Core reactor LED

        if posture == "ROCK":
            for i, offset in enumerate([-26, -9, 9, 26]):
                pygame.draw.rect(hand_surf, (70, 95, 135), (hcx + offset - 6, hcy - 40, 13, 24), border_radius=6)
                pygame.draw.rect(hand_surf, (0, 240, 255), (hcx + offset - 6, hcy - 40, 13, 24), width=2, border_radius=6)
            pygame.draw.rect(hand_surf, (255, 215, 0), (hcx - 34, hcy - 19, 26, 15), border_radius=4)

        elif posture == "PAPER":
            finger_x = [-32, -13, 6, 25, 40]
            finger_h = [42, 58, 62, 54, 40]
            for fx, fh in zip(finger_x, finger_h):
                pygame.draw.rect(hand_surf, (70, 95, 135), (hcx + fx - 5, hcy - fh, 11, fh), border_radius=6)
                pygame.draw.rect(hand_surf, (0, 240, 255), (hcx + fx - 5, hcy - fh, 11, fh), width=2, border_radius=6)
                pygame.draw.circle(hand_surf, (255, 255, 255), (hcx + fx, hcy - fh + 6), 3)

        elif posture == "SCISSORS":
            pygame.draw.rect(hand_surf, (70, 95, 135), (hcx - 19, hcy - 68, 13, 58), border_radius=6)
            pygame.draw.rect(hand_surf, (0, 240, 255), (hcx - 19, hcy - 68, 13, 58), width=2, border_radius=6)
            pygame.draw.rect(hand_surf, (70, 95, 135), (hcx + 3, hcy - 68, 13, 58), border_radius=6)
            pygame.draw.rect(hand_surf, (0, 240, 255), (hcx + 3, hcy - 68, 13, 58), width=2, border_radius=6)
            pygame.draw.rect(hand_surf, (45, 65, 95), (hcx + 20, hcy - 24, 11, 17), border_radius=4)
            pygame.draw.rect(hand_surf, (45, 65, 95), (hcx + 32, hcy - 22, 10, 15), border_radius=4)

        surface.blit(hand_surf, (cx - 95, cy - 95))

    def draw(self, surface, font_small, font_medium):
        """Renders vibrant animated ROBOT character, eyes, torso, arms, and speech bubbles."""
        self.update()
        
        cx = self.rect.centerx
        cy = self.rect.centery - 20
        bob_y = cy + math.sin(self.tick * 0.06) * 10
        
        # Glowing Backdrop Aura
        aura_surface = pygame.Surface((340, 340), pygame.SRCALPHA)
        glow_color = (0, 240, 255, 40) if self.state != "WIN" else (255, 215, 0, 50)
        if self.state == "LOSE":
            glow_color = (255, 50, 90, 40)
        pygame.draw.circle(aura_surface, glow_color, (170, 170), 160)
        surface.blit(aura_surface, (cx - 170, bob_y - 150))

        # --- 1. Robot Body & Shoulders ---
        shoulder_rect = pygame.Rect(cx - 115, bob_y + 80, 230, 125)
        pygame.draw.rect(surface, self.COLOR_CHASSIS, shoulder_rect, border_radius=25)
        pygame.draw.rect(surface, self.COLOR_PLATE, shoulder_rect.inflate(-16, -16), border_radius=20)
        pygame.draw.rect(surface, self.COLOR_GLOW, shoulder_rect, width=3, border_radius=25)

        # Core Reactor LED on chest
        reactor_r = 24 + math.sin(self.tick * 0.1) * 4
        pygame.draw.circle(surface, (10, 20, 35), (cx, int(bob_y + 130)), 30)
        pygame.draw.circle(surface, self.COLOR_GLOW, (cx, int(bob_y + 130)), int(reactor_r))
        pygame.draw.circle(surface, (255, 255, 255), (cx, int(bob_y + 130)), 11)

        # --- 2. Robot Mechanical Arms ---
        pygame.draw.line(surface, self.COLOR_GLOW, (cx - 110, bob_y + 90), (cx - 150, bob_y + 150), 12)
        pygame.draw.circle(surface, (255, 215, 0), (cx - 150, bob_y + 150), 12)
        
        arm_end_x = cx + 155 if self.choice and self.state in ["REVEAL", "WIN", "LOSE", "DRAW"] else cx + 140
        arm_end_y = bob_y + 110 if self.choice and self.state in ["REVEAL", "WIN", "LOSE", "DRAW"] else bob_y + 150
        pygame.draw.line(surface, self.COLOR_GLOW, (cx + 110, bob_y + 90), (arm_end_x, arm_end_y), 12)

        # --- 3. Robot Neck ---
        neck_rect = pygame.Rect(cx - 32, bob_y + 55, 64, 35)
        pygame.draw.rect(surface, (20, 30, 45), neck_rect, border_radius=5)

        # --- 4. Robot Head & Visor ---
        head_rect = pygame.Rect(cx - 100, bob_y - 95, 200, 155)
        pygame.draw.rect(surface, self.COLOR_CHASSIS, head_rect, border_radius=30)
        pygame.draw.rect(surface, self.COLOR_PLATE, head_rect.inflate(-14, -14), border_radius=24)
        pygame.draw.rect(surface, self.COLOR_GLOW, head_rect, width=4, border_radius=30)

        # Antenna
        ant_x = cx
        ant_y = bob_y - 95
        pygame.draw.line(surface, self.COLOR_GLOW, (ant_x, ant_y), (ant_x, ant_y - 32), 4)
        orb_glow = 13 + math.sin(self.tick * 0.15) * 4
        pygame.draw.circle(surface, (255, 215, 0), (ant_x, ant_y - 37), int(orb_glow))
        pygame.draw.circle(surface, (255, 255, 255), (ant_x, ant_y - 37), 5)

        # Visor Glass
        visor_rect = pygame.Rect(cx - 80, bob_y - 70, 160, 100)
        pygame.draw.rect(surface, (10, 15, 28), visor_rect, border_radius=22)
        pygame.draw.rect(surface, (0, 200, 240), visor_rect, width=2, border_radius=22)

        # --- 5. Animated Robot Eyes ---
        eye_y = bob_y - 25
        left_eye_x = cx - 38
        right_eye_x = cx + 38

        if self.state == "WIN":
            for ex in [left_eye_x, right_eye_x]:
                pygame.draw.circle(surface, self.COLOR_EYE_WIN, (ex, int(eye_y)), 17)
                pygame.draw.circle(surface, (255, 255, 255), (ex, int(eye_y)), 7)
        elif self.state == "LOSE":
            for ex in [left_eye_x, right_eye_x]:
                pygame.draw.line(surface, self.COLOR_EYE_LOSE, (ex - 12, eye_y - 12), (ex + 12, eye_y + 12), 4)
                pygame.draw.line(surface, self.COLOR_EYE_LOSE, (ex + 12, eye_y - 12), (ex - 12, eye_y + 12), 4)
        elif self.state == "COUNTDOWN":
            scan_x = cx - 45 + (math.sin(self.tick * 0.2) + 1) * 45
            pygame.draw.line(surface, (0, 255, 255), (cx - 65, eye_y), (cx + 65, eye_y), 3)
            pygame.draw.circle(surface, (255, 255, 255), (int(scan_x), int(eye_y)), 8)
        else:
            is_blinking = (self.tick % 120) > 112
            eye_h = 4 if is_blinking else 24
            pygame.draw.ellipse(surface, self.COLOR_EYE_IDLE, (left_eye_x - 15, eye_y - eye_h//2, 30, eye_h))
            pygame.draw.ellipse(surface, self.COLOR_EYE_IDLE, (right_eye_x - 15, eye_y - eye_h//2, 30, eye_h))
            if not is_blinking:
                pygame.draw.circle(surface, (255, 255, 255), (left_eye_x - 4, int(eye_y - 4)), 5)
                pygame.draw.circle(surface, (255, 255, 255), (right_eye_x - 4, int(eye_y - 4)), 5)

        # --- 6. Robot Digital Mouth ---
        mouth_y = bob_y + 16
        if self.state == "WIN":
            pygame.draw.arc(surface, self.COLOR_EYE_WIN, (cx - 26, mouth_y - 10, 52, 26), math.pi, 2 * math.pi, 4)
        elif self.state == "LOSE":
            pygame.draw.arc(surface, self.COLOR_EYE_LOSE, (cx - 26, mouth_y, 52, 26), 0, math.pi, 4)
        else:
            for i in range(5):
                bar_x = cx - 24 + i * 12
                bar_h = 4 + int(abs(math.sin(self.tick * 0.15 + i)) * 14)
                pygame.draw.rect(surface, self.COLOR_GLOW, (bar_x, mouth_y - bar_h // 2, 6, bar_h), border_radius=2)

        # --- 7. Robotic Hand & Move Card Overlay ---
        if self.choice and self.state in ["REVEAL", "WIN", "LOSE", "DRAW"]:
            self.draw_robotic_hand(surface, cx + 135, bob_y + 165, self.choice)
            
            card_rect = pygame.Rect(cx - 100, bob_y + 180, 200, 65)
            pygame.draw.rect(surface, (20, 28, 48), card_rect, border_radius=15)
            pygame.draw.rect(surface, (0, 240, 255), card_rect, width=3, border_radius=15)
            
            icon_map = {"ROCK": "🪨 ✊ ROBOT: ROCK", "PAPER": "📄 ✋ ROBOT: PAPER", "SCISSORS": "✂️ ✌️ ROBOT: SCISSORS"}
            txt = font_small.render(icon_map.get(self.choice, self.choice), True, (255, 255, 255))
            surface.blit(txt, txt.get_rect(center=card_rect.center))

        # --- 8. Speech Bubble ---
        if self.speech_text and self.speech_timer > 0:
            bubble_rect = pygame.Rect(cx - 145, bob_y - 170, 290, 58)
            pygame.draw.rect(surface, (255, 255, 255), bubble_rect, border_radius=15)
            pygame.draw.rect(surface, (0, 220, 255), bubble_rect, width=3, border_radius=15)
            
            pygame.draw.polygon(surface, (255, 255, 255), [(cx - 15, bob_y - 112), (cx + 15, bob_y - 112), (cx, bob_y - 96)])
            
            msg = font_small.render(self.speech_text, True, (20, 30, 50))
            surface.blit(msg, msg.get_rect(center=bubble_rect.center))
