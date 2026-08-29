import math
import random
import pygame

class Particle:
    def __init__(self, x, y, p_type, target_pos=None, text_symbol=None):
        self.x = x
        self.y = y
        self.p_type = p_type  # 'COIN', 'STAR', 'CONFETTI', 'FIREWORK', 'EMOJI'
        self.target_pos = target_pos
        self.text_symbol = text_symbol or "🌟"
        self.age = 0
        self.max_age = random.randint(45, 90)
        
        # Velocity and rotation
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(3, 10)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - random.uniform(2, 6) # Upward pop
        
        self.size = random.uniform(14, 28)
        self.rotation = random.uniform(-20, 20)
        self.rot_speed = random.uniform(-4, 4)
        
        # Colors
        confetti_colors = [
            (255, 215, 0), (255, 60, 120), (0, 230, 255),
            (50, 255, 120), (200, 100, 255), (255, 150, 0)
        ]
        self.color = random.choice(confetti_colors) if p_type == 'CONFETTI' else (255, 215, 0)

    def update(self):
        self.age += 1
        self.rotation += self.rot_speed
        
        if self.p_type in ['COIN', 'STAR'] and self.target_pos:
            tx, ty = self.target_pos
            dx = tx - self.x
            dy = ty - self.y
            dist = math.hypot(dx, dy)
            if dist > 5:
                pull = 0.15 + (self.age / self.max_age) * 0.35
                self.vx += (dx / dist) * pull
                self.vy += (dy / dist) * pull
            
            self.vx *= 0.94
            self.vy *= 0.94
            self.x += self.vx
            self.y += self.vy

        elif self.p_type == 'EMOJI':
            self.vy -= 0.1  # Float upward
            self.vx *= 0.95
            self.x += self.vx
            self.y += self.vy

        elif self.p_type == 'CONFETTI':
            self.vy += 0.15 # Fall down
            self.vx += math.sin(self.age * 0.1) * 0.5
            self.x += self.vx
            self.y += self.vy

        elif self.p_type == 'FIREWORK':
            self.vx *= 0.92
            self.vy *= 0.92
            self.x += self.vx
            self.y += self.vy

    def draw(self, surface, font_emoji=None):
        alpha = max(0, 255 - int((self.age / self.max_age) * 255))
        
        if self.p_type == 'EMOJI' and font_emoji:
            try:
                txt_surf = font_emoji.render(self.text_symbol, True, (255, 255, 255))
                txt_surf.set_alpha(alpha)
                # Scale pulse effect
                scale = 1.0 + 0.3 * math.sin((self.age / self.max_age) * math.pi)
                sw = max(10, int(txt_surf.get_width() * scale))
                sh = max(10, int(txt_surf.get_height() * scale))
                scaled = pygame.transform.smoothscale(txt_surf, (sw, sh))
                surface.blit(scaled, scaled.get_rect(center=(int(self.x), int(self.y))))
            except Exception:
                pass

        elif self.p_type == 'COIN':
            width_scale = abs(math.cos(self.rotation * 0.05))
            coin_w = max(4, int(self.size * width_scale))
            coin_h = int(self.size)
            
            coin_surf = pygame.Surface((coin_w, coin_h), pygame.SRCALPHA)
            pygame.draw.ellipse(coin_surf, (255, 215, 0), (0, 0, coin_w, coin_h))
            pygame.draw.ellipse(coin_surf, (255, 245, 180), (2, 2, max(1, coin_w - 4), max(1, coin_h - 4)))
            surface.blit(coin_surf, (int(self.x - coin_w/2), int(self.y - coin_h/2)))
            
        elif self.p_type == 'STAR':
            star_surf = pygame.Surface((int(self.size*2), int(self.size*2)), pygame.SRCALPHA)
            points = []
            for i in range(10):
                r = self.size if i % 2 == 0 else self.size / 2.2
                a = math.radians(self.rotation + i * 36)
                points.append((self.size + math.cos(a)*r, self.size + math.sin(a)*r))
            pygame.draw.polygon(star_surf, (255, 230, 80), points)
            pygame.draw.polygon(star_surf, (255, 255, 255), points, width=1)
            surface.blit(star_surf, (int(self.x - self.size), int(self.y - self.size)))
            
        elif self.p_type == 'CONFETTI':
            cw = int(self.size * 0.8)
            ch = int(self.size * 0.4)
            conf_surf = pygame.Surface((cw, ch), pygame.SRCALPHA)
            conf_surf.fill(self.color)
            rotated = pygame.transform.rotate(conf_surf, self.rotation)
            surface.blit(rotated, rotated.get_rect(center=(int(self.x), int(self.y))))
            
        elif self.p_type == 'FIREWORK':
            fw_surf = pygame.Surface((int(self.size*2), int(self.size*2)), pygame.SRCALPHA)
            pygame.draw.circle(fw_surf, (*self.color, alpha), (int(self.size), int(self.size)), int(self.size/2))
            surface.blit(fw_surf, (int(self.x - self.size), int(self.y - self.size)))

