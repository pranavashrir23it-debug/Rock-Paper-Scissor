import os
import wave
import struct
import math
import pygame
import numpy as np

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

def generate_wav(filepath, duration_sec, sample_rate, wave_func):
    """Utility to write audio sample arrays to a 16-bit mono WAV file."""
    num_samples = int(sample_rate * duration_sec)
    with wave.open(filepath, 'w') as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        
        frames = bytearray()
        for i in range(num_samples):
            t = i / sample_rate
            sample = wave_func(t, i, num_samples)
            # Clip sample to [-1.0, 1.0]
            sample = max(-1.0, min(1.0, sample))
            int_sample = int(sample * 32767)
            frames.extend(struct.pack('<h', int_sample))
        wav_file.writeframes(frames)

def create_all_sounds():
    """Generates procedural audio WAV assets for mild BGM and sound effects."""
    os.makedirs(ASSETS_DIR, exist_ok=True)
    sample_rate = 44100

    # 1. Mild Lo-Fi Synth BGM (8-second loopable audio)
    bgm_path = os.path.join(ASSETS_DIR, "bgm.wav")
    if not os.path.exists(bgm_path):
        def bgm_wave(t, i, total):
            # Gentle chord progression (Cmaj7 -> Am7 -> Fmaj7 -> G7)
            chords = [
                [261.63, 329.63, 392.00, 493.88], # Cmaj7
                [220.00, 261.63, 329.63, 392.00], # Am7
                [174.61, 220.00, 261.63, 329.63], # Fmaj7
                [196.00, 246.94, 293.66, 349.23]  # G7
            ]
            chord_idx = int((t / 2.0) % 4)
            current_chord = chords[chord_idx]
            
            # Smooth synth pad sound
            val = 0.0
            for freq in current_chord:
                val += 0.08 * math.sin(2 * math.pi * freq * t)
                val += 0.04 * math.sin(2 * math.pi * (freq * 0.5) * t) # Sub bass octave
            
            # Subtle rhythmic lofi swell filter
            envelope = 0.7 + 0.3 * math.sin(2 * math.pi * 0.5 * t)
            
            # Mild soft high note melody
            melody_notes = [523.25, 659.25, 783.99, 659.25]
            m_freq = melody_notes[int((t / 1.0) % 4)]
            melody_val = 0.03 * math.sin(2 * math.pi * m_freq * t) * (1 - (t % 1.0))
            
            return (val + melody_val) * envelope

        generate_wav(bgm_path, 8.0, sample_rate, bgm_wave)

    # 2. Click SFX
    click_path = os.path.join(ASSETS_DIR, "click.wav")
    if not os.path.exists(click_path):
        def click_wave(t, i, total):
            freq = 600 - t * 4000
            env = math.exp(-t * 50)
            return 0.3 * math.sin(2 * math.pi * max(100, freq) * t) * env
        generate_wav(click_path, 0.08, sample_rate, click_wave)

    # 3. Countdown Beep SFX
    countdown_path = os.path.join(ASSETS_DIR, "countdown.wav")
    if not os.path.exists(countdown_path):
        def countdown_wave(t, i, total):
            freq = 880 # A5 note
            env = math.exp(-t * 12)
            return 0.35 * math.sin(2 * math.pi * freq * t) * env
        generate_wav(countdown_path, 0.15, sample_rate, countdown_wave)

    # 4. Reveal SFX (Swoosh + Bell)
    reveal_path = os.path.join(ASSETS_DIR, "reveal.wav")
    if not os.path.exists(reveal_path):
        def reveal_wave(t, i, total):
            freq = 300 + t * 1200
            env = math.sin(math.pi * (t / 0.3)) if t <= 0.3 else 0
            bell = 0.3 * math.sin(2 * math.pi * 1046.5 * t) * math.exp(-t * 8)
            return 0.3 * math.sin(2 * math.pi * freq * t) * env + bell
        generate_wav(reveal_path, 0.35, sample_rate, reveal_wave)

    # 5. Coin Pickup SFX (Ding!)
    coin_path = os.path.join(ASSETS_DIR, "coin.wav")
    if not os.path.exists(coin_path):
        def coin_wave(t, i, total):
            freq = 987.77 if t < 0.08 else 1318.51 # B5 -> E6
            env = math.exp(-(t % 0.08) * 20)
            return 0.35 * math.sin(2 * math.pi * freq * t) * env
        generate_wav(coin_path, 0.25, sample_rate, coin_wave)

    # 6. Round Win SFX (Triumphant Arpeggio)
    win_path = os.path.join(ASSETS_DIR, "win.wav")
    if not os.path.exists(win_path):
        def win_wave(t, i, total):
            notes = [523.25, 659.25, 783.99, 1046.50] # C5, E5, G5, C6
            idx = min(3, int(t / 0.1))
            freq = notes[idx]
            env = math.exp(-(t % 0.1) * 15)
            return 0.35 * math.sin(2 * math.pi * freq * t) * env
        generate_wav(win_path, 0.45, sample_rate, win_wave)

    # 7. Final Victory Fanfare SFX
    victory_path = os.path.join(ASSETS_DIR, "victory.wav")
    if not os.path.exists(victory_path):
        def victory_wave(t, i, total):
            notes = [523.25, 659.25, 783.99, 1046.50, 1318.51, 1567.98]
            idx = min(len(notes) - 1, int(t / 0.12))
            freq = notes[idx]
            env = math.exp(-(t % 0.12) * 10)
            chime = 0.1 * math.sin(2 * math.pi * freq * 2 * t)
            return 0.4 * (math.sin(2 * math.pi * freq * t) + chime) * env
        generate_wav(victory_path, 0.8, sample_rate, victory_wave)

    # 8. Lose SFX
    lose_path = os.path.join(ASSETS_DIR, "lose.wav")
    if not os.path.exists(lose_path):
        def lose_wave(t, i, total):
            notes = [440.00, 415.30, 392.00, 349.23] # Descending tones
            idx = min(3, int(t / 0.12))
            freq = notes[idx]
            env = math.exp(-(t % 0.12) * 10)
            return 0.35 * math.sin(2 * math.pi * freq * t) * env
        generate_wav(lose_path, 0.5, sample_rate, lose_wave)

    # 9. Draw SFX
    draw_path = os.path.join(ASSETS_DIR, "draw.wav")
    if not os.path.exists(draw_path):
        def draw_wave(t, i, total):
            freq = 440.0 if t < 0.15 else 440.0
            env = math.exp(-t * 8)
            return 0.3 * math.sin(2 * math.pi * freq * t) * env
        generate_wav(draw_path, 0.3, sample_rate, draw_wave)

