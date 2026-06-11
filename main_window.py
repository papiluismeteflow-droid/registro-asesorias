"""Main application window — sidebar + header tabs + stacked views."""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QFrame, QLabel, QPushButton,
    QLineEdit, QComboBox,
    QHBoxLayout, QVBoxLayout, QScrollArea,
    QStackedWidget, QSizePolicy, QMessageBox,
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from models import empty_record, normalize_record, ETAPAS_CRM, ETAPA_IDS
from storage import load_records, save_record, delete_record
from view_directorio import DirectorioView
from view_ficha import FichaView
from view_mapa_deudas import MapaView
from view_proceso import ProcesoView
from pdf_export import export_pdf
import styles

VIEWS = ['directorio', 'ficha', 'mapa', 'proceso']


class SidebarItem(QFrame):
    """Single client row in the sidebar list."""
    def __init__(self, record: dict, is_active: bool, on_click, on_delete, parent=None):
        super().__init__(parent)
        rid = record['id']
        self.setObjectName('clientCardActive' if is_active else 'clientCardNormal')
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        ly = QHBoxLayout(self)
        ly.setContentsMargins(12, 10, 10, 10)
        ly.setSpacing(6)

        info = QVBoxLayout()
        info.setSpacing(2)

        name = QLabel(record.get('nombre') or 'SIN NOMBRE')
        name.setStyleSheet(f'color: {styles.TEXT}; font-size: 13px; font-weight: 600;')
        info.addWidget(name)

        date_lbl = QLabel(record.get('fecha', ''))
        date_lbl.setStyleSheet(f'color: {styles.MUTED}; font-size: 11px;')
        info.addWidget(date_lbl)

        estado = record.get('estadoCliente', '')
        if estado:
            st_lbl = QLabel(estado)
            st_lbl.setStyleSheet(f'color: {styles.MUTED}; font-size: 10px;')
            info.addWidget(st_lbl)

        n_d = len(record.get('deudas') or [])
        if n_d:
            d_lbl = QLabel(f'{n_d} deuda{"s" if n_d != 1 else ""}')
            d_lbl.setStyleSheet(f'color: rgba(197,160,89,0.7); font-size: 10px;')
            info.addWidget(d_lbl)

        ly.addLayout(info, 1)

        del_btn = QPushButton('✕')
        del_btn.setObjectName('deleteBtn')
        del_btn.setFixedSize(22, 22)
        del_btn.clicked.connect(lambda: on_delete(rid))
        ly.addWidget(del_btn, 0, Qt.AlignmentFlag.AlignTop)

        self.mousePressEvent = lambda e: on_click(rid) if e.button() == Qt.MouseButton.LeftButton else None


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Registro de Asesorías')
        self.resize(1440, 900)
        self.setMinimumSize(960, 600)

        self.records: list = []
        self.current: dict = empty_record()
        self._active_view: str = 'directorio'
        self._sidebar_visible: bool = True
        self._has_active_record: bool = False

        self._build_ui()
        self._load_data()

    # ── UI construction ───────────────────────────────────────────────────────

    def _build_ui(self):
        central = QWidget()
        central.setStyleSheet(f'background: {styles.BG_DARKEST};')
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Sidebar
        self._sidebar_frame = self._build_sidebar()
        root.addWidget(self._sidebar_frame)

        # Content area
        content = QWidget()
        content.setStyleSheet(f'background: {styles.BG_DARKEST};')
        content_ly = QVBoxLayout(content)
        content_ly.setContentsMargins(0, 0, 0, 0)
        content_ly.setSpacing(0)

        content_ly.addWidget(self._build_header())

        self._stack = QStackedWidget()
        self._view_dir   = DirectorioView()
        self._view_ficha = FichaView()
        self._view_mapa  = MapaView()
        self._view_proc  = ProcesoView()

        self._stack.addWidget(self._view_dir)   # 0
        self._stack.addWidget(self._view_ficha) # 1
        self._stack.addWidget(self._view_mapa)  # 2
        self._stack.addWidget(self._view_proc)  # 3
        content_ly.addWidget(self._stack, 1)

        root.addWidget(content, 1)

        # Connect view signals
        self._view_dir.record_open.connect(self._load_record)
        self._view_dir.record_deleted.connect(self._delete_record)
        self._view_dir.etapa_changed.connect(self._change_etapa)
        self._view_dir.new_record.connect(self._new_record)

        self._view_ficha.record_save.connect(self._save_record)
        self._view_mapa.record_save.connect(self._save_record)
        self._view_proc.record_save.connect(self._save_record)

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName('sidebar')
        sidebar.setFixedWidth(284)
        sidebar.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)

        ly = QVBoxLayout(sidebar)
        ly.setContentsMargins(0, 0, 0, 0)
        ly.setSpacing(0)

        # Header
        hdr = QFrame()
        hdr.setObjectName('sidebarHeader')
        hdr.setFixedHeight(68)
        hdr_ly = QHBoxLayout(hdr)
        hdr_ly.setContentsMargins(20, 0, 20, 0)

        icon = QLabel('👤')
        icon.setStyleSheet('font-size: 16px; background: transparent;')
        title = QLabel('DIRECTORIO')
        title.setStyleSheet(
            f'color: {styles.ACCENT}; font-size: 16px; font-style: italic; '
            f'font-family: Georgia, serif; letter-spacing: 1px; background: transparent;'
        )
        hdr_ly.addWidget(icon)
        hdr_ly.addWidget(title, 1)
        ly.addWidget(hdr)

        # Actions section
        actions = QWidget()
        actions.setStyleSheet(
            f'background: {styles.BG_DARK}; border-bottom: 1px solid {styles.BORDER};'
        )
        act_ly = QVBoxLayout(actions)
        act_ly.setContentsMargins(16, 16, 16, 16)
        act_ly.setSpacing(10)

        new_btn = QPushButton('+ NUEVO REGISTRO')
        new_btn.setObjectName('newClientBtn')
        new_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        new_btn.setFixedHeight(42)
        new_btn.clicked.connect(self._new_record)
        act_ly.addWidget(new_btn)

        self._refresh_btn = QPushButton('↻  ACTUALIZAR')
        self._refresh_btn.setObjectName('ghostBtn')
        self._refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._refresh_btn.setFixedHeight(34)
        self._refresh_btn.clicked.connect(self._load_data)
        act_ly.addWidget(self._refresh_btn)

        self._search = QLineEdit()
        self._search.setObjectName('searchField')
        self._search.setPlaceholderText('Buscar cliente...')
        self._search.textChanged.connect(self._apply_filters)
        act_ly.addWidget(self._search)

        self._filter_combo = QComboBox()
        self._filter_combo.addItem('Todas las etapas')
        for e in ETAPAS_CRM:
            self._filter_combo.addItem(e['label'], userData=e['id'])
        self._filter_combo.currentIndexChanged.connect(self._apply_filters)
        act_ly.addWidget(self._filter_combo)

        self._filter_info = QLabel('')
        self._filter_info.setStyleSheet(f'color: {styles.MUTED}; font-size: 10px; background: transparent;')
        act_ly.addWidget(self._filter_info)

        ly.addWidget(actions)

        # Client list
        list_scroll = QScrollArea()
        list_scroll.setWidgetResizable(True)
        list_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        list_scroll.setStyleSheet(f'QScrollArea {{ background: {styles.BG_DARK}; border: none; }}')

        self._list_widget = QWidget()
        self._list_widget.setStyleSheet(f'background: {styles.BG_DARK};')
        self._list_ly = QVBoxLayout(self._list_widget)
        self._list_ly.setContentsMargins(16, 16, 16, 16)
        self._list_ly.setSpacing(8)
        self._list_ly.addStretch()

        list_scroll.setWidget(self._list_widget)
        ly.addWidget(list_scroll, 1)

        return sidebar

    def _build_header(self) -> QFrame:
        header = QFrame()
        header.setObjectName('mainHeader')
        header.setFixedHeight(68)

        ly = QHBoxLayout(header)
        ly.setContentsMargins(16, 0, 24, 0)
        ly.setSpacing(12)

        # Sidebar toggle
        toggle_btn = QPushButton('☰')
        toggle_btn.setObjectName('ghostBtn')
        toggle_btn.setFixedSize(38, 38)
        toggle_btn.clicked.connect(self._toggle_sidebar)
        ly.addWidget(toggle_btn)

        # Tab container
        tab_frame = QFrame()
        tab_frame.setObjectName('tabContainer')
        tab_ly = QHBoxLayout(tab_frame)
        tab_ly.setContentsMargins(4, 4, 4, 4)
        tab_ly.setSpacing(2)

        self._tab_btns: dict[str, QPushButton] = {}
        tab_defs = [
            ('directorio', '⊞  DIRECTORIO'),
            ('ficha',       '📋  FICHA CLIENTE'),
            ('mapa',        '📊  MAPA DE DEUDAS'),
            ('proceso',     '⚖  PROCESO'),
        ]
        for key, label in tab_defs:
            btn = QPushButton(label)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setObjectName('tabBtnActive' if key == 'directorio' else 'tabBtn')
            btn.clicked.connect(lambda _, k=key: self._switch_view(k))
            self._tab_btns[key] = btn
            tab_ly.addWidget(btn)

        ly.addWidget(tab_frame)
        ly.addStretch()

        # Client name + expediente
        self._client_name_lbl = QLabel('')
        self._client_name_lbl.setStyleSheet(f'color: {styles.ACCENT}; font-size: 12px; font-weight: 600;')
        self._exp_lbl = QLabel('')
        self._exp_lbl.setStyleSheet(f'color: {styles.MUTED}; font-size: 12px; letter-spacing: 1px;')

        ly.addWidget(self._client_name_lbl)
        ly.addWidget(self._exp_lbl)

        # PDF export button
        self._pdf_btn = QPushButton('🖨  EXPORTAR PDF')
        self._pdf_btn.setObjectName('ghostBtn')
        self._pdf_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._pdf_btn.setFixedHeight(36)
        self._pdf_btn.setVisible(False)
        self._pdf_btn.clicked.connect(self._export_pdf)
        ly.addWidget(self._pdf_btn)

        return header

    # ── Navigation ────────────────────────────────────────────────────────────

    def _switch_view(self, view: str):
        if view in ('ficha', 'mapa', 'proceso') and not self._has_active_record:
            self._switch_view('directorio')
            return

        self._active_view = view
        idx = VIEWS.index(view)
        self._stack.setCurrentIndex(idx)

        for k, btn in self._tab_btns.items():
            btn.setObjectName('tabBtnActive' if k == view else 'tabBtn')
            btn.setStyle(btn.style())

    def _toggle_sidebar(self):
        self._sidebar_visible = not self._sidebar_visible
        self._sidebar_frame.setVisible(self._sidebar_visible)

    # ── Data operations ───────────────────────────────────────────────────────

    def _load_data(self):
        raw = load_records()
        self.records = [normalize_record(r) for r in raw]
        self._refresh_sidebar()
        self._view_dir.refresh(self.records, self.current.get('id', ''))

    def _new_record(self):
        self.current = empty_record()
        self._has_active_record = True
        self._update_header_info()
        self._view_ficha.load_record(self.current)
        self._view_mapa.load_record(self.current)
        self._view_proc.load_record(self.current)
        self._switch_view('ficha')
        self._refresh_sidebar()

    def _load_record(self, record_id: str):
        r = next((r for r in self.records if r['id'] == record_id), None)
        if not r:
            return
        self.current = dict(r)
        self._has_active_record = True
        self._update_header_info()
        self._view_ficha.load_record(self.current)
        self._view_mapa.load_record(self.current)
        self._view_proc.load_record(self.current)
        self._switch_view('ficha')
        self._refresh_sidebar()

    def _save_record(self, record: dict):
        self.current = record
        idx = next((i for i, r in enumerate(self.records) if r['id'] == record['id']), -1)
        if idx >= 0:
            self.records[idx] = record
        else:
            self.records.insert(0, record)
        save_record(record)
        self._update_header_info()
        self._refresh_sidebar()
        self._view_dir.refresh(self.records, self.current.get('id', ''))
        # Keep other views in sync
        if self._active_view == 'ficha':
            self._view_mapa.load_record(self.current)
            self._view_proc.load_record(self.current)
        elif self._active_view == 'mapa':
            self._view_ficha.load_record(self.current)
            self._view_proc.load_record(self.current)
        elif self._active_view == 'proceso':
            self._view_ficha.load_record(self.current)
            self._view_mapa.load_record(self.current)

    def _delete_record(self, record_id: str):
        reply = QMessageBox.question(
            self, 'Eliminar registro',
            '¿Está seguro de eliminar este registro?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        self.records = [r for r in self.records if r['id'] != record_id]
        delete_record(record_id)
        if self.current.get('id') == record_id:
            self.current = empty_record()
            self._has_active_record = False
            self._update_header_info()
            self._switch_view('directorio')
        self._refresh_sidebar()
        self._view_dir.refresh(self.records, self.current.get('id', ''))

    def _change_etapa(self, record_id: str, etapa: str):
        modified = None
        for r in self.records:
            if r['id'] == record_id:
                r['estadoCliente'] = etapa
                modified = r
        if self.current.get('id') == record_id:
            self.current['estadoCliente'] = etapa
        if modified:
            save_record(modified)
        self._refresh_sidebar()
        self._view_dir.refresh(self.records, self.current.get('id', ''))

    # ── Sidebar ───────────────────────────────────────────────────────────────

    def _refresh_sidebar(self, filtered: list = None):
        display = filtered if filtered is not None else self.records
        # Clear existing items (keep stretch at end)
        while self._list_ly.count() > 1:
            item = self._list_ly.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not display:
            empty_lbl = QLabel('No hay clientes guardados')
            empty_lbl.setStyleSheet(f'color: {styles.MUTED}; font-size: 12px;')
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._list_ly.insertWidget(0, empty_lbl)
            return

        current_id = self.current.get('id', '')
        for rec in display:
            item = SidebarItem(rec, rec['id'] == current_id, self._load_record, self._delete_record)
            self._list_ly.insertWidget(self._list_ly.count() - 1, item)

    def _apply_filters(self):
        query   = self._search.text().strip().lower()
        etapa   = self._filter_combo.currentData()
        result  = [
            r for r in self.records
            if (not query or query in r.get('nombre', '').lower())
            and (not etapa  or r.get('estadoCliente') == etapa)
        ]
        if query or etapa:
            self._filter_info.setText(
                f'{len(result)} resultado{"s" if len(result) != 1 else ""}'
            )
        else:
            self._filter_info.setText('')
        self._refresh_sidebar(result)

    # ── Header helpers ────────────────────────────────────────────────────────

    def _update_header_info(self):
        name = self.current.get('nombre', '').strip()
        self._client_name_lbl.setText(name)
        exp = self.current.get('id', '')
        self._exp_lbl.setText(f'EXPEDIENTE: {exp.split("-")[0].upper()}' if exp else '')
        self._pdf_btn.setVisible(bool(name))

    def _export_pdf(self):
        ok, msg = export_pdf(self.current)
        if not ok:
            QMessageBox.warning(self, 'Exportar PDF', msg)
