# UPC Detector

A lightweight desktop application for managing UPC codes, detecting duplicates, and alerting with sound.  
UPC 관리, 중복 감지 및 사운드 알림을 위한 데스크탑 애플리케이션입니다.

---

## 📥 Download / 다운로드
[Download EXE (Google Drive)](https://drive.google.com/file/d/1GtYjv8spVr2fmHk1ddx4SuCgdsxmoIJb/view?usp=drive_link)

---

## 🖥️ Usage Guide / 사용 방법

### English
1. **Launch the program**  
   Run `UPC-Detector.exe` (or `python src/app.py` in development).
2. **Add UPC manually**  
   Enter a UPC code and press **Enter** or click **Add**.  
   - If duplicate → Error message shown.  
   - If new → Added to list.
3. **Import UPC list**  
   Use **Import** button to load from Excel (`.xlsx`) or CSV file.
4. **Detect mode**  
   - Enable the **Detect Mode** checkbox.  
   - Type a UPC and press **Enter**.  
   - If exists → Sound + toast notification.  
   - If not → No action.
5. **Adjust sound volume**  
   Use the volume slider (0% ~ 100%).
6. **Export list**  
   Save your current UPC list as CSV via **Export** button.
7. **Exit program**  
   - If there are unsaved changes, a warning dialog will appear.  
   - Choose **Export**, **Exit without saving**, or **Cancel**.

### 한국어
1. **프로그램 실행**  
   `UPC-Detector.exe` 실행 (개발 모드에서는 `python src/app.py`).
2. **UPC 직접 입력**  
   UPC 코드를 입력 후 **Enter** 또는 **추가** 버튼 클릭.  
   - 중복일 경우 → 오류 메시지 출력  
   - 신규일 경우 → 목록에 추가
3. **UPC 목록 가져오기**  
   **가져오기** 버튼으로 Excel(`.xlsx`) 또는 CSV 파일 불러오기
4. **Detect 모드 사용**  
   - **Detect 모드** 체크박스를 활성화  
   - UPC 입력 후 **Enter**  
   - 등록된 코드일 경우 → 소리 + 토스트 알림  
   - 없을 경우 → 아무 동작 없음
5. **볼륨 조절**  
   슬라이더로 사운드 알림 크기를 0% ~ 100% 조절 가능
6. **목록 내보내기**  
   현재 UPC 목록을 CSV 파일로 저장
7. **종료**  
   - 저장하지 않은 변경 사항이 있으면 경고 창 표시  
   - **내보내기**, **저장하지 않고 종료**, **취소** 중 선택 가능

---
