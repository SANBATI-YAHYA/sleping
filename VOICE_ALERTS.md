# 🔊 Voice Alert Customization Guide

## Built-in TTS Voices

### Changing Alert Message

Edit `scripts/detect.py` in the `trigger_alert()` method:

```python
def trigger_alert(self):
    """Trigger sleepiness alert with voice notification."""
    current_time = time.time()
    
    if current_time - self.last_alert_time < self.alert_delay:
        return
    
    self.last_alert_time = current_time
    self.stats['alerts_triggered'] += 1
    
    # Change this line:
    alert_text = "Rak fiii9"
    
    logger.warning(f"🚨 ALERT #{self.stats['alerts_triggered']}: {alert_text}")
    self.speak(alert_text)
```

### Alert Message Examples

**Single Word/Short Alerts** (fastest)
```python
alert_text = "Wake up!"          # English
alert_text = "Awake!"            # English
alert_text = "Alert!"            # English
alert_text = "Beep beep!"        # Fun
```

**Arabic Alerts** (your original choice)
```python
alert_text = "استيقظ"            # Wake up
alert_text = "استيقظ الآن"       # Wake up now
alert_text = "انتبه"             # Be careful
alert_text = "راق فيك"           # Rak fiii9 (phonetic)
```

**Multiple Languages**
```python
alert_text = "Wake up!"          # English
alert_text = "Réveille-toi!"     # French
alert_text = "¡Despierta!"       # Spanish
alert_text = "Sobald!"           # German
alert_text = "Svegli!"           # Italian
alert_text = "Проснись!"         # Russian
```

---

## Customizing TTS Engine

### Adjust Voice Properties

Edit `scripts/detect.py` in the `__init__()` method:

```python
# Initialize TTS engine
self.tts_engine = pyttsx3.init()

# SPEECH RATE (50-300 WPM)
# Lower = slower and more deliberate
# Higher = faster
self.tts_engine.setProperty('rate', 150)     # Default: 200
# Examples:
# self.tts_engine.setProperty('rate', 100)   # Very slow
# self.tts_engine.setProperty('rate', 150)   # Slow (recommended for clarity)
# self.tts_engine.setProperty('rate', 200)   # Normal
# self.tts_engine.setProperty('rate', 300)   # Fast

# VOLUME (0.0-1.0)
# 0.0 = silent, 0.5 = half volume, 1.0 = full volume
self.tts_engine.setProperty('volume', 1.0)   # Full volume
# Examples:
# self.tts_engine.setProperty('volume', 0.3) # Quiet
# self.tts_engine.setProperty('volume', 0.7) # Medium
# self.tts_engine.setProperty('volume', 1.0) # Loud (recommended)

# VOICE SELECTION (Windows)
voices = self.tts_engine.getProperty('voices')
# voices[0] = Usually male voice
# voices[1] = Usually female voice

# Use male voice
self.tts_engine.setProperty('voice', voices[0].id)

# Use female voice
self.tts_engine.setProperty('voice', voices[1].id)

# Print available voices
for voice in voices:
    print(f"Voice ID: {voice.id}")
    print(f"Name: {voice.name}")
    print(f"Gender: {voice.gender}")
    print()
```

---

## Advanced TTS Customization

### Create Configuration Class

```python
# Add to scripts/detect.py
from dataclasses import dataclass

@dataclass
class TTSConfig:
    """Text-to-Speech Configuration"""
    alert_text: str = "Rak fiii9"
    rate: int = 150              # Speech rate (50-300)
    volume: float = 1.0          # Volume (0.0-1.0)
    voice_index: int = 0         # Voice index (0=male, 1=female)
    
    def apply(self, engine):
        """Apply configuration to TTS engine"""
        engine.setProperty('rate', self.rate)
        engine.setProperty('volume', self.volume)
        voices = engine.getProperty('voices')
        if self.voice_index < len(voices):
            engine.setProperty('voice', voices[self.voice_index].id)

# Usage
tts_config = TTSConfig(
    alert_text="Rak fiii9",
    rate=150,
    volume=1.0,
    voice_index=0
)
```

---

## Looped/Repeated Alerts

### Play Alert Multiple Times

Edit the `speak()` method in `scripts/detect.py`:

```python
def speak(self, text, repeat=1, delay=0.5):
    """Trigger voice alert in separate thread.
    
    Args:
        text: Alert text
        repeat: Number of times to repeat alert
        delay: Delay between repetitions (seconds)
    """
    if not self.voice_alert:
        return
    
    def speak_async():
        try:
            for i in range(repeat):
                if i > 0:
                    time.sleep(delay)
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
        except Exception as e:
            logger.error(f"TTS Error: {e}")
    
    thread = threading.Thread(target=speak_async, daemon=True)
    thread.start()

# Then in trigger_alert():
# Play alert 3 times with 1 second delay
self.speak(alert_text, repeat=3, delay=1.0)
```

---

## Dynamic Alert Messages

### Change Message Based on Context

```python
def trigger_alert(self):
    """Trigger alert with context-aware message"""
    current_time = time.time()
    
    if current_time - self.last_alert_time < self.alert_delay:
        return
    
    self.last_alert_time = current_time
    self.stats['alerts_triggered'] += 1
    
    # Choose message based on alert count
    alert_count = self.stats['alerts_triggered']
    
    if alert_count == 1:
        alert_text = "Rak fiii9"           # First alert (gentle)
    elif alert_count <= 3:
        alert_text = "استيقظ الآن"         # Wake up now!
    else:
        alert_text = "استيقظ فوراً"        # Wake up immediately!
    
    logger.warning(f"🚨 ALERT #{alert_count}: {alert_text}")
    self.speak(alert_text, repeat=2)  # Repeat twice if critical
```

---

## Text-to-Speech Options

