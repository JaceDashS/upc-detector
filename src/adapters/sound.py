from pathlib import Path
import pygame

_initialized = False

def _init():
    global _initialized
    if not _initialized:
        pygame.mixer.init()  # 기본 출력 장치
        _initialized = True

def play_audio(path: Path, volume: float = 1.0):
    """
    MP3/WAV 재생 (비동기). volume: 0.0 ~ 1.0
    실패 시 조용히 무시.
    """
    try:
        _init()
        p = Path(path)
        if p.exists():
            # pygame.mixer.Sound는 파일 전체를 메모리에 올립니다.
            snd = pygame.mixer.Sound(str(p))
            snd.set_volume(max(0.0, min(volume, 1.0)))
            snd.play()
    except Exception:
        pass
