"""Directorio CRM — Kanban board view."""
from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QPushButton,
    QHBoxLayout, QVBoxLayout, QScrollArea,
    QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from models import ETAPAS_CRM, ETAPA_IDS
import styles


# ── Individual client card ────────────────────────────────────────────────────

class ClientCard(QFrame):
    clicked    = pyqtSignal(str)   # record_id
    deleted    = pyqtSignal(str)
    etapa_changed = pyqtSignal(str, str)  # record_id, new_etapa

    def __init__(self, record: dict, current_id: str, current_etapa_id: str, parent=None):
        super().__init__(parent)
        self._id = record['id']
        self._current_etapa = current_etapa_id

        is_active = self._id == current_id
        self.setObjectName('clientCardActive' if is_active else 'clientCardNormal')
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumWidth(200)
        self.setMaximumWidth(240)

        ly = QVBoxLayout(self)
        ly.setContentsMargins(14, 12, 14, 12)
        ly.setSpacing(8)

        # ── Header row: name + delete ─────────────────────────────────────
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.setSpacing(4)

        name_lbl = QLabel(record.get('nombre') or 'SIN NOMBRE')
        name_lbl.setStyleSheet(
            f'color: {styles.TEXT}; font-size: 13px; font-weight: 600;'
        )
        name_lbl.setWordWrap(True)

        del_btn = QPushButton('✕')
        del_btn.setObjectName('deleteBtn')
        del_btn.setFixedSize(20, 20)
        del_btn.setToolTip('Eliminar')
        del_btn.clicked.connect(lambda: self.deleted.emit(self._id))

        top.addWidget(name_lbl, 1)
        top.addWidget(del_btn, 0, Qt.AlignmentFlag.AlignTop)
        ly.addLayout(top)

        # ── Info rows ─────────────────────────────────────────────────────
        if record.get('fecha'):
            self._add_info(ly, record['fecha'])
        if record.get('profesion'):
            txt = record['profesion']
            if len(txt) > 26:
                txt = txt[:24] + '…'
            self._add_info(ly, txt)
        n_deudas = len(record.get('deudas') or [])
        if n_deudas:
            d_lbl = QLabel(f'{n_deudas} deuda{"s" if n_deudas != 1 else ""} registrada{"s" if n_deudas != 1 else ""}')
            d_lbl.setStyleSheet(f'color: {styles.ACCENT}; font-size: 10px;')
            ly.addWidget(d_lbl)

        # ── "Mover a" chips ───────────────────────────────────────────────
        ly.addWidget(self._make_h_line())

        move_lbl = QLabel('Mover a')
        move_lbl.setStyleSheet(f'color: {styles.MUTED}; font-size: 9px; font-weight: 600; text-transform: uppercase;')
        ly.addWidget(move_lbl)

        chips_w = QWidget()
        chips_ly = QHBoxLayout(chips_w)
        chips_ly.setContentsMargins(0, 0, 0, 0)
        chips_ly.setSpacing(4)

        for etapa in ETAPAS_CRM:
            if etapa['id'] == current_etapa_id:
                continue
            chip = QPushButton(etapa['label'].split()[0])
            chip.setObjectName('etapaChipBtn')
            chip.setToolTip(etapa['label'])
            chip.setCursor(Qt.CursorShape.PointingHandCursor)
            eid = etapa['id']
            chip.clicked.connect(lambda _, rid=self._id, e=eid: self.etapa_changed.emit(rid, e))
            chips_ly.addWidget(chip)

        chips_ly.addStretch()
        ly.addWidget(chips_w)

    def _add_info(self, ly: QVBoxLayout, text: str):
        lbl = QLabel(text)
        lbl.setStyleSheet(f'color: {styles.MUTED}; font-size: 10px;')
        ly.addWidget(lbl)

    def _make_h_line(self) -> QFrame:
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet(f'color: {styles.BORDER}; max-height: 1px; background: {styles.BORDER};')
        line.setFixedHeight(1)
        return line

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self._id)
        super().mousePressEvent(event)


# ── Kanban column ─────────────────────────────────────────────────────────────

