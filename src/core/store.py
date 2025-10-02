import threading
from typing import Iterable, List

class InMemoryStore:
    """
    앱이 켜져 있는 동안만 유지되는 메모리 전용 저장소.
    파일 로드/세이브 없음 → 재실행 시 항상 빈 상태.
    """
    def __init__(self):
        self._lock = threading.RLock()
        self._set = set()

    def contains(self, upc: str) -> bool:
        with self._lock:
            return upc in self._set

    def add(self, upc: str) -> bool:
        with self._lock:
            if upc in self._set:
                return False
            self._set.add(upc)
            return True

    def add_many(self, upcs: Iterable[str]) -> int:
        cnt = 0
        with self._lock:
            for u in upcs:
                if u not in self._set:
                    self._set.add(u)
                    cnt += 1
        return cnt

    def all(self) -> List[str]:
        with self._lock:
            return sorted(self._set)
