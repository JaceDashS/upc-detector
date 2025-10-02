from PyQt6.QtCore import Qt, QAbstractTableModel, QModelIndex, QTimer
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton,
    QTableView, QMessageBox, QLabel, QFileDialog, QCheckBox, QSlider
)

from src.config import (
    APP_NAME, MIN_LEN, ALLOW_ALNUM,
    DETECT_COOLDOWN_SEC, ENABLE_HIT_SOUND, HIT_AUDIO, HIT_VOLUME, ICON_PATH
)
from src.core.store import InMemoryStore
from src.core.normalizer import normalize_upc
from src.core.validator import validate_and_normalize
from src.core.detector import Detector
from src.adapters.win_toast import show_toast
from src.adapters.sound import play_audio
from src.adapters.excel_io import import_upcs


class UPCModel(QAbstractTableModel):
    def __init__(self, store: InMemoryStore):
        super().__init__()
        self.store = store
        self.rows = self.store.all()

    def refresh(self):
        self.beginResetModel()
        self.rows = self.store.all()
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()):
        return len(self.rows)

    def columnCount(self, parent=QModelIndex()):
        return 1

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        if role in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole):
            return self.rows[index.row()]
        return None

    def headerData(self, section, orientation, role):
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return "UPC"
        return None


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._base_title = APP_NAME
        self.setWindowTitle(self._base_title)
        self.setWindowIcon(QIcon(str(ICON_PATH)))

        # 메모리 전용 저장소 (앱 재시작 시 항상 빈 상태)
        self.store = InMemoryStore()
        self.detector = Detector(self.store)
        self.last_toast_value = None
        self.cooldown = int(max(0, DETECT_COOLDOWN_SEC) * 1000)
        self.current_volume = HIT_VOLUME  # 0.0 ~ 1.0

        # 변경 사항 추적 (미저장: True)
        self.dirty = False
        self._update_title()

        # 위젯 구성
        root = QWidget(self)
        self.setCentralWidget(root)
        vbox = QVBoxLayout(root)

        # 상단 버튼 바 + Detect 토글 + 볼륨 슬라이더
        top = QHBoxLayout()
        self.btn_import = QPushButton("가져오기")
        self.btn_export = QPushButton("내보내기")
        self.chk_detect = QCheckBox("Detect 모드")
        top.addWidget(self.btn_import)
        top.addWidget(self.btn_export)
        top.addStretch(1)
        top.addWidget(QLabel("볼륨:"))

        self.vol_slider = QSlider(Qt.Orientation.Horizontal)
        self.vol_slider.setRange(0, 100)
        self.vol_slider.setValue(int(self.current_volume * 100))
        self.vol_slider.setToolTip("Detect HIT 사운드 볼륨 (0~100)")
        top.addWidget(self.vol_slider)

        self.lbl_vol = QLabel(f"{int(self.current_volume*100)}%")
        top.addWidget(self.lbl_vol)

        top.addSpacing(16)
        top.addWidget(self.chk_detect)
        vbox.addLayout(top)

        # 테이블
        self.model = UPCModel(self.store)
        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableView.SelectionMode.SingleSelection)
        vbox.addWidget(self.table)

        # 입력 영역
        hbox = QHBoxLayout()
        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText("UPC 입력 후 Enter")
        self.btn_add = QPushButton("추가")
        hbox.addWidget(self.input_edit)
        hbox.addWidget(self.btn_add)
        vbox.addLayout(hbox)

        # Detect 입력
        dh = QHBoxLayout()
        self.detect_edit = QLineEdit()
        self.detect_edit.setPlaceholderText("Detect: UPC 입력 후 Enter")
        self.detect_edit.setEnabled(False)
        dh.addWidget(QLabel("Detect 입력:"))
        dh.addWidget(self.detect_edit)
        vbox.addLayout(dh)

        # 상태 라벨
        self.status_label = QLabel()
        vbox.addWidget(self.status_label)

        # 시그널 연결
        self.btn_add.clicked.connect(self.on_add_clicked)
        self.input_edit.returnPressed.connect(self.on_add_clicked)
        self.chk_detect.toggled.connect(self.on_detect_toggled)
        self.detect_edit.returnPressed.connect(self.on_detect_enter)
        self.btn_import.clicked.connect(self.on_import)
        self.btn_export.clicked.connect(self.on_export)
        self.vol_slider.valueChanged.connect(self.on_volume_changed)

        self.resize(820, 520)

    # ===== Dirty helpers =====
    def _update_title(self):
        self.setWindowTitle(("* " if self.dirty else "") + self._base_title)

    def _mark_dirty(self):
        if not self.dirty:
            self.dirty = True
            self._update_title()

    def _mark_clean(self):
        if self.dirty:
            self.dirty = False
            self._update_title()

    # 볼륨 슬라이더 변경 (저장대상 아님 → dirty 변경 없음)
    def on_volume_changed(self, v: int):
        self.current_volume = max(0.0, min(v / 100.0, 1.0))
        self.lbl_vol.setText(f"{v}%")

    # 입력 모드: Enter or 버튼 → 추가(소리 없음)
    def on_add_clicked(self):
        raw = self.input_edit.text()
        ok, norm = validate_and_normalize(raw, min_len=MIN_LEN, allow_alnum=ALLOW_ALNUM)
        if not ok or len(norm) < MIN_LEN:
            self._error("형식 오류", f"영숫자만 허용, 최소 길이 {MIN_LEN}")
            return
        if self.store.contains(norm):
            self._error("중복", "이미 등록된 UPC입니다.")
            return
        if self.store.add(norm):
            self.model.refresh()
            self.input_edit.clear()
            self._info(f"추가됨: {norm}")
            self._mark_dirty()

    # Detect 모드 토글
    def on_detect_toggled(self, on: bool):
        self.detect_edit.setEnabled(on)
        if on:
            self.detect_edit.setFocus()
            self.status_label.setText("Detect 모드: Enter로 확정 (리스트에 없으면 무반응)")
        else:
            self.status_label.clear()

    # Detect 모드: Enter → 리스트 조회. 존재(O): 토스트 + 사운드 / 부재(X): 무반응
    def on_detect_enter(self):
        raw = self.detect_edit.text()
        norm = normalize_upc(raw, allow_alnum=ALLOW_ALNUM)
        if len(norm) < MIN_LEN:
            self.detect_edit.clear()
            return
        if self.detector.is_hit(norm):
            if self.cooldown and self.last_toast_value == norm:
                pass
            else:
                show_toast("등록된 UPC", norm)
                if ENABLE_HIT_SOUND:
                    play_audio(HIT_AUDIO, volume=self.current_volume)
                if self.cooldown:
                    self.last_toast_value = norm
                    QTimer.singleShot(self.cooldown, lambda: setattr(self, "last_toast_value", None))
        self.detect_edit.clear()

    def on_import(self):
        path, _ = QFileDialog.getOpenFileName(self, "가져오기", "", "Excel/CSV (*.xlsx *.csv)")
        if not path:
            return
        try:
            upcs = import_upcs(path)
            added = self.store.add_many(upcs)
            self.model.refresh()
            self._info(f"가져오기 완료: {added}건 추가")
            if added > 0:
                self._mark_dirty()
        except Exception as e:
            self._error("가져오기 실패", str(e))

    def on_export(self):
        path, _ = QFileDialog.getSaveFileName(self, "내보내기", "upc_export.csv", "CSV (*.csv)")
        if not path:
            return
        try:
            import csv
            rows = [[u] for u in self.store.all()]
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["UPC"])
                writer.writerows(rows)
            self._info("내보내기 완료")
            self._mark_clean()  # ✅ 내보내기 성공 → 저장됨 상태
        except Exception as e:
            self._error("내보내기 실패", str(e))

    def _error(self, title: str, msg: str):
        QMessageBox.critical(self, title, msg)

    def _info(self, msg: str):
        self.status_label.setText(msg)

    # ===== 종료 시 미저장 경고 =====
    def closeEvent(self, event):
        if not self.dirty:
            event.accept()
            return

        m = QMessageBox(self)
        m.setIcon(QMessageBox.Icon.Warning)
        m.setWindowTitle("미저장 변경 사항")
        m.setText("변경 사항이 저장되지 않았습니다. 종료하시겠습니까?")
        # 버튼: 내보내기(저장), 그냥 종료, 취소
        save_btn = m.addButton("내보내기", QMessageBox.ButtonRole.AcceptRole)
        discard_btn = m.addButton("그냥 종료", QMessageBox.ButtonRole.DestructiveRole)
        cancel_btn = m.addButton("취소", QMessageBox.ButtonRole.RejectRole)
        m.setDefaultButton(save_btn)
        m.exec()

        clicked = m.clickedButton()
        if clicked is save_btn:
            # 내보내기 시도
            before = self.dirty
            self.on_export()
            # 내보내기 성공 시 _mark_clean() 되어 dirty=False
            if not self.dirty:
                event.accept()
            else:
                # 저장 취소/실패 → 종료 취소
                event.ignore()
        elif clicked is discard_btn:
            event.accept()
        else:
            event.ignore()
