"""Generate a print-ready HTML report and open it in the system browser."""
import os
import tempfile
import webbrowser
from models import format_cop, parse_num, TIPOS_DEUDA, ESTADOS_DEUDA


def export_pdf(record: dict):
    if not record.get('nombre', '').strip():
        return False, 'Guarda la ficha del cliente antes de exportar.'
    html = _generate_html(record)
    with tempfile.NamedTemporaryFile(
        mode='w', suffix='.html', delete=False, encoding='utf-8'
    ) as f:
        f.write(html)
        path = f.name
    webbrowser.open(f'file://{path}')
    return True, ''


def _generate_html(record: dict) -> str:
    d = record.get('deudas') or []
    deuda_total  = sum(parse_num(x.get('saldoCapital', '0')) for x in d)
    cuota_total  = sum(parse_num(x.get('cuotaMinima', '0')) for x in d)
    en_mora      = sum(1 for x in d if parse_num(x.get('diasMora', '0')) > 0)
    datacredito  = sum(1 for x in d if x.get('reportadoDatacredito') == 'SI')

    por_tipo = [
        {
            'tipo':     t,
            'cantidad': sum(1 for x in d if x.get('tipo') == t),
            'saldo':    sum(parse_num(x.get('saldoCapital', '0')) for x in d if x.get('tipo') == t),
            'cuota':    sum(parse_num(x.get('cuotaMinima', '0')) for x in d if x.get('tipo') == t),
        }
        for t in TIPOS_DEUDA
    ]
    por_estado = [
        {
            'estado':   s,
            'cantidad': sum(1 for x in d if x.get('estado') == s),
            'saldo':    sum(parse_num(x.get('saldoCapital', '0')) for x in d if x.get('estado') == s),
            'cuota':    sum(parse_num(x.get('cuotaMinima', '0')) for x in d if x.get('estado') == s),
        }
        for s in ESTADOS_DEUDA
    ]

    # ── Debt table rows ───────────────────────────────────────────────────────
    if not d:
        rows_html = '<tr><td colspan="9" style="text-align:center;padding:20px;color:#888;">Sin deudas registradas</td></tr>'
    else:
        rows_html = ''.join(
            f'''<tr style="background:{'#fff' if i % 2 == 0 else '#f9f9f9'}">
              <td>{x.get('acreedor') or '—'}</td>
              <td>{x.get('tipo') or '—'}</td>
              <td style="text-align:right">{format_cop(parse_num(x.get('saldoCapital', '0')))}</td>
              <td style="text-align:right">{(x.get('tasaMensual') or '—') + ('%' if x.get('tasaMensual') else '')}</td>
              <td style="text-align:right">{format_cop(parse_num(x.get('cuotaMinima', '0')))}</td>
              <td style="text-align:right">{x.get('diasMora') or '0'}</td>
              <td>{x.get('estado') or '—'}</td>
              <td>{x.get('bienAsociado') or 'Ninguno'}</td>
              <td style="text-align:center">{x.get('reportadoDatacredito', 'NO')}</td>
            </tr>'''
            for i, x in enumerate(d)
        )
        rows_html += f'''<tr style="background:#f0ede6;font-weight:700;border-top:2px solid #C5A059">
          <td colspan="2">TOTALES</td>
          <td style="text-align:right">{format_cop(deuda_total)}</td>
          <td></td>
          <td style="text-align:right">{format_cop(cuota_total)}</td>
          <td colspan="4"></td>
        </tr>'''

    tipo_rows = ''.join(
        f'<tr><td>{r["tipo"]}</td><td style="text-align:center">{r["cantidad"]}</td>'
        f'<td style="text-align:right">{format_cop(r["saldo"])}</td>'
        f'<td style="text-align:right">{format_cop(r["cuota"])}</td></tr>'
        for r in por_tipo if r['cantidad'] > 0
    ) or '<tr><td colspan="4" style="color:#888;text-align:center">Sin datos</td></tr>'

    estado_rows = ''.join(
        f'<tr><td>{r["estado"]}</td><td style="text-align:center">{r["cantidad"]}</td>'
        f'<td style="text-align:right">{format_cop(r["saldo"])}</td>'
        f'<td style="text-align:right">{format_cop(r["cuota"])}</td></tr>'
        for r in por_estado if r['cantidad'] > 0
    ) or '<tr><td colspan="4" style="color:#888;text-align:center">Sin datos</td></tr>'

    exp_id = record.get('id', '').split('-')[0].upper()

    deudas_section = ''
    if d:
        deudas_section = f'''
  <div class="section">
    <div class="section-title">Panel de Control — Mapa de Deudas</div>
    <div class="panel-grid">
      <div class="stat-box"><div class="stat-label">Deuda Total Capital</div><div class="stat-value big">{format_cop(deuda_total)}</div></div>
      <div class="stat-box"><div class="stat-label">Cuota Mensual Total</div><div class="stat-value">{format_cop(cuota_total)}</div></div>
      <div class="stat-box"><div class="stat-label">N° de Deudas</div><div class="stat-value">{len(d)}</div></div>
      <div class="stat-box"><div class="stat-label">En Mora / Castigadas</div>
        <div class="stat-value {'alert' if en_mora > 0 else ''}">{en_mora}</div>
        <div style="font-size:9px;color:#888;margin-top:2px">{datacredito} en Datacrédito</div>
      </div>
    </div>
    <div class="tables-grid">
      <table><thead><tr><th>Tipo de Deuda</th><th style="text-align:right">Cant.</th>
        <th style="text-align:right">Saldo Capital</th><th style="text-align:right">Cuota</th></tr></thead>
        <tbody>{tipo_rows}</tbody></table>
      <table><thead><tr><th>Estado</th><th style="text-align:right">Cant.</th>
        <th style="text-align:right">Saldo Capital</th><th style="text-align:right">Cuota</th></tr></thead>
        <tbody>{estado_rows}</tbody></table>
    </div>
  </div>
  <div class="section">
    <div class="section-title">Registro Detallado de Deudas</div>
    <table class="debt-table"><thead><tr>
      <th>Acreedor</th><th>Tipo</th><th style="text-align:right">Saldo Capital</th>
      <th style="text-align:right">Tasa %</th><th style="text-align:right">Cuota Mínima</th>
      <th style="text-align:right">Días Mora</th><th>Estado</th><th>Bien Asociado</th>
      <th style="text-align:center">Datacrédito</th>
    </tr></thead><tbody>{rows_html}</tbody></table>
  </div>'''

    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>Reporte de Asesoría — {record.get("nombre", "")}</title>
