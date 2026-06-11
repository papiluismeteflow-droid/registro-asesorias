"""Vista de Proceso — audiencias y datos post-conciliación.

Comportamiento según etapa del cliente:
  - Flujo normal (todas las etapas excepto LIQUIDACIÓN DIRECTA):
      Sección 1 · DATOS DE AUDIENCIAS (8 paneles)
      Sección 2 · RESULTADO DE CONCILIACIÓN Y PROCESO JUDICIAL (incluye fecha fracaso)
  - LIQUIDACIÓN DIRECTA (va directo al juzgado desde Radicación, sin audiencias):
      Sección 1 · TRÁMITES Y ETAPAS (oculta — solo el banner informativo)
      Sección 2 · PROCESO JUDICIAL — LIQUIDACIÓN DIRECTA (sin fecha fracaso de conciliación)
"""
from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QPushButton,
    QLineEdit, QTextEdit,
    QHBoxLayout, QVBoxLayout, QScrollArea,
    QGridLayout, QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal
from models import empty_record
from widgets import make_section_title, make_field_label
import styles

# Todos los campos del proceso judicial
PROCESO_FIELDS = [
    ('fechaFracasoConciliacion', 'Fecha fracaso de la conciliación',  'date'),  # idx 0 — solo flujo normal
    ('radicado',                 'Radicado',                          'text'),
    ('fechaRepartoJuzgado',      'Fecha reparto juzgado',             'date'),
    ('juzgado',                  'Juzgado',                           'text'),
    ('fechaAdmisionJuzgado',     'Fecha admisión juzgado',            'date'),
    ('ciudad',                   'Ciudad',                            'text'),
    ('fechaAperturaLiquidacion', 'Fecha apertura de la liquidación',  'date'),
    ('liquidador',               'Liquidador',                        'text'),
]

LIQ_DIRECTA = 'LIQUIDACIÓN DIRECTA'


# ── Audiencia card ────────────────────────────────────────────────────────────

class AudienciaCard(QFrame):
    """Un panel de audiencia con fecha, notas y toggle 'No aplica'."""

    def __init__(self, idx: int, audiencia: dict, parent=None):
        super().__init__(parent)
        self._idx = idx
        self._no_aplica = audiencia.get('noAplica', False)
        self._rebuild(audiencia)

    def _rebuild(self, aud: dict):
        old = self.layout()
        if old:
            while old.count():
                item = old.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()

        self.setObjectName('audienciaCardDisabled' if self._no_aplica else 'audienciaCard')
        self.setStyle(self.style())

        ly = QVBoxLayout(self)
        ly.setContentsMargins(16, 12, 16, 12)
        ly.setSpacing(10)

        header_row = QHBoxLayout()
        header_row.setSpacing(8)

        label = QLabel(f'Audiencia N°{self._idx + 1}')
        label.setStyleSheet(f'color: {styles.ACCENT}; font-size: 10px; font-weight: 700; letter-spacing: 1px;')

        line = QFrame()
        line.setObjectName('hLine')
        line.setFixedHeight(1)
        line.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        self._date_edit = QLineEdit(aud.get('fecha', ''))
        self._date_edit.setPlaceholderText('AAAA-MM-DD')
        self._date_edit.setFixedWidth(130)
        self._date_edit.setVisible(not self._no_aplica)

        self._no_aplica_btn = QPushButton('No aplica')
        self._no_aplica_btn.setObjectName('noAplicaOn' if self._no_aplica else 'noAplicaOff')
        self._no_aplica_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._no_aplica_btn.setFixedHeight(28)
        self._no_aplica_btn.clicked.connect(self._toggle_no_aplica)

        header_row.addWidget(label)
        header_row.addWidget(line, 1)
        header_row.addWidget(self._date_edit)
        header_row.addWidget(self._no_aplica_btn)
        ly.addLayout(header_row)

        if not self._no_aplica:
            self._notes_edit = QTextEdit(aud.get('notas', ''))
            self._notes_edit.setPlaceholderText(
                'Descripción, acuerdos, observaciones de esta audiencia...'
            )
            self._notes_edit.setFixedHeight(70)
            ly.addWidget(self._notes_edit)
        else:
            self._notes_edit = None

    def _toggle_no_aplica(self):
        self._no_aplica = not self._no_aplica
        aud = self.get_data()
        aud['noAplica'] = self._no_aplica
        self._rebuild(aud)

    def get_data(self) -> dict:
        return {
            'fecha':    self._date_edit.text().strip() if self._date_edit else '',
            'notas':    self._notes_edit.toPlainText() if self._notes_edit else '',
            'noAplica': self._no_aplica,
        }


# ── Main view ─────────────────────────────────────────────────────────────────

