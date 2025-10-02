class Detector:
    def __init__(self, store):
        # store는 contains(upc: str) -> bool 메서드를 가진 객체
        self.store = store

    def is_hit(self, upc: str) -> bool:
        return self.store.contains(upc)