<style>
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{font-family:Georgia,serif;color:#1a1a1a;background:#fff;font-size:11px}}
  .page{{max-width:900px;margin:0 auto;padding:40px}}
  .header{{border-bottom:3px solid #C5A059;padding-bottom:16px;margin-bottom:24px;display:flex;justify-content:space-between;align-items:flex-end}}
  .header-title{{font-size:22px;font-weight:bold;letter-spacing:3px;text-transform:uppercase}}
  .header-sub{{font-size:11px;color:#888;margin-top:4px;letter-spacing:1px}}
  .header-meta{{text-align:right;font-size:10px;color:#888;line-height:1.6}}
  .section{{margin-bottom:24px}}
  .section-title{{font-size:9px;text-transform:uppercase;letter-spacing:2px;color:#C5A059;border-bottom:1px solid #e0d8c8;padding-bottom:6px;margin-bottom:12px;font-family:Arial,sans-serif;font-weight:700}}
  .grid2{{display:grid;grid-template-columns:1fr 1fr;gap:20px}}
  .grid3{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px}}
  .field{{margin-bottom:10px}}
  .field-label{{font-size:8px;text-transform:uppercase;letter-spacing:1px;color:#888;font-family:Arial,sans-serif;margin-bottom:2px}}
  .field-value{{font-size:12px;color:#1a1a1a;border-bottom:1px solid #e5e5e5;padding-bottom:3px;min-height:18px}}
  .text-area-value{{font-size:11px;color:#1a1a1a;border:1px solid #e5e5e5;border-radius:4px;padding:6px 8px;min-height:36px;background:#faf8f4;white-space:pre-wrap}}
  .panel-grid{{display:grid;grid-template-columns:2fr 1fr 1fr 1fr;gap:12px;margin-bottom:16px}}
  .stat-box{{border:1px solid #e0d8c8;border-radius:6px;padding:12px;background:#faf8f4}}
  .stat-label{{font-size:8px;text-transform:uppercase;letter-spacing:1px;color:#888;font-family:Arial,sans-serif;margin-bottom:4px}}
  .stat-value{{font-size:18px;font-weight:bold;color:#1a1a1a}}
  .stat-value.big{{font-size:22px;color:#C5A059}}
  .stat-value.alert{{color:#cc3333}}
  .tables-grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:20px}}
  table{{width:100%;border-collapse:collapse;font-size:10px;font-family:Arial,sans-serif}}
  thead tr{{background:#f0ede6}}
  th{{text-align:left;padding:6px 8px;font-size:8px;text-transform:uppercase;letter-spacing:.5px;color:#555;font-weight:700;border-bottom:1px solid #d0c8b8}}
  td{{padding:5px 8px;border-bottom:1px solid #eee;color:#1a1a1a;vertical-align:middle}}
  .debt-table th,.debt-table td{{padding:4px 6px}}
  .footer{{margin-top:32px;border-top:1px solid #e0d8c8;padding-top:12px;display:flex;justify-content:space-between;font-size:9px;color:#aaa;font-family:Arial,sans-serif}}
  @media print{{body{{font-size:10px}}.page{{padding:20px}}}}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <div>
      <div class="header-title">Reporte de Asesoría</div>
      <div class="header-sub">EXPEDIENTE: {exp_id} &nbsp;·&nbsp; {record.get("tipoAsesoria", "")}</div>
    </div>
    <div class="header-meta">
      Fecha de asesoría: <strong>{record.get("fecha", "")}</strong><br>
      Generado con Registro de Asesorías Desktop
    </div>
  </div>

  <div class="section">
    <div class="section-title">Información Personal</div>
    <div class="grid3">
      <div class="field"><div class="field-label">Nombre Completo</div><div class="field-value">{record.get("nombre") or "—"}</div></div>
      <div class="field"><div class="field-label">Edad</div><div class="field-value">{record.get("edad") or "—"}</div></div>
      <div class="field"><div class="field-label">Estado Civil</div><div class="field-value">{record.get("estadoCivil") or "—"}</div></div>
      <div class="field"><div class="field-label">Profesión / Ocupación</div><div class="field-value">{record.get("profesion") or "—"}</div></div>
      <div class="field"><div class="field-label">Ingresos Mensuales</div><div class="field-value">{record.get("ingresos") or "—"}</div></div>
      <div class="field"><div class="field-label">Gastos Fijos</div><div class="field-value">{record.get("gastosFijos") or "—"}</div></div>
    </div>
    <div class="grid2" style="margin-top:8px">
      <div class="field"><div class="field-label">Bienes / Activos</div><div class="text-area-value">{record.get("bienes") or "—"}</div></div>
      <div class="field"><div class="field-label">Acreencias</div><div class="text-area-value">{record.get("acreencias") or "—"}</div></div>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Situación Legal y Evaluación</div>
    <div class="grid2">
      <div class="field"><div class="field-label">Procesos Ejecutivos / Demandas</div><div class="text-area-value">{record.get("procesosEjecutivos") or "—"}</div></div>
      <div class="field"><div class="field-label">Diagnóstico Inicial</div><div class="text-area-value">{record.get("diagnostico") or "—"}</div></div>
    </div>
    <div class="grid3" style="margin-top:8px">
      <div class="field"><div class="field-label">Estado del Cliente</div><div class="field-value"><strong>{record.get("estadoCliente") or "—"}</strong></div></div>
      <div class="field"><div class="field-label">¿Fin Social? (Insolvencia)</div><div class="field-value">{record.get("finSocial", "NO")}</div></div>
    </div>
  </div>

  {deudas_section}

  <div class="footer">
    <span>Documento confidencial — uso exclusivo del asesor</span>
    <span>Registro de Asesorías Desktop</span>
  </div>
</div>
<script>window.onload = () => {{ window.print(); }}</script>
</body>
</html>'''
