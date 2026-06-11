"""Ficha de cliente — datos personales, financieros y legales."""
from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QPushButton,
    QLineEdit, QTextEdit, QComboBox,
    QHBoxLayout, QVBoxLayout, QScrollArea,
    QGridLayout, QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal
from models import ETAPAS_CRM, empty_record
from widgets import ToggleGroup, make_section_title, make_field_label, Card
import styles


class FichaView(QWidget):
    """Three-column form for client data."""
    record_save = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._record: dict = empty_record()

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Scrollable form area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        root = QWidget()
        root.setStyleSheet(f'background: {styles.BG_DARKEST};')
        self._ly = QVBoxLayout(root)
        self._ly.setContentsMargins(32, 28, 32, 16)
        self._ly.setSpacing(24)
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
        # 3-column grid
        grid_w = QWidget()
        grid_w.setStyleSheet(f'background: transparent;')
        grid = QHBoxLayout(grid_w)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(24)

        grid.addWidget(self._col_generales(), 1)
        grid.addWidget(self._col_financiera(), 1)
        grid.addWidget(self._col_legal(),      1)

        self._ly.addWidget(grid_w)
        self._ly.addStretch()

    # ── Column 1: Datos Generales ─────────────────────────────────────────────

    def _col_generales(self) -> QFrame:
        card = Card()
        ly = card.layout()

        ly.addWidget(make_section_title('DATOS GENERALES'))
        ly.addSpacing(16)

        # Fecha
        ly.addWidget(make_field_label('Fecha de Asesoría'))
        self._fecha = QLineEdit()
        self._fecha.setPlaceholderText('AAAA-MM-DD')
        ly.addWidget(self._fecha)
        ly.addSpacing(14)

        # Modalidad toggle
        ly.addWidget(make_field_label('Modalidad'))
        self._modalidad = ToggleGroup(['PRESENCIAL', 'VIRTUAL'], 'PRESENCIAL')
        ly.addWidget(self._modalidad)
        ly.addSpacing(20)

        ly.addWidget(self._make_accent_label('INFORMACIÓN PERSONAL'))
        ly.addSpacing(16)

        # Nombre
        ly.addWidget(make_field_label('Nombre Completo'))
        self._nombre = QLineEdit()
        self._nombre.setPlaceholderText('Ej. Roberto Jiménez')
        ly.addWidget(self._nombre)
        ly.addSpacing(14)

        # Edad + Estado Civil
        row_w = QWidget()
        row_w.setStyleSheet('background: transparent;')
        row = QHBoxLayout(row_w)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(12)

        edad_col = QVBoxLayout()
        edad_col.setSpacing(6)
        edad_col.addWidget(make_field_label('Edad'))
        self._edad = QLineEdit()
        self._edad.setPlaceholderText('35')
        edad_col.addWidget(self._edad)
        row.addLayout(edad_col)

        civil_col = QVBoxLayout()
        civil_col.setSpacing(6)
        civil_col.addWidget(make_field_label('Estado Civil'))
        self._estado_civil = QComboBox()
        self._estado_civil.addItems([
            '', 'SOLTERO/A', 'CASADO/A', 'UNIÓN LIBRE', 'DIVORCIADO/A', 'VIUDO/A'
        ])
        civil_col.addWidget(self._estado_civil)
        row.addLayout(civil_col)

        ly.addWidget(row_w)
        ly.addSpacing(14)

        # Profesión
        ly.addWidget(make_field_label('Profesión / Ocupación'))
        self._profesion = QLineEdit()
        self._profesion.setPlaceholderText('Ej. Ingeniero de Software')
        ly.addWidget(self._profesion)
        ly.addStretch()

        return card

    # ── Column 2: Situación Financiera ────────────────────────────────────────

    def _col_financiera(self) -> QFrame:
        card = Card()
        ly = card.layout()

        ly.addWidget(make_section_title('SITUACIÓN FINANCIERA'))
        ly.addSpacing(16)

        ly.addWidget(make_field_label('Ingresos Mensuales'))
        self._ingresos = QLineEdit()
        self._ingresos.setPlaceholderText('$ 4.500.000')
        ly.addWidget(self._ingresos)
        ly.addSpacing(14)

        ly.addWidget(make_field_label('Gastos Fijos'))
        self._gastos = QLineEdit()
        self._gastos.setPlaceholderText('$ 2.200.000')
        ly.addWidget(self._gastos)
        ly.addSpacing(14)

        ly.addWidget(make_field_label('Acreencias (Deudas Totales)'))
        self._acreencias = QTextEdit()
        self._acreencias.setPlaceholderText('Detalle de deudas...')
        self._acreencias.setFixedHeight(80)
        self._acreencias.setStyleSheet(
            f'QTextEdit {{ border-color: rgba(97,33,33,0.8); }}'
            f'QTextEdit:focus {{ border-color: {styles.RED}; }}'
        )
        ly.addWidget(self._acreencias)
        ly.addSpacing(14)

        ly.addWidget(make_field_label('Bienes / Activos'))
        self._bienes = QTextEdit()
        self._bienes.setPlaceholderText('Vehículo sedan 2022, Apartamento en zona norte...')
        self._bienes.setFixedHeight(80)
        ly.addWidget(self._bienes)
        ly.addSpacing(14)

        ly.addWidget(make_field_label('¿Fin Social? (Insolvencia)'))
        self._fin_social = ToggleGroup(['SÍ', 'NO'], 'NO')
        ly.addWidget(self._fin_social)
        ly.addStretch()

        return card

    # ── Column 3: Legal ───────────────────────────────────────────────────────

    def _col_legal(self) -> QFrame:
        card = Card()
        ly = card.layout()

        ly.addWidget(make_section_title('SITUACIÓN LEGAL'))
        ly.addSpacing(16)

        ly.addWidget(make_field_label('Procesos Ejecutivos / Demandas'))
        self._procesos = QTextEdit()
        self._procesos.setPlaceholderText('Describa procesos legales activos...')
        self._procesos.setFixedHeight(90)
        ly.addWidget(self._procesos)
        ly.addSpacing(20)

        ly.addWidget(self._make_accent_label('EVALUACIÓN PROFESIONAL'))
        ly.addSpacing(16)

        ly.addWidget(make_field_label('Diagnóstico Inicial'))
        self._diagnostico = QTextEdit()
        self._diagnostico.setPlaceholderText('Análisis técnico de la capacidad de pago...')
        self._diagnostico.setFixedHeight(110)
        ly.addWidget(self._diagnostico)
        ly.addSpacing(14)

        ly.addWidget(make_field_label('Estado del Cliente'))
        self._estado_cliente = QComboBox()
        self._estado_cliente.addItem('Seleccione etapa...')
        for e in ETAPAS_CRM:
            self._estado_cliente.addItem(e['label'], userData=e['id'])
        ly.addWidget(self._estado_cliente)

        ly.addSpacing(16)
        badge = QLabel('PROCESANDO ANÁLISIS V1.0')
        badge.setStyleSheet(
            f'color: {styles.ACCENT}; background: rgba(197,160,89,0.1); '
            f'border-radius: 4px; padding: 3px 8px; font-size: 10px; font-weight: 700;'
        )
        badge.setFixedHeight(24)
        ly.addWidget(badge)
        ly.addStretch()

        return card

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _make_accent_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName('accentTitle')
        return lbl

    # ── Public API ────────────────────────────────────────────────────────────

    def load_record(self, record: dict):
        self._record = record
        self._fecha.setText(record.get('fecha', ''))
        self._modalidad.set_value(record.get('tipoAsesoria', 'PRESENCIAL'))
        self._nombre.setText(record.get('nombre', ''))
        self._edad.setText(record.get('edad', ''))
        self._estado_civil.setCurrentText(record.get('estadoCivil', ''))
        self._profesion.setText(record.get('profesion', ''))
        self._ingresos.setText(record.get('ingresos', ''))
        self._gastos.setText(record.get('gastosFijos', ''))
        self._acreencias.setPlainText(record.get('acreencias', ''))
        self._bienes.setPlainText(record.get('bienes', ''))
        self._fin_social.set_value(record.get('finSocial', 'NO'))
        self._procesos.setPlainText(record.get('procesosEjecutivos', ''))
        self._diagnostico.setPlainText(record.get('diagnostico', ''))

        # Set estado cliente
        estado = record.get('estadoCliente', '')
        found = False
        for i in range(self._estado_cliente.count()):
            if self._estado_cliente.itemData(i) == estado:
                self._estado_cliente.setCurrentIndex(i)
                found = True
                break
        if not found:
            self._estado_cliente.setCurrentIndex(0)

        self._reset_save_btn()

    def _collect(self) -> dict:
        """Read all fields and return updated record dict."""
        r = dict(self._record)
        r['fecha']             = self._fecha.text().strip()
        r['tipoAsesoria']      = self._modalidad.value()
        r['nombre']            = self._nombre.text().strip()
        r['edad']              = self._edad.text().strip()
        r['estadoCivil']       = self._estado_civil.currentText()
        r['profesion']         = self._profesion.text().strip()
        r['ingresos']          = self._ingresos.text().strip()
        r['gastosFijos']       = self._gastos.text().strip()
        r['acreencias']        = self._acreencias.toPlainText()
        r['bienes']            = self._bienes.toPlainText()
        r['finSocial']         = self._fin_social.value()
        r['procesosEjecutivos'] = self._procesos.toPlainText()
        r['diagnostico']       = self._diagnostico.toPlainText()

        idx = self._estado_cliente.currentIndex()
        if idx > 0:
            r['estadoCliente'] = self._estado_cliente.itemData(idx) or ''
        else:
            r['estadoCliente'] = ''

        return r

    def _on_save(self):
        if not self._nombre.text().strip():
            self._nombre.setFocus()
            self._nombre.setStyleSheet(
                f'QLineEdit {{ border-color: {styles.RED}; background: {styles.BG_MEDIUM}; '
                f'border-radius: 6px; padding: 8px 10px; color: {styles.TEXT}; font-size: 13px; }}'
            )
            return
        self._nombre.setStyleSheet('')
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