class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.audio_enabled = False
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self.audio_enabled = True
        except Exception as e:
            print(f"[SoundManager] Mixer initialization note: {e}")

        if self.audio_enabled:
            create_all_sounds()
            sound_files = ["click", "countdown", "reveal", "coin", "win", "victory", "lose", "draw"]
            for sname in sound_files:
                path = os.path.join(ASSETS_DIR, f"{sname}.wav")
                if os.path.exists(path):
                    try:
                        self.sounds[sname] = pygame.mixer.Sound(path)
                        self.sounds[sname].set_volume(0.6)
                    except Exception as e:
                        print(f"[SoundManager] Could not load {sname}: {e}")

    def play_bgm(self):
        """Starts mild background music on continuous loop."""
        if not self.audio_enabled:
            return
        bgm_path = os.path.join(ASSETS_DIR, "bgm.wav")
        if os.path.exists(bgm_path):
            try:
                if not pygame.mixer.music.get_busy():
                    pygame.mixer.music.load(bgm_path)
                    pygame.mixer.music.set_volume(0.25) # Mild continuous BGM
                    pygame.mixer.music.play(-1)
            except Exception as e:
                print(f"[SoundManager] BGM error: {e}")

    def play_sfx(self, sfx_name):
        """Plays a sound effect by name."""
        if not self.audio_enabled:
            return
        if sfx_name in self.sounds:
            try:
                self.sounds[sfx_name].play()
            except Exception as e:
                print(f"[SoundManager] Error playing {sfx_name}: {e}")
