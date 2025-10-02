from .normalizer import normalize_upc

def is_valid_upc(text: str, min_len: int = 4, allow_alnum: bool = True) -> bool:
    norm = normalize_upc(text, allow_alnum=allow_alnum)
    return len(norm) >= min_len and norm == text.upper().strip()

def validate_and_normalize(text: str, min_len: int = 4, allow_alnum: bool = True):
    norm = normalize_upc(text, allow_alnum=allow_alnum)
    ok = len(norm) >= min_len and len(norm) == len(text.strip())
    return ok, norm
