from pathlib import Path

APP_NAME = "UPC Detector"

# 데이터/에셋 경로
ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
ASSETS_DIR = ROOT_DIR / "assets"
ICON_PATH = ASSETS_DIR / "app.ico"
DATA_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

# STORE_PATH = (unused: no persistence)

# 입력 규칙
MIN_LEN = 4          # 최소 길이
ALLOW_ALNUM = True   # 영숫자 허용

# Detect 모드
DETECT_COOLDOWN_SEC = 1.0

# 사운드(Detect HIT 전용)
ENABLE_HIT_SOUND = True
HIT_AUDIO = ASSETS_DIR / "hit.mp3"
HIT_VOLUME = 0.7     # 0.0 ~ 1.0 (기본값)