class ParticleSystem:
    def __init__(self):
        self.particles = []
        self.floating_texts = []

    def spawn_emoji_burst(self, x, y, emojis):
        """Spawns popping animated emojis at (x, y)."""
        for _ in range(12):
            symbol = random.choice(emojis)
            p = Particle(x + random.randint(-30, 30), y + random.randint(-20, 20), 'EMOJI', text_symbol=symbol)
            self.particles.append(p)

    def spawn_round_reward(self, start_pos, target_pos, winner_is_user, winner_name):
        """Spawns 15 coins, 10 stars, and popping happy/sad emojis."""
        sx, sy = start_pos
        for _ in range(15):
            self.particles.append(Particle(sx, sy, 'COIN', target_pos))
        for _ in range(10):
            self.particles.append(Particle(sx, sy, 'STAR', target_pos))
            
        if winner_is_user:
            happy_emojis = ["🥳", "🤩", "🎉", "🌟", "💖", "🏆", "😍", "✨"]
            self.spawn_emoji_burst(target_pos[0], target_pos[1] + 40, happy_emojis)
            # Floating text
            self.floating_texts.append({
                'text': f'🌟 {winner_name.upper()} WINS! +1 POINT!',
                'x': sx, 'y': sy - 40,
                'age': 0, 'max_age': 70,
                'color': (255, 60, 140)
            })
        else:
            robot_emojis = ["🤖", "⚡", "🦾", "⚡", "🌟"]
            self.spawn_emoji_burst(start_pos[0], start_pos[1], robot_emojis)
            self.floating_texts.append({
                'text': '🤖 ROBOT WINS! +1 POINT!',
                'x': sx, 'y': sy - 40,
                'age': 0, 'max_age': 70,
                'color': (0, 230, 255)
            })

    def spawn_robot_sad_emojis(self, robot_cx, robot_cy):
        """Spawns sad glitch emojis over Robot when it loses."""
        sad_emojis = ["🥺", "😭", "💔", "🤖💥", "⚡", "🌀"]
        self.spawn_emoji_burst(robot_cx, robot_cy, sad_emojis)

    def spawn_victory_celebration(self, screen_w, screen_h):
        """Spawns grand confetti shower and fireworks for match champion."""
        for _ in range(90):
            rx = random.randint(50, screen_w - 50)
            ry = random.randint(-100, 0)
            self.particles.append(Particle(rx, ry, 'CONFETTI'))
            
        for _ in range(5):
            fx = random.randint(200, screen_w - 200)
            fy = random.randint(100, screen_h - 200)
            for _ in range(30):
                p = Particle(fx, fy, 'FIREWORK')
                p.color = random.choice([(255, 50, 100), (0, 240, 255), (255, 220, 50), (180, 80, 255)])
                self.particles.append(p)

    def update(self):
        self.particles = [p for p in self.particles if p.age < p.max_age]
        for p in self.particles:
            p.update()
            
        for ft in self.floating_texts:
            ft['age'] += 1
            ft['y'] -= 0.8
        self.floating_texts = [ft for ft in self.floating_texts if ft['age'] < ft['max_age']]

    def draw(self, surface, font_large, font_emoji=None):
        for p in self.particles:
            p.draw(surface, font_emoji)
            
        for ft in self.floating_texts:
            alpha = max(0, 255 - int((ft['age'] / ft['max_age']) * 255))
            txt_surf = font_large.render(ft['text'], True, ft['color'])
            txt_surf.set_alpha(alpha)
            surface.blit(txt_surf, txt_surf.get_rect(center=(int(ft['x']), int(ft['y']))))

    def draw_trophy(self, surface, cx, cy, font_banner):
        """Draws a giant glowing 3D Golden Trophy in center screen."""
        aura = pygame.Surface((300, 300), pygame.SRCALPHA)
        pygame.draw.circle(aura, (255, 215, 0, 40), (150, 150), 140)
        surface.blit(aura, (cx - 150, cy - 150))
        
        base_rect = pygame.Rect(cx - 70, cy + 80, 140, 30)
        pygame.draw.rect(surface, (120, 80, 20), base_rect, border_radius=6)
        pygame.draw.rect(surface, (255, 215, 0), base_rect, width=3, border_radius=6)
        
        stem_rect = pygame.Rect(cx - 20, cy + 40, 40, 45)
        pygame.draw.rect(surface, (218, 165, 32), stem_rect, border_radius=4)
        
        cup_points = [
            (cx - 75, cy - 70), (cx + 75, cy - 70),
            (cx + 50, cy + 40), (cx - 50, cy + 40)
        ]
        pygame.draw.polygon(surface, (255, 215, 0), cup_points)
        pygame.draw.polygon(surface, (255, 245, 180), [(cx - 65, cy - 60), (cx + 65, cy - 60), (cx + 42, cy + 30), (cx - 42, cy + 30)])
        
        pygame.draw.arc(surface, (255, 215, 0), (cx - 105, cy - 60, 50, 70), 0.5*math.pi, 1.5*math.pi, 8)
        pygame.draw.arc(surface, (255, 215, 0), (cx + 55, cy - 60, 50, 70), -0.5*math.pi, 0.5*math.pi, 8)
        
        star_points = []
        for i in range(10):
            r = 18 if i % 2 == 0 else 8
            a = math.radians(-90 + i * 36)
            star_points.append((cx + math.cos(a)*r, cy - 15 + math.sin(a)*r))
        pygame.draw.polygon(surface, (255, 255, 255), star_points)
        
        txt = font_banner.render("CHAMPION TROPHY 🏆", True, (255, 215, 0))
        txt_bg = font_banner.render("CHAMPION TROPHY 🏆", True, (0, 0, 0))
        surface.blit(txt_bg, txt_bg.get_rect(center=(cx + 2, cy + 132)))
        surface.blit(txt, txt.get_rect(center=(cx, cy + 130)))