class ProcesoView(QWidget):
    record_save = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._record: dict     = empty_record()
        self._aud_cards        = []
        self._proceso_inputs   = {}   # key -> (QLineEdit, na_btn, placeholder_frame)
        self._proceso_na       = {}   # key -> bool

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
        self._root_ly.setSpacing(24)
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

        self._save_btn = QPushButton('GUARDAR CLIENTE')
        self._save_btn.setObjectName('primaryBtn')
        self._save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._save_btn.setFixedHeight(44)
        self._save_btn.setMinimumWidth(220)
        self._save_btn.clicked.connect(self._on_save)

        footer_ly.addStretch()
        footer_ly.addWidget(self._save_btn)
        footer_ly.addStretch()
        outer.addWidget(footer)

        self._build()

    # ── Build ─────────────────────────────────────────────────────────────────

    def _build(self):
        # ── Sección 1a: Audiencias (flujo normal) ─────────────────────────────
        self._aud_card_frame = QFrame()
        self._aud_card_frame.setObjectName('card')
        aud_ly = QVBoxLayout(self._aud_card_frame)
        aud_ly.setContentsMargins(24, 24, 24, 24)
        aud_ly.setSpacing(12)

        aud_title_row = QHBoxLayout()
        aud_icon = QLabel('⚖')
        aud_icon.setStyleSheet(f'color: {styles.ACCENT}; font-size: 14px;')
        aud_title = make_section_title('DATOS DE AUDIENCIAS')
        aud_title_row.addWidget(aud_icon)
        aud_title_row.addWidget(aud_title)
        aud_title_row.addStretch()
        aud_ly.addLayout(aud_title_row)
        aud_ly.addSpacing(4)

        self._aud_container = aud_ly          # cards se insertan aquí
        self._root_ly.addWidget(self._aud_card_frame)

        # ── Sección 1b: Banner Liquidación Directa (camino corto) ─────────────
        self._liq_directa_banner = self._build_liq_directa_banner()
        self._liq_directa_banner.setVisible(False)
        self._root_ly.addWidget(self._liq_directa_banner)

        # ── Sección 2: Proceso Judicial ───────────────────────────────────────
        conc_card = QFrame()
        conc_card.setObjectName('card')
        conc_ly = QVBoxLayout(conc_card)
        conc_ly.setContentsMargins(24, 24, 24, 24)
        conc_ly.setSpacing(16)

        self._conc_title = make_section_title('RESULTADO DE CONCILIACIÓN Y PROCESO JUDICIAL')
        conc_ly.addWidget(self._conc_title)
        conc_ly.addSpacing(4)

        # Campo 0: fecha fracaso conciliación — solo flujo normal
        self._fracaso_widget = self._add_proceso_field(conc_ly, PROCESO_FIELDS[0], full_width=True)

        # Campos 1-6 en grilla 2 columnas
        grid_w = QWidget()
        grid_w.setStyleSheet('background: transparent;')
        grid = QGridLayout(grid_w)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(16)
        for i, fd in enumerate(PROCESO_FIELDS[1:-1]):
            self._add_proceso_field(grid, fd, row=i // 2, col=i % 2)
        conc_ly.addWidget(grid_w)

        # Último campo (liquidador) ancho completo
        self._add_proceso_field(conc_ly, PROCESO_FIELDS[-1], full_width=True)

        self._root_ly.addWidget(conc_card)
        self._root_ly.addStretch()

    def _build_liq_directa_banner(self) -> QFrame:
        """Banner informativo que reemplaza la sección de audiencias para Liquidación Directa."""
        banner = QFrame()
        banner.setStyleSheet(
            f'QFrame {{ background: {styles.BG_DARK}; border: 1px solid #06B6D4; border-radius: 12px; }}'
        )
        ly = QVBoxLayout(banner)
        ly.setContentsMargins(24, 20, 24, 20)
        ly.setSpacing(8)

        title_row = QHBoxLayout()
        icon = QLabel('⚡')
        icon.setStyleSheet('font-size: 18px; background: transparent;')
        title = QLabel('LIQUIDACIÓN DIRECTA — Proceso ante Juzgado')
        title.setStyleSheet(
            'color: #06B6D4; font-size: 11px; font-weight: 700; '
            'letter-spacing: 2px; background: transparent;'
        )
        title_row.addWidget(icon)
        title_row.addWidget(title)
        title_row.addStretch()
        ly.addLayout(title_row)

        desc = QLabel(
            'Este cliente va directamente al juzgado desde Radicación. '
            'No pasa por audiencias de conciliación ni fracaso de negociación.\n'
            'Registra Radicado, Juzgado, Apertura de Liquidación y Liquidador en la sección de abajo.'
        )
        desc.setStyleSheet(
            f'color: {styles.MUTED}; font-size: 12px; background: transparent;'
        )
        desc.setWordWrap(True)
        ly.addWidget(desc)

        return banner

    def _add_proceso_field(self, parent, field_def: tuple, full_width=False, row=0, col=0) -> QWidget:
        """Crea un campo de proceso con label + input + toggle 'No aplica'. Retorna el wrapper."""
        key, label, ftype = field_def

        wrapper = QWidget()
        wrapper.setStyleSheet('background: transparent;')
        wly = QVBoxLayout(wrapper)
        wly.setContentsMargins(0, 0, 0, 0)
        wly.setSpacing(6)

        lbl_row = QHBoxLayout()
        lbl_row.setContentsMargins(0, 0, 0, 0)
        lbl = make_field_label(label)
        na_btn = QPushButton('No aplica')
        na_btn.setObjectName('noAplicaOff')
        na_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        na_btn.setFixedHeight(26)
        na_btn.clicked.connect(lambda _, k=key: self._toggle_proceso_na(k))

        lbl_row.addWidget(lbl, 1)
        lbl_row.addWidget(na_btn)
        wly.addLayout(lbl_row)

        inp = QLineEdit()
        inp.setPlaceholderText('AAAA-MM-DD' if ftype == 'date' else f'{label}...')

        placeholder = QFrame()
        placeholder.setObjectName('noAplicaPlaceholder')
        placeholder.setFixedHeight(42)
        ph_ly = QHBoxLayout(placeholder)
        ph_lbl = QLabel('No aplica')
        ph_lbl.setStyleSheet(f'color: {styles.MUTED}; font-style: italic; font-size: 13px;')
        ph_ly.addWidget(ph_lbl)
        placeholder.setVisible(False)

        wly.addWidget(inp)
        wly.addWidget(placeholder)

        self._proceso_inputs[key] = (inp, na_btn, placeholder)
        self._proceso_na[key] = False

        if isinstance(parent, QGridLayout):
            parent.addWidget(wrapper, row, col)
        else:
            parent.addWidget(wrapper)

        return wrapper

    def _toggle_proceso_na(self, key: str):
        current = self._proceso_na.get(key, False)
        new_val = not current
        self._proceso_na[key] = new_val
        inp, na_btn, placeholder = self._proceso_inputs[key]
        na_btn.setObjectName('noAplicaOn' if new_val else 'noAplicaOff')
        na_btn.setStyle(na_btn.style())
        inp.setVisible(not new_val)
        placeholder.setVisible(new_val)
        if new_val:
            inp.clear()

    # ── Public API ────────────────────────────────────────────────────────────

    def load_record(self, record: dict):
        self._record = record
        is_liq_directa = record.get('estadoCliente') == LIQ_DIRECTA
        proceso = record.get('proceso') or {}
        na_map  = proceso.get('noAplica') or {}

        # ── Adaptar layout según tipo de proceso ──────────────────────────────
        self._aud_card_frame.setVisible(not is_liq_directa)
        self._liq_directa_banner.setVisible(is_liq_directa)

        # Ocultar "Fecha fracaso de conciliación" para Liquidación Directa
        self._fracaso_widget.setVisible(not is_liq_directa)

        # Título de la sección judicial
        if is_liq_directa:
            self._conc_title.setText('PROCESO JUDICIAL — LIQUIDACIÓN DIRECTA')
        else:
            self._conc_title.setText('RESULTADO DE CONCILIACIÓN Y PROCESO JUDICIAL')

        # ── Audiencias (solo flujo normal) ────────────────────────────────────
        self._aud_cards.clear()
        auds = proceso.get('audiencias') or []

        while self._aud_container.count() > 2:
            item = self._aud_container.takeAt(2)
            if item.widget():
                item.widget().deleteLater()

        if not is_liq_directa:
            for i, aud in enumerate(auds):
                card = AudienciaCard(i, aud)
                self._aud_cards.append(card)
                self._aud_container.addWidget(card)

        # ── Campos de proceso judicial ────────────────────────────────────────
        for key, (inp, na_btn, placeholder) in self._proceso_inputs.items():
            is_na = bool(na_map.get(key, False))
            self._proceso_na[key] = is_na
            inp.setText(proceso.get(key, '') or '')
            inp.setVisible(not is_na)
            placeholder.setVisible(is_na)
            na_btn.setObjectName('noAplicaOn' if is_na else 'noAplicaOff')
            na_btn.setStyle(na_btn.style())

        self._reset_save_btn()

    def _collect(self) -> dict:
        r = dict(self._record)
        proceso = dict(self._record.get('proceso') or {})

        proceso['audiencias'] = [card.get_data() for card in self._aud_cards]

        na_map = {}
        for key, (inp, _, placeholder) in self._proceso_inputs.items():
            is_na = self._proceso_na.get(key, False)
            na_map[key] = is_na
            proceso[key] = '' if is_na else inp.text().strip()

        proceso['noAplica'] = na_map
        r['proceso'] = proceso
        return r

    def _on_save(self):
        self._record = self._collect()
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