class KanbanColumn(QWidget):
    card_clicked      = pyqtSignal(str)
    card_deleted      = pyqtSignal(str)
    card_etapa_changed = pyqtSignal(str, str)

    def __init__(self, etapa: dict, records: list, current_id: str, parent=None):
        super().__init__(parent)
        self._etapa = etapa
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        self.setFixedWidth(224)

        ly = QVBoxLayout(self)
        ly.setContentsMargins(0, 0, 0, 0)
        ly.setSpacing(8)

        # Column header
        header = QFrame()
        header.setObjectName('kanbanColHeader')
        header.setStyleSheet(
            f'QFrame#kanbanColHeader {{ background: {etapa["bg"]}; border: 1px solid {etapa["color"]}44; border-radius: 8px; }}'
        )
        h_ly = QHBoxLayout(header)
        h_ly.setContentsMargins(10, 8, 10, 8)

        dot = QLabel('●')
        dot.setStyleSheet(f'color: {etapa["color"]}; font-size: 10px; background: transparent;')

        title_lbl = QLabel(etapa['label'].upper())
        title_lbl.setStyleSheet(
            f'color: {etapa["color"]}; font-size: 11px; font-weight: 700; '
            f'letter-spacing: 0.5px; background: transparent;'
        )

        # Cards for this etapa
        etapa_records = [
            r for r in records
            if r.get('estadoCliente') == etapa['id']
        ]
        # First column also collects records without a recognized stage
        if etapa['id'] == ETAPAS_CRM[0]['id']:
            etapa_records = [
                r for r in records
                if not r.get('estadoCliente') or r.get('estadoCliente') not in ETAPA_IDS
            ] + [r for r in records if r.get('estadoCliente') == etapa['id']]

        count_lbl = QLabel(str(len(etapa_records)))
        count_lbl.setStyleSheet(
            f'color: {etapa["color"]}; font-size: 11px; font-weight: 700; background: transparent;'
        )

        h_ly.addWidget(dot)
        h_ly.addWidget(title_lbl, 1)
        h_ly.addWidget(count_lbl)
        ly.addWidget(header)

        # Cards area
        for rec in etapa_records:
            card = ClientCard(rec, current_id, etapa['id'])
            card.clicked.connect(self.card_clicked)
            card.deleted.connect(self.card_deleted)
            card.etapa_changed.connect(self.card_etapa_changed)
            ly.addWidget(card)

        if not etapa_records:
            empty = QFrame()
            empty.setStyleSheet(
                f'QFrame {{ border: 1px dashed {styles.BORDER}; border-radius: 10px; }}'
            )
            empty.setMinimumHeight(60)
            empty_lbl = QLabel('Sin clientes')
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_lbl.setStyleSheet(f'color: {styles.MUTED}; font-size: 11px; border: none;')
            inner_ly = QVBoxLayout(empty)
            inner_ly.addWidget(empty_lbl)
            ly.addWidget(empty)

        ly.addStretch()


# ── Main directorio view ──────────────────────────────────────────────────────

class DirectorioView(QScrollArea):
    """Full kanban board shown in the main content area."""
    record_open    = pyqtSignal(str)  # record_id → open ficha
    record_deleted = pyqtSignal(str)
    etapa_changed  = pyqtSignal(str, str)
    new_record     = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self._records: list  = []
        self._current_id: str = ''

        # Root widget inside scroll area
        self._root = QWidget()
        self._root.setObjectName('directorioRoot')
        self._root.setStyleSheet(f'background: {styles.BG_DARKEST};')
        self._root_ly = QVBoxLayout(self._root)
        self._root_ly.setContentsMargins(32, 28, 32, 28)
        self._root_ly.setSpacing(20)
        self.setWidget(self._root)

        self._build_header()
        self._columns_widget = None

    def _build_header(self):
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)

        self._count_lbl = QLabel('0 clientes registrados')
        self._count_lbl.setStyleSheet(f'color: {styles.MUTED}; font-size: 11px;')

        title = QLabel('Directorio de Clientes')
        title.setStyleSheet(
            f'color: {styles.TEXT}; font-size: 13px; font-weight: 700; letter-spacing: 2px;'
        )

        new_btn = QPushButton('+ NUEVO CLIENTE')
        new_btn.setObjectName('newClientBtn')
        new_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        new_btn.setFixedHeight(38)
        new_btn.clicked.connect(self.new_record)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_col.addWidget(title)
        title_col.addWidget(self._count_lbl)

        row.addLayout(title_col)
        row.addStretch()
        row.addWidget(new_btn)
        self._root_ly.addLayout(row)

    def refresh(self, records: list, current_id: str = ''):
        self._records   = records
        self._current_id = current_id

        n = len(records)
        self._count_lbl.setText(
            f'{n} cliente{"s" if n != 1 else ""} registrado{"s" if n != 1 else ""}'
        )

        # Remove old columns widget
        if self._columns_widget is not None:
            self._root_ly.removeWidget(self._columns_widget)
            self._columns_widget.deleteLater()
            self._columns_widget = None

        if not records:
            self._show_empty()
            return

        # Build columns container
        self._columns_widget = QWidget()
        self._columns_widget.setStyleSheet(f'background: {styles.BG_DARKEST};')
        cols_ly = QHBoxLayout(self._columns_widget)
        cols_ly.setContentsMargins(0, 0, 0, 0)
        cols_ly.setSpacing(16)
        cols_ly.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        for etapa in ETAPAS_CRM:
            col = KanbanColumn(etapa, records, current_id)
            col.card_clicked.connect(self.record_open)
            col.card_deleted.connect(self.record_deleted)
            col.card_etapa_changed.connect(self.etapa_changed)
            cols_ly.addWidget(col)

        cols_ly.addStretch()
        self._root_ly.addWidget(self._columns_widget)

    def _show_empty(self):
        self._columns_widget = QWidget()
        self._columns_widget.setStyleSheet(f'background: {styles.BG_DARKEST};')
        ly = QVBoxLayout(self._columns_widget)
        ly.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon_lbl = QLabel('👤')
        icon_lbl.setStyleSheet('font-size: 48px; border: none;')
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        msg = QLabel('No hay clientes registrados.')
        msg.setStyleSheet(f'color: {styles.MUTED}; font-size: 13px;')
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)

        create_btn = QPushButton('+ Crear primer cliente')
        create_btn.setObjectName('ghostBtn')
        create_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        create_btn.clicked.connect(self.new_record)
        create_btn.setFixedWidth(200)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_row.addWidget(create_btn)
        btn_row.addStretch()

        ly.addStretch()
        ly.addWidget(icon_lbl)
        ly.addWidget(msg)
        ly.addSpacing(12)
        ly.addLayout(btn_row)
        ly.addStretch()
        self._root_ly.addWidget(self._columns_widget)
