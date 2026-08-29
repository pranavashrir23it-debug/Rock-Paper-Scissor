import math
import random
import pygame

class ClashAnimator:
    def __init__(self):
        self.tick = 0
        self.sparks = []
        try:
            self.font_emoji = pygame.font.SysFont("segoe ui emoji", 64)
            self.font_text = pygame.font.SysFont("arial", 22, bold=True)
        except Exception:
            self.font_emoji = pygame.font.Font(None, 64)
            self.font_text = pygame.font.Font(None, 22)

    def reset(self):
        self.tick = 0
        self.sparks.clear()

    def update(self):
        self.tick += 1
        self.sparks = [s for s in self.sparks if s['age'] < s['max_age']]
        for s in self.sparks:
            s['age'] += 1
            s['x'] += s['vx']
            s['y'] += s['vy']

    def spawn_sparks(self, cx, cy, count=15):
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 8)
            self.sparks.append({
                'x': cx, 'y': cy,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'age': 0, 'max_age': random.randint(15, 30),
                'color': random.choice([(255, 215, 0), (255, 100, 50), (0, 240, 255), (255, 255, 255)])
            })

    def draw_clash_animation(self, surface, cx, cy, gesture1, gesture2, winner, winner_name):
        """
        Renders live animated clash box with explicit emoji posture graphics:
        - 🪨 ✊ Rock vs ✂️ ✌️ Scissors -> 🪨 ✊ Rock Beats ✂️ ✌️ Scissors
        - ✂️ ✌️ Scissors vs 📄 ✋ Paper -> ✂️ ✌️ Scissors Beats 📄 ✋ Paper
        - 📄 ✋ Paper vs 🪨 ✊ Rock -> 📄 ✋ Paper Beats 🪨 ✊ Rock
        - 🤝 Same Gesture = DRAW
        """
        self.update()
        
        # Background Clash Card
        card_rect = pygame.Rect(cx - 270, cy - 115, 540, 230)
        pygame.draw.rect(surface, (15, 22, 40), card_rect, border_radius=25)
        
        b_color = (0, 230, 255) if winner == 'AI' else ((255, 60, 140) if winner == 'USER' else (255, 215, 0))
        pygame.draw.rect(surface, b_color, card_rect, width=4, border_radius=25)

        # Sparks
        for s in self.sparks:
            alpha = max(0, 255 - int((s['age'] / s['max_age']) * 255))
            sp_surf = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(sp_surf, (*s['color'], alpha), (4, 4), 3)
            surface.blit(sp_surf, (int(s['x']), int(s['y'])))

        # Posture Emojis
        emoji_map = {
            "ROCK": "🪨 ✊",
            "PAPER": "📄 ✋",
            "SCISSORS": "✂️ ✌️"
        }
        
        em1 = emoji_map.get(gesture1, "✊") # ROBOT
        em2 = emoji_map.get(gesture2, "✊") # USER

        # Left Move Emoji (ROBOT)
        e1_surf = self.font_emoji.render(em1, True, (255, 255, 255))
        surface.blit(e1_surf, e1_surf.get_rect(center=(cx - 150, cy - 30)))
        
        # Center VS
        vs_surf = self.font_text.render("VS", True, (255, 215, 0))
        surface.blit(vs_surf, vs_surf.get_rect(center=(cx, cy - 30)))

        # Right Move Emoji (USER)
        e2_surf = self.font_emoji.render(em2, True, (255, 255, 255))
        surface.blit(e2_surf, e2_surf.get_rect(center=(cx + 150, cy - 30)))

        # Action Rules Announcement Text with Emojis
        g_pair = set([gesture1, gesture2])
        if g_pair == set(["ROCK", "SCISSORS"]):
            action_desc = "🪨 ✊ Rock crushes ✂️ ✌️ Scissors!"
            if self.tick % 4 == 0: self.spawn_sparks(cx, cy - 30, 3)
        elif g_pair == set(["SCISSORS", "PAPER"]):
            action_desc = "✂️ ✌️ Scissors cuts 📄 ✋ Paper!"
            if self.tick % 4 == 0: self.spawn_sparks(cx, cy - 30, 3)
        elif g_pair == set(["PAPER", "ROCK"]):
            action_desc = "📄 ✋ Paper covers 🪨 ✊ Rock!"
            if self.tick % 4 == 0: self.spawn_sparks(cx, cy - 30, 3)
        else:
            action_desc = "🤝 Same Gesture = DRAW!"

        txt_act = self.font_text.render(action_desc, True, (255, 215, 0))
        surface.blit(txt_act, txt_act.get_rect(center=(cx, cy + 50)))

        return action_desc
