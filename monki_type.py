"""
Practica de tipeo simple con PyQt5

Guarda este archivo como practica_tipeo_pyqt5.py y ejecútalo con:
    pip install PyQt5
    python practica_tipeo_pyqt5.py

Funcionalidades:
- Muestra el texto objetivo (resaltando aciertos y errores)
- Area de escritura multilinea para tipear
- Barra de progreso
- Al completar el 100%, aparece un mensaje de felicitaciones y se reinicia automaticamente
- Boton para cambiar el texto de referencia
- Texto de referencia dentro de un scroll con desplazamiento automatico

"""

import sys
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QHBoxLayout,
    QProgressBar,
    QSizePolicy,
    QMessageBox,
    QInputDialog,
    QScrollArea,
)

TARGET_TEXT = (
    "la manzana es una fruta dulce y jugosa\n"
    "su color puede ser rojo verde o amarillo\n"
    "crece en los arboles durante el otono\n"
    "muchos la disfrutan fresca o en postres"
)

class TypingPractice(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Practica de tipeo - PyQt5")
        self.setMinimumSize(800, 480)

        self.target = TARGET_TEXT
        self.build_ui()
        self.reset()

    def build_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(12)

        # Texto objetivo dentro de un scroll
        self.label_target = QLabel()
        self.label_target.setTextFormat(Qt.RichText)
        self.label_target.setWordWrap(True)
        self.label_target.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.label_target.setStyleSheet("font-family: monospace; font-size: 32px;")

        self.scroll_target = QScrollArea()
        self.scroll_target.setWidgetResizable(True)
        self.scroll_target.setWidget(self.label_target)
        layout.addWidget(self.scroll_target, stretch=1)

        # Area de escritura donde el usuario tipeara (multilinea)
        self.input_area = QPlainTextEdit()
        self.input_area.setPlaceholderText("Empieza a tipear aqui... (mantiene saltos de linea)")
        self.input_area.textChanged.connect(self.on_text_changed)
        self.input_area.setStyleSheet("font-family: monospace; font-size: 28px;")
        layout.addWidget(self.input_area, stretch=1)

        # Progress bar
        self.progress = QProgressBar()
        self.progress.setRange(0, len(self.target))
        layout.addWidget(self.progress)

        # Botones
        buttons = QHBoxLayout()
        self.btn_start = QPushButton("Iniciar/Reiniciar")
        self.btn_start.clicked.connect(self.reset)
        self.btn_change_text = QPushButton("Cambiar texto base")
        self.btn_change_text.clicked.connect(self.change_text)
        buttons.addWidget(self.btn_start)
        buttons.addWidget(self.btn_change_text)
        layout.addLayout(buttons)

        self.setLayout(layout)

    def reset(self):
        self.input_area.clear()
        self.input_area.setReadOnly(False)
        self.input_area.setFocus()
        self.update_display(typed="")
        self.progress.setRange(0, len(self.target))
        self.progress.setValue(0)
    def on_text_changed(self):
        typed = self.input_area.toPlainText()
        self.update_display(typed)

        # progreso
        prog = min(len(typed), len(self.target))
        self.progress.setValue(prog)

        # si ya se alcanzó el total de caracteres
        if prog == len(self.target):
            self.input_area.setReadOnly(True)
            self.show_completion_message()
    def escape(self, ch):
        if ch == '\n':
            return '<br>'
        if ch == ' ':
            return '&nbsp;'
        return (ch.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))

    def show_completion_message(self):
        msg = QMessageBox(self)
        msg.setWindowTitle("Felicitaciones")
        msg.setText("¡Felicitaciones, acabaste!")
        msg.setStandardButtons(QMessageBox.Ok)
        msg.buttonClicked.connect(self.reset)
        msg.exec_()

    def change_text(self):
        new_text, ok = QInputDialog.getMultiLineText(
            self, "Cambiar texto base", "Introduce el nuevo texto:", self.target
        )
        if ok and new_text.strip():
            self.target = new_text
            self.reset()

    def update_display(self, typed=None):
        if typed is None:
            typed = self.input_area.toPlainText()

        html = ['<div style="white-space: pre-wrap; font-family: monospace; font-size:32px;">']
        for i, ch in enumerate(self.target):
            typed_ch = typed[i] if i < len(typed) else None
            if typed_ch is None:
                html.append(self.escape(ch))
            else:
                if typed_ch == ch:
                    html.append(f'<span style="background-color:#d4f7d4">{self.escape(ch)}</span>')
                else:
                    html.append(f'<span style="background-color:#f7d4d4">{self.escape(ch)}</span>')
        html.append('</div>')
        self.label_target.setText(''.join(html))

        # Ajustar tamaño
        self.label_target.adjustSize()

        # ---- Scroll automático por línea de referencia ----
        vbar = self.scroll_target.verticalScrollBar()
        if vbar.maximum() > 0:
            # Detectar en qué línea del texto de referencia está el cursor
            ref_lines = self.target.splitlines()
            typed_len = min(len(typed), len(self.target))

            # Buscar qué línea contiene el último caracter tipeado
            current_line = 0
            count = 0
            for i, line in enumerate(ref_lines):
                count += len(line) + 1  # +1 por el salto de línea
                if typed_len <= count:
                    current_line = i
                    break

            # Calcular scroll proporcional a la línea actual
            total_lines = len(ref_lines)
            progress_ratio = current_line / max(1, total_lines - 1)
            new_value = int(progress_ratio * vbar.maximum())
            vbar.setValue(new_value)

if __name__ == '__main__':

    app = QApplication(sys.argv)
    win = TypingPractice()
    win.show()
    sys.exit(app.exec_())
