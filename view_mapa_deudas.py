"""Mapa de Deudas — panel de totales + tabla editable."""
from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QPushButton,
    QLineEdit, QComboBox,
    QHBoxLayout, QVBoxLayout, QScrollArea,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QSizePolicy, QAbstractItemView,
)
from PyQt6.QtCore import Qt, pyqtSignal
from models import (
    TIPOS_DEUDA, ESTADOS_DEUDA, ETAPAS_CRM,
    empty_deuda, empty_record, parse_num, format_cop, ESTADO_COLOR,
)
from widgets import make_section_title, StatBox
import styles

COLS = ['Acreedor', 'Tipo', 'Saldo Capital', 'Tasa %', 'Cuota Mínima',
        'Días Mora', 'Estado', 'Bien Asociado', 'Datacré.', '']
COL_WIDTHS = [150, 160, 120, 80, 120, 80, 155, 130, 90, 40]


class MapaView(QWidget):
    record_save = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._record: dict = empty_record()
        self._deudas: list = []

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        root = QWidget()
        root.setStyleSheet(f'background: {styles.BG_DARKEST};')
        self._root_ly = QVBoxLayout(root)
        self._root_ly.setContentsMargins(32, 28, 32, 16)
        self._root_ly.setSpacing(20)
        scroll.setWidget(root)
        outer.addWidget(scroll, 1)

        # Fixed footer — always visible
        footer = QFrame()
        footer.setStyleSheet(
            f'QFrame {{ background: {styles.BG_DARK}; border-top: 2px solid {styles.ACCENT}; }}'
            f'QPushButton#primaryBtn {{ background-color: {styles.ACCENT}; color: black; '
            f'font-weight: 700; border: none; padding: 11px 32px; font-size: 13px; border-radius: 6px; }}'
            f'QPushButton#primaryBtn:hover {{ background-color: {styles.ACCENT2}; }}'
            f'QPushButton#primaryBtnSuccess {{ background-color: {styles.GREEN}; color: white; '
            f'font-weight: 700; border: none; padding: 11px 32px; font-size: 13px; border-radius: 6px; }}'
        )
        footer.setFixedHeight(72)
        footer_ly = QHBoxLayout(footer)
        footer_ly.setContentsMargins(32, 14, 32, 14)

        add_lnk = QPushButton('+ Agregar otra deuda')
        add_lnk.setObjectName('ghostBtn')
        add_lnk.setCursor(Qt.CursorShape.PointingHandCursor)
        add_lnk.clicked.connect(self._add_deuda)

        self._save_btn = QPushButton('GUARDAR CLIENTE')
        self._save_btn.setObjectName('primaryBtn')
        self._save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._save_btn.setFixedHeight(44)
        self._save_btn.setMinimumWidth(220)
        self._save_btn.clicked.connect(self._on_save)

        footer_ly.addWidget(add_lnk)
        footer_ly.addStretch()
        footer_ly.addWidget(self._save_btn)
        outer.addWidget(footer)

        self._build_panel()
        self._build_table_section()
        self._root_ly.addStretch()

    # ── Panel de Control ──────────────────────────────────────────────────────

    def _build_panel(self):
        self._panel_title = QLabel()
        self._panel_title.setObjectName('accentTitle')
        self._root_ly.addWidget(self._panel_title)

        # Top stat boxes
        top_row = QHBoxLayout()
        top_row.setSpacing(12)

        self._stat_total  = StatBox('Deuda Total Capital',  '$ 0', 'accent')
        self._stat_cuota  = StatBox('Cuota Mensual Total',  '$ 0')
        self._stat_n      = StatBox('N° de Deudas',         '0')
        self._stat_mora   = StatBox('En Mora / Castigadas', '0')

        self._stat_total.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self._stat_total.setMinimumWidth(200)

        top_row.addWidget(self._stat_total, 2)
        top_row.addWidget(self._stat_cuota, 1)
        top_row.addWidget(self._stat_n,     1)
        top_row.addWidget(self._stat_mora,  1)
        self._root_ly.addLayout(top_row)

        # Breakdown tables
        breakdown_row = QHBoxLayout()
        breakdown_row.setSpacing(12)
        self._tipo_table  = self._make_breakdown_table('Desglose por Tipo de Deuda')
        self._est_table   = self._make_breakdown_table('Desglose por Estado')
        breakdown_row.addWidget(self._tipo_table_frame, 1)
        breakdown_row.addWidget(self._est_table_frame,  1)
        self._root_ly.addLayout(breakdown_row)

    def _make_breakdown_table(self, title: str) -> QTableWidget:
        frame = QFrame()
        frame.setObjectName('card')
        frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        ly = QVBoxLayout(frame)
        ly.setContentsMargins(0, 0, 0, 0)
        ly.setSpacing(0)

        hdr = QWidget()
        hdr.setStyleSheet(
            f'background: {styles.BG_DARKEST}; border-bottom: 1px solid {styles.BORDER};'
        )
        hdr_ly = QHBoxLayout(hdr)
        hdr_ly.setContentsMargins(16, 10, 16, 10)
        lbl = QLabel(title.upper())
        lbl.setStyleSheet(f'color: {styles.MUTED}; font-size: 10px; font-weight: 700; letter-spacing: 1px; background: transparent;')
        hdr_ly.addWidget(lbl)
        ly.addWidget(hdr)

        tbl = QTableWidget(0, 4)
        tbl.setHorizontalHeaderLabels(['', 'Cant.', 'Saldo Capital', 'Cuota'])
        tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        tbl.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        tbl.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        tbl.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        tbl.setColumnWidth(1, 50)
        tbl.setColumnWidth(2, 110)
        tbl.setColumnWidth(3, 110)
        tbl.verticalHeader().setVisible(False)
        tbl.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tbl.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        tbl.setShowGrid(False)
        tbl.setAlternatingRowColors(False)
        tbl.setStyleSheet(
            f'QTableWidget {{ background: {styles.BG_DARK}; border: none; border-radius: 0; }}'
        )
        ly.addWidget(tbl)

        if title.endswith('Deuda'):
            self._tipo_table_frame = frame
        else:
            self._est_table_frame = frame

        return tbl

    # ── Debt table ────────────────────────────────────────────────────────────

    def _build_table_section(self):
        hdr = QHBoxLayout()
        title = QLabel('REGISTRO DE DEUDAS')
        title.setObjectName('accentTitle')
        add_btn = QPushButton('+ AGREGAR DEUDA')
        add_btn.setObjectName('ghostBtn')
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.setFixedHeight(36)
        add_btn.clicked.connect(self._add_deuda)

        hdr.addWidget(title)
        hdr.addStretch()
        hdr.addWidget(add_btn)
        self._root_ly.addLayout(hdr)

        # Table container
        table_frame = QFrame()
        table_frame.setObjectName('card')
        table_frame.setStyleSheet(
            f'QFrame#card {{ background: {styles.BG_DARK}; border: 1px solid {styles.BORDER}; border-radius: 12px; }}'
        )
        tf_ly = QVBoxLayout(table_frame)
        tf_ly.setContentsMargins(0, 0, 0, 0)
        tf_ly.setSpacing(0)

        self._table = QTableWidget(0, len(COLS))
        self._table.setHorizontalHeaderLabels(COLS)
        self._table.verticalHeader().setVisible(False)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self._table.setShowGrid(False)
        self._table.setAlternatingRowColors(True)
        self._table.setStyleSheet(
            f'QTableWidget {{ background: {styles.BG_DARK}; alternate-background-color: rgba(10,10,11,0.3); '
            f'border: none; border-radius: 0; }}'
            f'QTableWidget::item {{ border: none; }}'
        )
        self._table.setMinimumHeight(220)

        for i, w in enumerate(COL_WIDTHS):
            self._table.setColumnWidth(i, w)
        self._table.horizontalHeader().setStretchLastSection(False)
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self._table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        tf_ly.addWidget(self._table)

        # Totals row (separate label strip)
        self._totals_bar = QWidget()
        self._totals_bar.setStyleSheet(
            f'background: {styles.BG_DARKEST}; border-top: 2px solid rgba(197,160,89,0.3);'
        )
        totals_ly = QHBoxLayout(self._totals_bar)
        totals_ly.setContentsMargins(12, 8, 12, 8)

        self._tot_label = QLabel('TOTALES')
        self._tot_label.setStyleSheet(
            f'color: {styles.ACCENT}; font-size: 11px; font-weight: 700; background: transparent;'
        )
        self._tot_deuda = QLabel('$ 0')
        self._tot_deuda.setStyleSheet(
            f'color: {styles.ACCENT}; font-size: 12px; font-weight: 700; background: transparent;'
        )
        self._tot_cuota = QLabel('$ 0')
        self._tot_cuota.setStyleSheet(
            f'color: {styles.ACCENT}; font-size: 12px; font-weight: 700; background: transparent;'
        )

        totals_ly.addWidget(self._tot_label)
        totals_ly.addStretch()
        totals_ly.addWidget(QLabel('Capital:').setObjectName('fieldLabel') or QLabel('Capital:'))
        totals_ly.addWidget(self._tot_deuda)
        totals_ly.addSpacing(24)
        totals_ly.addWidget(QLabel('Cuota:').setObjectName('fieldLabel') or QLabel('Cuota:'))
        totals_ly.addWidget(self._tot_cuota)

        tf_ly.addWidget(self._totals_bar)
        self._totals_bar.setVisible(False)
        self._root_ly.addWidget(table_frame)

    # ── Populate ──────────────────────────────────────────────────────────────

    def load_record(self, record: dict):
        self._record = record
        self._deudas = [dict(d) for d in (record.get('deudas') or [])]
        client = record.get('nombre', '').strip()
        self._panel_title.setText(
            f'PANEL DE CONTROL — MAPA DE DEUDAS'
            + (f'  ·  {client}' if client else '')
        )
        self._rebuild_table()
        self._refresh_panel()
        self._reset_save_btn()

    def _rebuild_table(self):
        self._table.setRowCount(0)
        for d in self._deudas:
            self._append_row(d)
        self._totals_bar.setVisible(bool(self._deudas))

    def _append_row(self, deuda: dict):
        row = self._table.rowCount()
        self._table.insertRow(row)
        self._table.setRowHeight(row, 36)
        did = deuda['id']

        # Acreedor
        ed0 = self._cell_input(deuda.get('acreedor', ''), 'Banco / Entidad')
        ed0.textChanged.connect(lambda t, d=did: self._upd(d, 'acreedor', t))
        self._table.setCellWidget(row, 0, ed0)

        # Tipo
        cb1 = self._cell_combo([''] + TIPOS_DEUDA, deuda.get('tipo', ''))
        cb1.currentTextChanged.connect(lambda t, d=did: self._upd(d, 'tipo', t))
        self._table.setCellWidget(row, 1, cb1)

        # Saldo Capital
        ed2 = self._cell_input(deuda.get('saldoCapital', ''), '0', align_right=True)
        ed2.textChanged.connect(lambda t, d=did: (self._upd(d, 'saldoCapital', t), self._refresh_panel()))
        self._table.setCellWidget(row, 2, ed2)

        # Tasa Mensual
        ed3 = self._cell_input(deuda.get('tasaMensual', ''), '0.0', align_right=True)
        ed3.textChanged.connect(lambda t, d=did: self._upd(d, 'tasaMensual', t))
        self._table.setCellWidget(row, 3, ed3)

        # Cuota Mínima
        ed4 = self._cell_input(deuda.get('cuotaMinima', ''), '0', align_right=True)
        ed4.textChanged.connect(lambda t, d=did: (self._upd(d, 'cuotaMinima', t), self._refresh_panel()))
        self._table.setCellWidget(row, 4, ed4)

        # Días Mora
        ed5 = self._cell_input(deuda.get('diasMora', ''), '0', align_right=True)
        ed5.textChanged.connect(lambda t, d=did: (self._upd(d, 'diasMora', t), self._refresh_panel()))
        self._table.setCellWidget(row, 5, ed5)

        # Estado
        cb6 = self._cell_combo([''] + ESTADOS_DEUDA, deuda.get('estado', ''))
        cb6.currentTextChanged.connect(lambda t, d=did: (self._upd(d, 'estado', t), self._refresh_panel()))
        self._table.setCellWidget(row, 6, cb6)

        # Bien Asociado
        ed7 = self._cell_input(deuda.get('bienAsociado', ''), 'Ninguno')
        ed7.textChanged.connect(lambda t, d=did: self._upd(d, 'bienAsociado', t))
        self._table.setCellWidget(row, 7, ed7)

        # Datacrédito toggle
        dc_val = deuda.get('reportadoDatacredito', 'NO')
        dc_btn = QPushButton('SÍ' if dc_val == 'SI' else 'NO')
        dc_btn.setFixedHeight(28)
        dc_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._style_dc_btn(dc_btn, dc_val == 'SI')
        def _toggle_dc(_, b=dc_btn, d=did):
            cur = next((x['reportadoDatacredito'] for x in self._deudas if x['id'] == d), 'NO')
            new_val = 'SI' if cur == 'NO' else 'NO'
            self._upd(d, 'reportadoDatacredito', new_val)
            b.setText('SÍ' if new_val == 'SI' else 'NO')
            self._style_dc_btn(b, new_val == 'SI')
            self._refresh_panel()
        dc_btn.clicked.connect(_toggle_dc)
        dc_w = QWidget()
        dc_ly = QHBoxLayout(dc_w)
        dc_ly.setContentsMargins(4, 4, 4, 4)
        dc_ly.addWidget(dc_btn)
        self._table.setCellWidget(row, 8, dc_w)

        # Delete button
        del_btn = QPushButton('✕')
        del_btn.setObjectName('deleteBtn')
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        del_btn.clicked.connect(lambda _, d=did: self._del_deuda(d))
        del_w = QWidget()
        del_ly = QHBoxLayout(del_w)
        del_ly.setContentsMargins(4, 4, 4, 4)
        del_ly.addWidget(del_btn)
        self._table.setCellWidget(row, 9, del_w)

    def _style_dc_btn(self, btn: QPushButton, active: bool):
        if active:
            btn.setStyleSheet(
                f'QPushButton {{ background: rgba(255,68,68,0.2); color: {styles.RED}; '
                f'border: 1px solid rgba(255,68,68,0.4); border-radius: 4px; '
                f'font-size: 11px; font-weight: 700; }}'
                f'QPushButton:hover {{ background: rgba(255,68,68,0.3); }}'
            )
        else:
            btn.setStyleSheet(
                f'QPushButton {{ background: {styles.BG_LIGHT}; color: {styles.MUTED}; '
                f'border: none; border-radius: 4px; font-size: 11px; font-weight: 600; }}'
                f'QPushButton:hover {{ background: {styles.BG_MEDIUM}; }}'
            )

    def _cell_input(self, value: str, placeholder: str, align_right=False) -> QLineEdit:
        ed = QLineEdit(value)
        ed.setPlaceholderText(placeholder)
        if align_right:
            ed.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        ed.setStyleSheet(
            f'QLineEdit {{ background: transparent; border: none; border-radius: 0; '
            f'padding: 4px 6px; color: {styles.TEXT}; font-size: 12px; }}'
            f'QLineEdit:focus {{ background: {styles.BG_MEDIUM}; border-radius: 4px; }}'
        )
        return ed

    def _cell_combo(self, items: list, current: str) -> QComboBox:
        cb = QComboBox()
        cb.addItems(items)
        cb.setCurrentText(current)
        cb.setStyleSheet(
            f'QComboBox {{ background: transparent; border: none; border-radius: 0; '
            f'padding: 4px 6px; color: {styles.TEXT}; font-size: 12px; min-height: 0; }}'
            f'QComboBox:focus {{ background: {styles.BG_MEDIUM}; border-radius: 4px; }}'
            f'QComboBox QAbstractItemView {{ background: {styles.BG_DARK}; color: {styles.TEXT}; '
            f'selection-background-color: {styles.BG_LIGHT}; border: 1px solid {styles.BORDER}; }}'
        )
        return cb

    # ── Data helpers ──────────────────────────────────────────────────────────

    def _upd(self, deuda_id: str, field: str, value: str):
        for d in self._deudas:
            if d['id'] == deuda_id:
                d[field] = value
                break

    def _add_deuda(self):
        d = empty_deuda()
        self._deudas.append(d)
        self._append_row(d)
        self._table.scrollToBottom()
        self._totals_bar.setVisible(True)
        self._refresh_panel()

    def _del_deuda(self, deuda_id: str):
        self._deudas = [d for d in self._deudas if d['id'] != deuda_id]
        self._rebuild_table()
        self._refresh_panel()

    def _refresh_panel(self):
        d = self._deudas
        deuda_total = sum(parse_num(x.get('saldoCapital', '0')) for x in d)
        cuota_total = sum(parse_num(x.get('cuotaMinima', '0')) for x in d)
        en_mora     = sum(1 for x in d if parse_num(x.get('diasMora', '0')) > 0)
        datacredito = sum(1 for x in d if x.get('reportadoDatacredito') == 'SI')

        self._stat_total.set_value(format_cop(deuda_total), 'accent')
        self._stat_cuota.set_value(format_cop(cuota_total))
        self._stat_n.set_value(str(len(d)))
        mora_style = 'alert' if en_mora > 0 else 'normal'
        self._stat_mora.set_value(str(en_mora), mora_style)
        self._stat_mora.setObjectName('statBoxAlert' if en_mora > 0 else 'statBox')
        self._stat_mora.setStyle(self._stat_mora.style())

        self._tot_deuda.setText(format_cop(deuda_total))
        self._tot_cuota.setText(format_cop(cuota_total))

        # Breakdown by tipo
        self._fill_breakdown(
            self._tipo_table,
            [
                {
                    'name':     t,
                    'cantidad': sum(1 for x in d if x.get('tipo') == t),
                    'saldo':    sum(parse_num(x.get('saldoCapital', '0')) for x in d if x.get('tipo') == t),
                    'cuota':    sum(parse_num(x.get('cuotaMinima', '0')) for x in d if x.get('tipo') == t),
                }
                for t in TIPOS_DEUDA
            ]
        )
        # Breakdown by estado
        self._fill_breakdown(
            self._est_table,
            [
                {
                    'name':     s,
                    'cantidad': sum(1 for x in d if x.get('estado') == s),
                    'saldo':    sum(parse_num(x.get('saldoCapital', '0')) for x in d if x.get('estado') == s),
                    'cuota':    sum(parse_num(x.get('cuotaMinima', '0')) for x in d if x.get('estado') == s),
                    'color':    ESTADO_COLOR.get(s),
                }
                for s in ESTADOS_DEUDA
            ]
        )

    def _fill_breakdown(self, tbl: QTableWidget, rows: list):
        tbl.setRowCount(0)
        for r in rows:
            if r['cantidad'] == 0:
                continue
            i = tbl.rowCount()
            tbl.insertRow(i)
            tbl.setRowHeight(i, 32)

            name_item = QTableWidgetItem(r['name'])
            color = r.get('color')
            if color:
                from PyQt6.QtGui import QColor
                name_item.setForeground(QColor(color))
            tbl.setItem(i, 0, name_item)

            for col, val in enumerate([str(r['cantidad']), format_cop(r['saldo']), format_cop(r['cuota'])], 1):
                it = QTableWidgetItem(val)
                it.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                tbl.setItem(i, col, it)

    # ── Save ──────────────────────────────────────────────────────────────────

    def _on_save(self):
        self._record['deudas'] = list(self._deudas)
        self.record_save.emit(self._record)
        self._save_btn.setObjectName('primaryBtnSuccess')
        self._save_btn.setText('✓  GUARDADO')
        self._save_btn.setStyle(self._save_btn.style())
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(2500, self._reset_save_btn)

    def _reset_save_btn(self):
        self._save_btn.setObjectName('primaryBtn')
        self._save_btn.setText('GUARDAR CLIENTE')
        self._save_btn.setStyle(self._save_btn.style())
