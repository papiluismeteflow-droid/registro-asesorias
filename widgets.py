"""Reusable widget components."""
from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QPushButton,
    QHBoxLayout, QVBoxLayout, QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal
import styles


# ── Section title ─────────────────────────────────────────────────────────────

def make_section_title(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setObjectName('accentTitle')
    return lbl


def make_field_label(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setObjectName('fieldLabel')
    return lbl


def make_h_line() -> QFrame:
    line = QFrame()
    line.setObjectName('hLine')
    line.setFixedHeight(1)
    return line


# ── Toggle group (e.g. PRESENCIAL / VIRTUAL) ──────────────────────────────────

class ToggleGroup(QWidget):
    """Two-button toggle that acts like a radio group."""
    changed = pyqtSignal(str)

    def __init__(self, options: list[str], current: str = '', parent=None):
        super().__init__(parent)
        self._options = options
        self._current = current if current in options else options[0]
        self._buttons: dict[str, QPushButton] = {}
        self._build()

    def _build(self):
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        container = QFrame()
        container.setStyleSheet(
            f'QFrame {{ background: {styles.BG_MEDIUM}; border: 1px solid {styles.BORDER}; border-radius: 6px; }}'
        )
        inner = QHBoxLayout(container)
        inner.setContentsMargins(4, 4, 4, 4)
        inner.setSpacing(2)

        for opt in self._options:
            btn = QPushButton(opt)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, o=opt: self._select(o))
            self._buttons[opt] = btn
            inner.addWidget(btn)

        outer.addWidget(container)
        self._refresh()

    def _select(self, option: str):
        self._current = option
        self._refresh()
        self.changed.emit(option)

    def _refresh(self):
        for opt, btn in self._buttons.items():
            name = 'toggleOn' if opt == self._current else 'toggleOff'
            btn.setObjectName(name)
            btn.setStyle(btn.style())

    def value(self) -> str:
        return self._current

    def set_value(self, val: str):
        if val in self._buttons:
            self._current = val
            self._refresh()


# ── Card frame ────────────────────────────────────────────────────────────────

class Card(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('card')
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(24, 24, 24, 24)
        self._layout.setSpacing(0)

    def layout(self) -> QVBoxLayout:  # type: ignore[override]
        return self._layout


# ── Stat box ──────────────────────────────────────────────────────────────────

class StatBox(QFrame):
    def __init__(self, label: str, value: str, value_style='normal', parent=None):
        super().__init__(parent)
        obj = 'statBoxAlert' if value_style == 'alert' else 'statBox'
        self.setObjectName(obj)

        ly = QVBoxLayout(self)
        ly.setContentsMargins(20, 16, 20, 16)
        ly.setSpacing(6)

        lbl = QLabel(label.upper())
        lbl.setObjectName('statLabel')

        val_obj = {
            'accent': 'statValueAccent',
            'alert':  'statValueRed',
        }.get(value_style, 'statValue')

        val = QLabel(value)
        val.setObjectName(val_obj)
        self.value_label = val

        ly.addWidget(lbl)
        ly.addWidget(val)

    def set_value(self, text: str, style='normal'):
        val_obj = {
            'accent': 'statValueAccent',
            'alert':  'statValueRed',
        }.get(style, 'statValue')
        self.value_label.setObjectName(val_obj)
        self.value_label.setText(text)
        self.value_label.setStyle(self.value_label.style())
