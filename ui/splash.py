"""Qoma OS — Startup Splash Screen."""

from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QPainter, QColor, QFont, QPen, QLinearGradient
from PySide6.QtWidgets import (
    QSplashScreen, QWidget, QVBoxLayout, QLabel, QProgressBar,
    QGraphicsOpacityEffect,
)

from config.constants import APP_NAME, VERSION


class SplashScreen(QWidget):
    """Animated splash screen shown during Qoma OS initialization."""

    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.SplashScreen
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(480, 320)

        # Center on screen
        from PySide6.QtGui import QScreen
        screen = (
            QScreen.availableGeometry(self.screen())
            if self.screen() else self.screen().geometry()
        )
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

        self._build_ui()

        # Fade-in animation
        self._opacity = QGraphicsOpacityEffect(self)
        self._opacity.setOpacity(0)
        self.setGraphicsEffect(self._opacity)
        self._fade_in = QPropertyAnimation(self._opacity, b"opacity")
        self._fade_in.setDuration(400)
        self._fade_in.setStartValue(0.0)
        self._fade_in.setEndValue(1.0)
        self._fade_in.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._fade_in.start()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 50, 40, 40)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

        # Icon circle
        icon_label = QLabel("\u2699")
        icon_label.setStyleSheet(
            "font-size: 48px; color: #7b7bff; "
            "background-color: #2a2a5a; border-radius: 30px; "
            "width: 60px; height: 60px; padding: 6px;"
        )
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setFixedSize(60, 60)
        layout.addWidget(icon_label, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(16)

        # Title
        self._title = QLabel(APP_NAME)
        self._title.setObjectName("splashTitle")
        self._title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._title)

        # Version
        ver = QLabel(f"Version {VERSION}")
        ver.setObjectName("splashVersion")
        ver.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(ver)
        layout.addSpacing(24)

        # Status
        self._status = QLabel("Starting...")
        self._status.setObjectName("splashStatus")
        self._status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._status.setWordWrap(True)
        layout.addWidget(self._status)
        layout.addSpacing(16)

        # Progress bar
        self._progress = QProgressBar()
        self._progress.setObjectName("splashProgress")
        self._progress.setRange(0, 100)
        self._progress.setValue(0)
        self._progress.setTextVisible(False)
        self._progress.setFixedHeight(4)
        layout.addWidget(self._progress)

    def update_status(self, text):
        self._status.setText(text)

    def update_progress(self, value):
        self._progress.setValue(value)

    def finish(self, window):
        """Fade out and close."""
        self._fade_out = QPropertyAnimation(self._opacity, b"opacity")
        self._fade_out.setDuration(300)
        self._fade_out.setStartValue(1.0)
        self._fade_out.setEndValue(0.0)
        self._fade_out.setEasingCurve(QEasingCurve.Type.InCubic)
        self._fade_out.finished.connect(self.close)
        self._fade_out.start()