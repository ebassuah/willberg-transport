from PyQt6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QFrame,
    QPushButton,
)
from PyQt6.QtCore import Qt


class LogoutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Log Out")
        self.setMinimumSize(760, 420)

        root = QHBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(16)

        left = QFrame()
        left.setObjectName("logoutLeft")
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(18, 18, 18, 18)
        left_layout.setSpacing(12)
        brand = QLabel("WILLBERG TRANS APP")
        brand.setObjectName("logoutBrand")
        left_layout.addWidget(brand)
        left_layout.addStretch(1)
        hero = QLabel("Pause Session,\nStay Secure")
        hero.setObjectName("logoutHero")
        hero.setAlignment(Qt.AlignmentFlag.AlignLeft)
        left_layout.addWidget(hero)
        left_layout.addStretch(1)

        right = QFrame()
        right.setObjectName("logoutRight")
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(32, 28, 32, 28)
        right_layout.setSpacing(10)

        title = QLabel("Log out?")
        title.setObjectName("logoutTitle")
        subtitle = QLabel("You can log back in any time.")
        subtitle.setObjectName("logoutSubtitle")
        right_layout.addWidget(title)
        right_layout.addWidget(subtitle)
        right_layout.addStretch(1)

        btns = QHBoxLayout()
        self.confirm_btn = QPushButton("Log out")
        self.confirm_btn.setObjectName("logoutButton")
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("logoutGhost")
        btns.addWidget(self.confirm_btn)
        btns.addWidget(self.cancel_btn)
        right_layout.addLayout(btns)

        root.addWidget(left, 1)
        root.addWidget(right, 1)

        self.confirm_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)

        self._apply_styles()

    def _apply_styles(self):
        self.setStyleSheet(
            """
            QDialog { background: #23212d; color: #f1f1f6; }
            #logoutLeft {
                background-image: url("fms/ui/assets/login_bg.webp");
                background-position: center;
                background-repeat: no-repeat;
                background-color: #2a2142;
                border-radius: 16px;
            }
            #logoutBrand {
                font-size: 22px;
                font-weight: 900;
                color: #ffffff;
                letter-spacing: 1px;
            }
            #logoutHero {
                font-size: 22px;
                font-weight: 600;
                color: #f6f5ff;
                background: rgba(0, 0, 0, 0.35);
                padding: 8px 10px;
                border-radius: 10px;
            }
            #logoutRight {
                background: #2c2938;
                border-radius: 16px;
            }
            #logoutTitle {
                font-size: 24px;
                font-weight: 700;
                color: #ffffff;
            }
            #logoutSubtitle {
                color: #b6b3c4;
                font-size: 12px;
            }
            #logoutButton {
                background: #6c5ce7;
                border: none;
                color: #ffffff;
                border-radius: 10px;
                padding: 10px 16px;
                font-weight: 600;
            }
            #logoutGhost {
                background: transparent;
                border: 1px solid #4a475a;
                color: #d6d3e4;
                border-radius: 10px;
                padding: 10px 16px;
            }
            """
        )
