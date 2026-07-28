import pygame
import math
import numpy as np
import threading
import time

class SoundManager:
    """Manages retro chiptune sound synthesis and dynamic background music loops."""
    def __init__(self, ai_settings):
        self.settings = ai_settings
        self.enabled = ai_settings.sound_enabled
        self.sounds = {}
        
        # Initialize pygame mixer
        self.mixer_initialized = False
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            self.mixer_initialized = True
        except Exception as e:
            print(f"Warning: Could not initialize pygame mixer: {e}")
            self.enabled = False

        if self.mixer_initialized:
            self.generate_sounds()
            
        # Music threading control
        self.music_thread = None
        self.music_playing = False
        self.intense_mode = False

    def generate_sound_wave(self, freq_start, freq_end, duration, wave_type='sine'):
        """Generate a pygame Sound object procedurally using numpy arrays."""
        if not self.mixer_initialized:
            return None
        
        sample_rate = 22050
        n_samples = int(duration * sample_rate)
        t = np.linspace(0, duration, n_samples, False)
        
        # Frequency sweep (chirp)
        freq = np.linspace(freq_start, freq_end, n_samples)
        phase = 2 * np.pi * freq * t
        
        if wave_type == 'sine':
            data = np.sin(phase)
        elif wave_type == 'square':
            data = np.sign(np.sin(phase))
        elif wave_type == 'sawtooth':
            data = 2 * (t * freq - np.floor(t * freq + 0.5))
        elif wave_type == 'noise':
            data = np.random.uniform(-1, 1, n_samples)
        else:
            data = np.sin(phase)
            
        # Fade out to prevent popping clicks
        fade = np.linspace(1, 0, n_samples) ** 2
        data = data * fade
        
        # Convert to 16-bit integer array
        sound_array = (data * 32767 * self.settings.sfx_volume).astype(np.int16)
        
        # Make stereo by duplicating channels
        sound_array_stereo = np.column_stack((sound_array, sound_array))
        
        try:
            return pygame.sndarray.make_sound(sound_array_stereo)
        except Exception as e:
            print(f"Error making sound array: {e}")
            return None

    def generate_sounds(self):
        """Pre-generate the retro synth game sound effects."""
        self.sounds['laser'] = self.generate_sound_wave(900, 200, 0.12, 'sine')
        self.sounds['explosion'] = self.generate_sound_wave(400, 50, 0.35, 'noise')
        self.sounds['hit'] = self.generate_sound_wave(250, 80, 0.08, 'square')
        self.sounds['level_up'] = self.generate_sound_wave(300, 900, 0.35, 'sine')
        self.sounds['boss_laser'] = self.generate_sound_wave(100, 1500, 0.8, 'sawtooth')
        self.sounds['achievement'] = self.generate_sound_wave(400, 1200, 0.4, 'sine')
        self.sounds['menu_select'] = self.generate_sound_wave(600, 600, 0.05, 'sine')

    def play(self, sound_name):
        """Play a pre-generated sound effect."""
        if not self.enabled or sound_name not in self.sounds:
            return
        sound = self.sounds[sound_name]
        if sound:
            sound.play()

    def start_music(self):
        """Starts the background procedural chiptune sequencer loop in a separate thread."""
        if not self.mixer_initialized or not self.enabled:
            return
        if self.music_playing:
            return
        
        self.music_playing = True
        self.music_thread = threading.Thread(target=self._music_sequencer, daemon=True)
        self.music_thread.start()

    def stop_music(self):
        """Stops the background music sequencer loop."""
        self.music_playing = False
        if self.music_thread:
            self.music_thread.join(timeout=0.2)

    def set_music_intensity(self, intense):
        """Switches background music mood to intense (e.g. low life or boss battle)."""
        self.intense_mode = intense

    def _music_sequencer(self):
        """Sequences retro synthesizer arpeggios in real-time."""
        # Setup midi-like notes (frequencies)
        scale = [130.81, 146.83, 164.81, 196.00, 220.00, 261.63, 293.66, 329.63] # Pentatonic C
        bass_notes = [65.41, 73.42, 82.41, 98.00] # Bass line
        
        beat = 0
        while self.music_playing:
            tempo = 0.18 if self.intense_mode else 0.28  # Faster beat when intense
            
            # Simple procedural chiptune synth pulse
            if self.intense_mode:
                # Urgent distress sirens / rapid minor arpeggio
                note = scale[beat % 4] * 1.5 if beat % 2 == 0 else scale[(beat + 2) % 4]
                bass = bass_notes[beat % 2] * 1.2
                wave_type = 'sawtooth'
            else:
                # Calm, happy retro exploration theme
                note = scale[beat % len(scale)]
                bass = bass_notes[(beat // 4) % len(bass_notes)]
                wave_type = 'sine'
                
            # Play bass note on downbeat
            if beat % 4 == 0 and self.enabled:
                sound_bass = self.generate_sound_wave(bass, bass, tempo * 0.9, 'square')
                if sound_bass:
                    sound_bass.set_volume(self.settings.music_volume * 0.4)
                    sound_bass.play()
                    
            # Play melody notes
            if beat % 2 != 0 and self.enabled:
                sound_melody = self.generate_sound_wave(note, note, tempo * 0.6, wave_type)
                if sound_melody:
                    sound_melody.set_volume(self.settings.music_volume * 0.3)
                    sound_melody.play()
            
            beat += 1
            time.sleep(tempo)
