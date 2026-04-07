from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QLineEdit,
    QDialogButtonBox,
    QMessageBox,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QFrame,
    QPushButton,
)
from PyQt6.QtCore import Qt


class LoginDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.user = None
        self.setWindowTitle("Admin Login")
        self.setMinimumSize(860, 520)

        root = QHBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(16)

        left = QFrame()
        left.setObjectName("loginLeft")
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(18, 18, 18, 18)
        left_layout.setSpacing(12)
        brand = QLabel("WILLBERG TRANS APP")
        brand.setObjectName("loginBrand")
        left_layout.addWidget(brand)
        left_layout.addStretch(1)
        hero = QLabel("Capturing Movements,\nCreating Efficiency")
        hero.setObjectName("loginHero")
        hero.setAlignment(Qt.AlignmentFlag.AlignLeft)
        left_layout.addWidget(hero)
        left_layout.addStretch(1)

        right = QFrame()
        right.setObjectName("loginRight")
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(32, 28, 32, 28)
        right_layout.setSpacing(10)

        title = QLabel("Admin Login")
        title.setObjectName("loginTitle")
        subtitle = QLabel("Use your admin credentials to continue")
        subtitle.setObjectName("loginSubtitle")
        right_layout.addWidget(title)
        right_layout.addWidget(subtitle)
        right_layout.addSpacing(6)

        form = QFormLayout()
        form.setSpacing(10)
        self.username = QLineEdit()
        self.username.setPlaceholderText("Username")
        self.username.setStyleSheet("color: #ffffff;")
        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setStyleSheet("color: #ffffff;")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("Username", self.username)
        form.addRow("Password", self.password)
        for row in range(form.rowCount()):
            label_item = form.itemAt(row, QFormLayout.ItemRole.LabelRole)
            if label_item and label_item.widget():
                label_item.widget().setStyleSheet("color: #ffffff; font-weight: 600;")
        right_layout.addLayout(form)

        self.login_btn = QPushButton("Log in")
        self.login_btn.setObjectName("loginButton")
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("loginGhost")
        btns = QHBoxLayout()
        btns.addWidget(self.login_btn)
        btns.addWidget(self.cancel_btn)
        right_layout.addLayout(btns)
        right_layout.addStretch(1)

        root.addWidget(left, 1)
        root.addWidget(right, 1)

        self.login_btn.clicked.connect(self._authenticate)
        self.cancel_btn.clicked.connect(self.reject)

        self._apply_styles()

    def _authenticate(self):
        username = self.username.text().strip()
        password = self.password.text().strip()
        if not username or not password:
            QMessageBox.warning(self, "Missing", "Enter username and password.")
            return

        rows = self.db.query(
            """
            SELECT id, username, full_name, role
            FROM users
            WHERE username = ? AND password_hash = ? AND is_active = 1
            LIMIT 1
            """,
            (username, password),
        )
        if not rows:
            QMessageBox.warning(self, "Invalid", "Invalid credentials.")
            return

        self.user = dict(rows[0])
        self.accept()

    def _apply_styles(self):
        self.setStyleSheet(
            """
            QDialog { background: #23212d; color: #f1f1f6; }
            QMessageBox {
                background: #23212d;
            }
            QMessageBox QLabel {
                color: #ffffff;
            }
            #loginLeft {
                background-image: url("fms/ui/assets/login_bg.webp");
                background-position: center;
                background-repeat: no-repeat;
                background-color: #2a2142;
                border-radius: 16px;
            }
            #loginBrand {
                font-size: 22px;
                font-weight: 900;
                color: #ffffff;
                letter-spacing: 1px;
            }
            #loginHero {
                font-size: 22px;
                font-weight: 600;
                color: #f6f5ff;
                background: rgba(0, 0, 0, 0.35);
                padding: 8px 10px;
                border-radius: 10px;
            }
            #loginRight {
                background: #2c2938;
                border-radius: 16px;
            }
            #loginTitle {
                font-size: 24px;
                font-weight: 700;
                color: #ffffff;
            }
            #loginSubtitle {
                color: #b6b3c4;
                font-size: 12px;
            }
            QLineEdit {
                background: #3a3647;
                border: 1px solid #4a475a;
                border-radius: 10px;
                padding: 10px 12px;
                color: #f1f1f6;
            }
            QLineEdit:focus {
                border: 1px solid #7f6bff;
            }
            #loginButton {
                background: #6c5ce7;
                border: none;
                color: #ffffff;
                border-radius: 10px;
                padding: 10px 16px;
                font-weight: 600;
            }
            #loginGhost {
                background: transparent;
                border: 1px solid #4a475a;
                color: #d6d3e4;
                border-radius: 10px;
                padding: 10px 16px;
            }
            """
        )
