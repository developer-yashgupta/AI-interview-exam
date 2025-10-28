from __future__ import annotations

import platform
import sys
import time
from dataclasses import dataclass
import pyttsx3

from .config import (
    WARNINGS_LIMIT,
    WARNING_COOLDOWN_FRAMES,
)


def beep_warning():
    """Cross-platform beep with macOS support via afplay or system bell."""
    if platform.system() == 'Darwin':  # macOS
        try:
            import subprocess
            # Use afplay with system sound
            subprocess.run(['afplay', '/System/Library/Sounds/Basso.aiff'], check=False, timeout=1)
            return
        except Exception:
            pass
    elif platform.system() == 'Windows':
        try:
            import winsound
            winsound.Beep(1000, 250)
            return
        except Exception:
            pass
    # Fallback: ASCII bell (may not work in all terminals)
    sys.stdout.write('\a')
    sys.stdout.flush()
    print("\a")  # Additional attempt


@dataclass
class CheatingState:
    warnings: int = 0
    disqualified: bool = False
    cooldown: int = 0  # frames until next warning allowed


class CheatingMonitor:
    def __init__(self):
        self.state = CheatingState()

    def process(self, phone_found: bool) -> CheatingState:
        """Only phone possession triggers cheating. Eye/head movement is ignored.

        phone_found: True if a phone is detected in frame (placeholder – integrate detector upstream).
        """
        speak('Warning: Phone detected.')
        if self.state.disqualified:
            return self.state

        if self.state.cooldown > 0:
            self.state.cooldown -= 1
        elif phone_found:
            beep_warning()
            self.state.warnings += 1
            self.state.cooldown = WARNING_COOLDOWN_FRAMES
            if self.state.warnings >= WARNINGS_LIMIT:
                self.state.disqualified = True

        return self.state
