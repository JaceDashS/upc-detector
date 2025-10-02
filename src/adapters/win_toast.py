# Windows 토스트 알림(Detect HIT 전용)
# winsdk가 없거나 권한이 없으면 조용히 무시합니다.

try:
    from winsdk.windows.ui.notifications import ToastNotificationManager, ToastNotification
    from winsdk.windows.data.xml.dom import XmlDocument
    _WINRT_OK = True
except Exception:
    _WINRT_OK = False


def show_toast(title: str, message: str):
    if not _WINRT_OK:
        return
    try:
        xml = XmlDocument()
        xml.load_xml(
            f"""
            <toast duration="short">
              <visual>
                <binding template="ToastText02">
                  <text id="1">{title}</text>
                  <text id="2">{message}</text>
                </binding>
              </visual>
            </toast>
            """
        )
        notifier = ToastNotificationManager.create_toast_notifier()
        toast = ToastNotification(xml)
        notifier.show(toast)
    except Exception:
        pass