### System Text-to-Speech (pyttsx3 - Default)
- ✅ Works offline
- ✅ No internet required
- ✅ Privacy friendly
- ⚠️ Limited voice quality
- ⚠️ Limited language support

### Google Text-to-Speech (gTTS - Online)
```python
# Install: pip install gtts

from gtts import gTTS
import os

def speak_with_gtts(text, lang='ar'):
    """Use Google TTS (requires internet)"""
    try:
        tts = gTTS(text, lang=lang, slow=True)
        tts.save("alert.mp3")
        os.system("alert.mp3")
    except Exception as e:
        print(f"Error: {e}")
```

### Microsoft Edge TTS (Better quality)
```python
# Install: pip install edge-tts

import asyncio
import edge_tts

async def speak_with_edge(text):
    """Use Microsoft Edge TTS"""
    voice = "ar-SA-LelaNeural"  # Arabic voice
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save("alert.mp3")
    os.system("alert.mp3")

# Call: asyncio.run(speak_with_edge("استيقظ"))
```

---

## Audio File Alerts

### Use Custom Audio File Instead of TTS

```python
import winsound  # Windows
# or import ossaudiodev  # Linux

def play_audio_alert(file_path):
    """Play audio file for alert"""
    try:
        winsound.PlaySound(file_path, winsound.SND_FILENAME)
    except Exception as e:
        logger.error(f"Audio Error: {e}")

# In trigger_alert():
play_audio_alert('alert_sound.wav')
```

**Create a simple beep sound:**
```python
import winsound
# Beep: frequency (Hz), duration (ms)
winsound.Beep(1000, 500)  # 1000 Hz for 500 ms
```

---

## Accessibility Options

### For Deaf/Hard of Hearing Users

```python
def trigger_alert(self):
    """Screen shake effect instead of sound"""
    # This would require GUI window modification
    # For now, use extremely bright visual indicator
    self.flash_count = 10  # Flash screen 10 times
```

### For Blind Users

```python
# Use more verbose alerts
alert_text = "Danger: Asleep detected. Eyes closed. Stay focused. Please wake up immediately."
self.speak(alert_text)
```

---

## Multilingual Support

### Automatic Language Detection

```python
def set_language(self, language_code):
    """Set TTS language
    
    Args:
        language_code: 'en', 'ar', 'fr', 'es', 'de', etc.
    """
    self.language = language_code
    
    language_messages = {
        'en': "Wake up!",
        'ar': "استيقظ",
        'fr': "Réveille-toi!",
        'es': "¡Despierta!",
        'de': "Wach auf!",
        'it': "Svegliati!",
        'pt': "Acorde!",
        'ru': "Проснись!",
        'ja': "起きてください",
        'zh': "醒来",
    }
    
    self.alert_message = language_messages.get(language_code, "Wake up!")
```

---

## Testing Your Setup

### Test TTS Engine

```python
# scripts/test_tts.py
import pyttsx3

def test_tts():
    engine = pyttsx3.init()
    
    # List available voices
    voices = engine.getProperty('voices')
    print(f"Available voices: {len(voices)}")
    for i, voice in enumerate(voices):
        print(f"  {i}: {voice.name}")
    
    # Test speech rate
    print("\nTesting speech rates...")
    for rate in [100, 150, 200, 300]:
        engine.setProperty('rate', rate)
        engine.say(f"Speaking at {rate} words per minute")
        engine.runAndWait()
    
    # Test volume
    print("\nTesting volumes...")
    for volume in [0.3, 0.6, 1.0]:
        engine.setProperty('volume', volume)
        engine.say(f"Sound at {volume * 100:.0f} percent volume")
        engine.runAndWait()
    
    # Test different voices
    print("\nTesting different voices...")
    for i, voice in enumerate(voices):
        engine.setProperty('voice', voice.id)
        engine.say(f"This is voice number {i}")
        engine.runAndWait()

if __name__ == '__main__':
    test_tts()
```

Run with:
```bash
python scripts/test_tts.py
```

---

## Quick Voice Presets

### Add to `scripts/detect.py`:

```python
class VoicePreset:
    GENTLE = {
        'rate': 150,
        'volume': 0.7,
        'text': 'Rak fiii9',
        'repeat': 1
    }
    
    MODERATE = {
        'rate': 200,
        'volume': 1.0,
        'text': 'استيقظ الآن',
        'repeat': 2
    }
    
    URGENT = {
        'rate': 250,
        'volume': 1.0,
        'text': 'استيقظ فوراً',
        'repeat': 3
    }

# Usage
preset = VoicePreset.MODERATE
engine.setProperty('rate', preset['rate'])
engine.setProperty('volume', preset['volume'])
self.speak(preset['text'], repeat=preset['repeat'])
```

---

## Troubleshooting Voice Alerts

### Issue: No Sound Coming Out
1. Check system volume
2. Check speaker connection
3. Test with: `winsound.Beep(1000, 500)`
4. Verify pyttsx3 installation: `python -c "import pyttsx3; engine = pyttsx3.init(); engine.say('test'); engine.runAndWait()"`

### Issue: Sound Too Quiet
```python
self.tts_engine.setProperty('volume', 1.0)  # Maximum volume
```

### Issue: Sound Too Fast/Slow
```python
self.tts_engine.setProperty('rate', 150)    # Adjust between 50-300
```

### Issue: Different Voice Needed
```python
voices = self.tts_engine.getProperty('voices')
# Try different voice index
self.tts_engine.setProperty('voice', voices[1].id)  # Switch to voice 1
```

---

## Performance Tips

- Shorter alert text = faster response
- Use presets for consistent alerts
- Test audio setup before long sessions
- Consider headphones for privacy
- Higher volume = better clarity for alerts

---

**Customize your alerts to fit your needs!**
