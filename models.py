import uuid
from datetime import date

TIPOS_DEUDA = [
    'Tarjeta de crédito', 'Crédito libre inversión',
    'Hipotecario', 'Vehículo', 'Libranza', 'Otro',
]

ESTADOS_DEUDA = [
    'Al día', 'En mora', 'En cobro jurídico',
    'En acuerdo de pago', 'Castigada',
]

ETAPAS_CRM = [
    # ── Flujo normal ──────────────────────────────────────────────────────────
    {'id': 'ASESORÍA INICIAL',        'label': 'Asesoría Inicial',        'color': '#8B5CF6', 'bg': '#1E1730'},
    {'id': 'ENTREGA DE DOCUMENTOS',   'label': 'Entrega de Documentos',   'color': '#3B82F6', 'bg': '#132034'},
    {'id': 'RADICACIÓN',              'label': 'Radicación',              'color': '#EAB308', 'bg': '#241E0B'},
    {'id': 'AUDIENCIA',               'label': 'Audiencia',               'color': '#F97316', 'bg': '#271508'},
    {'id': 'TRÁMITE DE NEGOCIACIÓN',  'label': 'Trámite de Negociación',  'color': '#10B981', 'bg': '#0B201A'},
    {'id': 'FRACASO DE NEGOCIACIÓN',  'label': 'Fracaso de Negociación',  'color': '#EF4444', 'bg': '#200C0C'},
    {'id': 'LIQUIDACIÓN PATRIMONIAL', 'label': 'Liquidación Patrimonial', 'color': '#6366F1', 'bg': '#12123A'},
    # ── Camino corto: va directo al juzgado desde Radicación ─────────────────
    {'id': 'LIQUIDACIÓN DIRECTA',     'label': 'Liquidación Directa',     'color': '#06B6D4', 'bg': '#0B2A31'},
]

ETAPA_IDS = [e['id'] for e in ETAPAS_CRM]

# Etapas del flujo normal (con audiencias y conciliación)
ETAPAS_FLUJO_NORMAL = {e['id'] for e in ETAPAS_CRM if e['id'] != 'LIQUIDACIÓN DIRECTA'}

ESTADO_COLOR = {
    'Al día':             '#34c759',
    'En mora':            '#EAB308',
    'En cobro jurídico':  '#F97316',
    'En acuerdo de pago': '#3B82F6',
    'Castigada':          '#ff4444',
}


# ── Factories ────────────────────────────────────────────────────────────────

def empty_audiencias():
    return [{'fecha': '', 'notas': '', 'noAplica': False} for _ in range(8)]


def empty_proceso():
    return {
        'audiencias':               empty_audiencias(),
        'fechaFracasoConciliacion': '',
        'radicado':                 '',
        'fechaRepartoJuzgado':      '',
        'juzgado':                  '',
        'fechaAdmisionJuzgado':     '',
        'ciudad':                   '',
        'fechaAperturaLiquidacion': '',
        'liquidador':               '',
        'noAplica':                 {},
    }


def empty_record():
    return {
        'id':                str(uuid.uuid4()),
        'fecha':             date.today().isoformat(),
        'tipoAsesoria':      'PRESENCIAL',
        'nombre':            '',
        'edad':              '',
        'profesion':         '',
        'estadoCivil':       '',
        'ingresos':          '',
        'gastosFijos':       '',
        'acreencias':        '',
        'bienes':            '',
        'finSocial':         'NO',
        'procesosEjecutivos': '',
        'diagnostico':       '',
        'estadoCliente':     '',
        'deudas':            [],
        'proceso':           empty_proceso(),
    }


def empty_deuda():
    return {
        'id':                   str(uuid.uuid4()),
        'acreedor':             '',
        'tipo':                 '',
        'saldoCapital':         '',
        'tasaMensual':          '',
        'cuotaMinima':          '',
        'diasMora':             '',
        'estado':               '',
        'bienAsociado':         '',
        'reportadoDatacredito': 'NO',
    }


def normalize_record(r: dict) -> dict:
    base = empty_record()
    result = {**base, **r}
    p_base = empty_proceso()
    p_raw  = r.get('proceso') or {}
    proceso = {**p_base, **p_raw}
    auds = proceso.get('audiencias') or []
    while len(auds) < 8:
        auds.append({'fecha': '', 'notas': '', 'noAplica': False})
    proceso['audiencias'] = [
        {
            'fecha':    a.get('fecha', ''),
            'notas':    a.get('notas', ''),
            'noAplica': bool(a.get('noAplica', False)),
        }
        for a in auds[:8]
    ]
    proceso['noAplica'] = proceso.get('noAplica') or {}
    result['proceso'] = proceso
    result['deudas']  = list(r.get('deudas') or [])
    return result


# ── Helpers ──────────────────────────────────────────────────────────────────

def parse_num(s) -> float:
    try:
        cleaned = ''.join(c for c in str(s) if c.isdigit() or c in '.-')
        return float(cleaned) if cleaned else 0.0
    except Exception:
        return 0.0


def format_cop(n: float) -> str:
    if n == 0:
        return '$ 0'
    try:
        return '$ {:,.0f}'.format(n).replace(',', '.')
    except Exception:
        return '$ 0'
