import pygame
import math

class PostureGraphics:
    def __init__(self):
        try:
            self.font_emoji_large = pygame.font.SysFont("segoe ui emoji", 72)
            self.font_emoji_medium = pygame.font.SysFont("segoe ui emoji", 44)
            self.font_emoji_small = pygame.font.SysFont("segoe ui emoji", 28)
        except Exception:
            self.font_emoji_large = pygame.font.Font(None, 72)
            self.font_emoji_medium = pygame.font.Font(None, 44)
            self.font_emoji_small = pygame.font.Font(None, 28)

    def draw_posture_card(self, surface, x, y, width, height, posture, label_title, border_color):
        """
        Renders a vibrant card with prominent Emoji Posture Icons:
        - 🪨 ✊ ROCK
        - 📄 ✋ PAPER
        - ✂️ ✌️ SCISSORS
        """
        card_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, (20, 28, 48), card_rect, border_radius=20)
        pygame.draw.rect(surface, border_color, card_rect, width=3, border_radius=20)

        # Posture Emoji Mapping
        emoji_map = {
            "ROCK": "🪨 ✊",
            "PAPER": "📄 ✋",
            "SCISSORS": "✂️ ✌️",
            "NONE": "🖐️"
        }
        text_map = {
            "ROCK": "ROCK (Fist)",
            "PAPER": "PAPER (5 Open)",
            "SCISSORS": "SCISSORS (2 Fingers)",
            "NONE": "SHOW HAND"
        }

        em_str = emoji_map.get(posture, "🖐️")
        txt_str = text_map.get(posture, "SHOW HAND")

        # Title Label (e.g. ROBOT or PRANAVA)
        try:
            title_font = pygame.font.SysFont("arial", 20, bold=True)
            txt_t = title_font.render(label_title, True, (255, 215, 0))
            surface.blit(txt_t, (x + 15, y + 12))
        except Exception:
            pass

        # Big Emoji Graphic
        try:
            em_surf = self.font_emoji_medium.render(em_str, True, (255, 255, 255))
            surface.blit(em_surf, em_surf.get_rect(center=(x + width // 2, y + height // 2)))
        except Exception:
            pass

        # Text Descriptor
        try:
            desc_font = pygame.font.SysFont("arial", 16, bold=True)
            txt_d = desc_font.render(txt_str, True, (180, 200, 230))
            surface.blit(txt_d, txt_d.get_rect(center=(x + width // 2, y + height - 18)))
        except Exception:
            pass
