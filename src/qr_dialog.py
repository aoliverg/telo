import io
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QApplication
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap, QFont

try:
    import qrcode
except ImportError:
    qrcode = None


class QRModalDialog(QDialog):
    def __init__(self, url, parent=None, i18n_t=None, primary_color="#00E676"):
        super().__init__(parent)
        self.url = url
        self.t = i18n_t if callable(i18n_t) else (lambda k, d=None, **kw: d if d is not None else k)
        self.primary_color = primary_color
        self.qr_pixmap = None

        self.setWindowTitle(self.t('qr.dialog.title', 'Codi QR - Accés Web'))
        self.setModal(True)
        self.setFixedSize(360, 440)
        self.setStyleSheet("""
            QDialog { background-color: #1E1E1E; color: #E0E0E0; border: 1px solid #444444; }
            QPushButton {
                background-color: #252525;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 8px 12px;
                font-weight: bold;
                color: #FFFFFF;
            }
            QPushButton:hover { background-color: #383838; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        lbl_info = QLabel(self.t('qr.dialog.subtitle', 'Escaneja o copia el codi QR:'))
        lbl_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_info.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        lbl_info.setStyleSheet(f"color: {self.primary_color};")
        layout.addWidget(lbl_info)

        self.lbl_qr_img = QLabel()
        self.lbl_qr_img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_qr_img.setFixedSize(260, 260)
        self.lbl_qr_img.setStyleSheet("background-color: #FFFFFF; border-radius: 8px; padding: 8px;")
        layout.addWidget(self.lbl_qr_img, alignment=Qt.AlignmentFlag.AlignCenter)

        self.generar_qr()

        lbl_url = QLabel(self.url)
        lbl_url.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_url.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        lbl_url.setStyleSheet("color: #B0BEC5; font-family: monospace; font-size: 9pt;")
        layout.addWidget(lbl_url)

        btn_layout = QHBoxLayout()

        self.btn_copy_img = QPushButton(self.t('qr.btn.copy_img', '📋 Copiar Imatge'))
        self.btn_copy_img.setStyleSheet("background-color: #004D40; border: 1px solid #00E676;")
        self.btn_copy_img.clicked.connect(self.copiar_imatge_portaretalls)
        btn_layout.addWidget(self.btn_copy_img)

        self.btn_copy_url = QPushButton(self.t('qr.btn.copy_url', '🔗 Copiar URL'))
        self.btn_copy_url.clicked.connect(self.copiar_url_portaretalls)
        btn_layout.addWidget(self.btn_copy_url)

        layout.addLayout(btn_layout)

    def generar_qr(self):
        if qrcode is None:
            self.lbl_qr_img.setStyleSheet("background-color: #2A2A2A; color: #FF5252; border-radius: 8px; padding: 10px;")
            self.lbl_qr_img.setWordWrap(True)
            self.lbl_qr_img.setText(self.t('qr.error.missing_lib', "Falta instal·lar 'qrcode':\npip install qrcode[pil]"))
            return

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=8,
            border=2,
        )
        qr.add_data(self.url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")

        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        pixmap = QPixmap()
        pixmap.loadFromData(buffer.getvalue(), "PNG")

        self.qr_pixmap = pixmap
        scaled = pixmap.scaled(
            244, 244,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self.lbl_qr_img.setPixmap(scaled)

    def copiar_imatge_portaretalls(self):
        if self.qr_pixmap is not None:
            QApplication.clipboard().setPixmap(self.qr_pixmap)
            text_original = self.t('qr.btn.copy_img', '📋 Copiar Imatge')
            self.btn_copy_img.setText(self.t('qr.btn.copied', '✅ Copiat!'))
            QTimer.singleShot(1500, lambda: self.btn_copy_img.setText(text_original))

    def copiar_url_portaretalls(self):
        QApplication.clipboard().setText(self.url)
        text_original = self.t('qr.btn.copy_url', '🔗 Copiar URL')
        self.btn_copy_url.setText(self.t('qr.btn.copied', '✅ Copiat!'))
        QTimer.singleShot(1500, lambda: self.btn_copy_url.setText(text_original))
