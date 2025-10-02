import re

def normalize_upc(text: str, allow_alnum: bool = True) -> str:
    if text is None:
        return ""
    text = str(text).strip()
    if allow_alnum:
        # 영숫자만 유지, 대문자 통일
        return re.sub(r"[^0-9A-Za-z]", "", text).upper()
    else:
        return re.sub(r"[^0-9]", "", text)
