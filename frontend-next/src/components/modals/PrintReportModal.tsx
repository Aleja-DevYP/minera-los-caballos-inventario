'use client';
import React, { useRef } from 'react';
import { X, Printer } from 'lucide-react';
import { Product, Entry, Exit, DashboardStats } from '@/types';
import { formatCurrency, formatNumber, formatDate } from '@/lib/utils';

interface PrintReportModalProps {
  isOpen: boolean;
  onClose: () => void;
  reportType: 'inventory' | 'entries' | 'exits' | 'dashboard' | null;
  products: Product[];
  entries: Entry[];
  exits: Exit[];
  stats: DashboardStats | null;
  userFullName?: string;
}

export const PrintReportModal: React.FC<PrintReportModalProps> = ({
  isOpen,
  onClose,
  reportType,
  products,
  entries,
  exits,
  stats,
  userFullName = 'Ing. Carlos Zorrilla'
}) => {
  const printableRef = useRef<HTMLDivElement>(null);

  if (!isOpen || !reportType) return null;

  const now = new Date();
  const dateStr = now.toLocaleDateString('es-VE') + ' ' + now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

  let title = 'INFORME GENERAL';
  let subtitle = '';

  if (reportType === 'inventory') {
    title = 'INFORME GENERAL DE INVENTARIO Y COSTEO PMP';
    subtitle = `Catálogo Maestro: ${products.length} Materiales | Valuación Oficial en USD`;
  } else if (reportType === 'entries') {
    title = 'REPORTE CONSOLIDADO DE ENTRADAS Y COMPRAS';
    subtitle = `Total Registros: ${entries.length} Vales de Entrada y Carga Directa`;
  } else if (reportType === 'exits') {
    title = 'REPORTE CONSOLIDADO DE DESPACHOS Y SALIDAS';
    subtitle = `Total Registros: ${exits.length} Vales de Despacho a Frentes Mineros`;
  } else if (reportType === 'dashboard') {
    title = 'INFORME EJECUTIVO DE CONTROL DE INVENTARIO Y COSTOS';
    subtitle = 'Resumen Ejecutivo de Indicadores Clave de Gestión (KPIs)';
  }

  const handlePrint = () => {
    if (!printableRef.current) return;
    const content = printableRef.current.innerHTML;
    const printWin = window.open('', '_blank', 'width=950,height=800');
    if (!printWin) {
      window.print();
      return;
    }

    printWin.document.open();
    printWin.document.write(`
      <!DOCTYPE html>
      <html lang="es">
      <head>
        <meta charset="UTF-8">
        <title>Reporte Oficial - MINERA LOS CABALLOS, C.A.</title>
        <style>
          @page {
            size: letter portrait;
            margin: 12mm 10mm 15mm 10mm;
          }
          * { box-sizing: border-box; }
          html, body {
            background: #FFF;
            color: #000;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
            font-size: 8.5pt;
            margin: 0;
            padding: 8px;
          }
          .flex { display: flex; }
          .items-center { align-items: center; }
          .justify-between { justify-content: space-between; }
          .text-center { text-align: center; }
          .text-right { text-align: right; }
          .text-left { text-align: left; }
          .font-bold { font-weight: bold; }
          .font-black { font-weight: 900; }
          .font-mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }
          .uppercase { text-transform: uppercase; }
          .text-red-700 { color: #b91c1c; }
          .text-green-900 { color: #14532d; }
          .border-b-2 { border-bottom: 2px solid #000; }
          .border-t-2 { border-top: 2px solid #000; }
          .border-t { border-top: 1px solid #000; }
          .border-b { border-bottom: 1px solid #000; }
          .border-2 { border: 2px solid #000; }
          .border { border: 1px solid #000; }
          .border-dotted { border-style: dotted; }
          .grid { display: flex; gap: 10px; }
          .grid-cols-3 > div { flex: 1; }
          table {
            width: 100%;
            border-collapse: collapse;
            page-break-inside: auto;
            margin-top: 8px;
          }
          thead { display: table-header-group; }
          tbody { display: table-row-group; }
          tfoot { display: table-footer-group; }
          tr { page-break-inside: avoid; break-inside: avoid; }
          th, td {
            border: 1px solid #000;
            padding: 3.5px 4px;
          }
          th {
            background-color: #f1f5f9;
            font-weight: bold;
            font-size: 8.5pt;
          }
          td { font-size: 8pt; }
          .report-signatures {
            margin-top: 20px;
            page-break-inside: avoid;
            break-inside: avoid;
          }
        </style>
      </head>
      <body>
        ${content}
        <script>
          window.onload = function() {
            setTimeout(function() { window.print(); }, 250);
          };
        <\/script>
      </body>
      </html>
    `);
    printWin.document.close();
  };

  return (
    <div className="fixed inset-0 bg-slate-950/90 backdrop-blur-sm z-50 flex items-center justify-center p-2 sm:p-4 overflow-y-auto">
      <div className="bg-white text-slate-900 rounded-xl w-full max-w-4xl overflow-hidden shadow-2xl my-auto">
        {/* Top Control Bar */}
        <div className="p-3 bg-slate-900 text-white flex items-center justify-between border-b border-slate-800 print:hidden">
          <span className="text-xs font-bold flex items-center gap-2 text-amber-400">
            <Printer className="w-4 h-4" />
            Vista Previa del Reporte Oficial
          </span>
          <div className="flex items-center gap-2">
            <button
              onClick={handlePrint}
              className="px-3.5 py-1.5 bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold text-xs rounded-lg flex items-center gap-1.5 shadow transition-all"
            >
              <Printer className="w-3.5 h-3.5" />
              <span>Imprimir / Guardar PDF Completo</span>
            </button>
            <button onClick={onClose} className="p-1 text-slate-400 hover:text-white">
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Printable Area */}
        <div ref={printableRef} className="p-6 sm:p-8 space-y-6 font-sans text-xs bg-white text-black max-h-[80vh] overflow-y-auto">
          {/* Header */}
          <div className="border-b-2 border-black pb-4 flex items-center justify-between">
            <div className="space-y-0.5">
              <h2 className="text-base font-black tracking-wide uppercase">MINERA LOS CABALLOS, C.A.</h2>
              <p className="text-[11px] font-mono font-bold text-slate-700">RIF: J-41110111-2</p>
              <p className="text-[10px] text-slate-600">Sistema Automatizado de Control de Inventario y Almacén</p>
            </div>
            <div className="text-right space-y-0.5">
              <h1 className="text-sm font-black uppercase text-amber-900">{title}</h1>
              <p className="text-[10px] font-medium text-slate-600">{subtitle}</p>
              <p className="text-[10px] text-slate-500 font-mono">
                Emisión: <span>{dateStr}</span> | Por: <span>{userFullName}</span>
              </p>
            </div>
          </div>

          {/* KPI Summary for Dashboard */}
          {reportType === 'dashboard' && stats && (
            <div className="grid grid-cols-3 gap-3">
              <div className="border-2 border-black p-2.5 text-center">
                <p className="text-[9px] font-bold text-slate-600 uppercase">Valuación Total Inventario</p>
                <p className="text-base font-black font-mono text-green-900">
                  {formatCurrency(stats.valor_total_inventario_usd)} USD
                </p>
              </div>
              <div className="border-2 border-black p-2.5 text-center">
                <p className="text-[9px] font-bold text-slate-600 uppercase">Materiales con Existencia</p>
                <p className="text-base font-black font-mono">
                  {stats.productos_con_stock} / {stats.total_productos}
                </p>
              </div>
              <div className="border-2 border-black p-2.5 text-center">
                <p className="text-[9px] font-bold text-slate-600 uppercase">Alertas de Reabastecimiento</p>
                <p className="text-base font-black font-mono text-red-700">
                  {stats.alertas_stock_minimo}
                </p>
              </div>
            </div>
          )}

          {/* Tables according to Report Type */}
          {reportType === 'inventory' && (
            <table className="w-full text-left text-[10px] border border-black border-collapse">
              <thead className="bg-slate-100 font-bold border-b border-black">
                <tr>
                  <th className="p-1.5 border border-black text-center w-12">SKU</th>
                  <th className="p-1.5 border border-black">Nombre del Material</th>
                  <th className="p-1.5 border border-black">Categoría</th>
                  <th className="p-1.5 border border-black text-center w-12">UMB</th>
                  <th className="p-1.5 border border-black text-right w-20">Stock Mín.</th>
                  <th className="p-1.5 border border-black text-right w-20">Stock Actual</th>
                  <th className="p-1.5 border border-black text-right w-24">Costo PMP ($)</th>
                  <th className="p-1.5 border border-black text-right w-24">Valor Total ($)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-300 font-mono">
                {products.map((p) => {
                  const inv = p.inventario || { stock_actual: 0, stock_minimo: 0, costo_unitario_promedio: 0, costo_total: 0 };
                  return (
                    <tr key={p.id}>
                      <td className="p-1 border border-black text-center font-bold">{p.id}</td>
                      <td className="p-1 border border-black font-sans uppercase">{p.nombre}</td>
                      <td className="p-1 border border-black font-sans uppercase text-[9px]">{p.nombre_categoria || '-'}</td>
                      <td className="p-1 border border-black text-center font-bold">{p.unidad_medida_abreviatura || 'UND'}</td>
                      <td className="p-1 border border-black text-right">{formatNumber(inv.stock_minimo)}</td>
                      <td className={`p-1 border border-black text-right font-bold ${inv.stock_actual <= inv.stock_minimo ? 'text-red-700' : ''}`}>
                        {formatNumber(inv.stock_actual)}
                      </td>
                      <td className="p-1 border border-black text-right">{formatCurrency(inv.costo_unitario_promedio)}</td>
                      <td className="p-1 border border-black text-right font-bold">{formatCurrency(inv.costo_total)}</td>
                    </tr>
                  );
                })}
              </tbody>
              <tfoot className="border-t-2 border-black bg-slate-100 font-bold">
                <tr>
                  <td colSpan={5} className="p-1.5 border border-black text-right uppercase">TOTALES GENERALES EN BODEGA:</td>
                  <td className="p-1.5 border border-black text-right font-bold">
                    {formatNumber(products.reduce((acc, p) => acc + (p.inventario?.stock_actual || 0), 0))}
                  </td>
                  <td className="p-1.5 border border-black text-right">-</td>
                  <td className="p-1.5 border border-black text-right font-bold text-sm text-green-900">
                    {formatCurrency(products.reduce((acc, p) => acc + (p.inventario?.costo_total || 0), 0))} USD
                  </td>
                </tr>
              </tfoot>
            </table>
          )}

          {reportType === 'entries' && (
            <table className="w-full text-left text-[10px] border border-black border-collapse">
              <thead className="bg-slate-100 font-bold border-b border-black">
                <tr>
                  <th className="p-1.5 border border-black text-center w-20">Vale N°</th>
                  <th className="p-1.5 border border-black text-center w-20">Fecha</th>
                  <th className="p-1.5 border border-black">Proveedor</th>
                  <th className="p-1.5 border border-black text-center">N° Nota Entrega</th>
                  <th className="p-1.5 border border-black text-center w-24">Tipo</th>
                  <th className="p-1.5 border border-black">Destino / Recibe</th>
                  <th className="p-1.5 border border-black text-right w-24">Monto Total ($)</th>
                  <th className="p-1.5 border border-black text-center w-16">Estado</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-300 font-mono">
                {entries.map((ent) => {
                  const monto = ent.detalles?.reduce((acc, d) => acc + (d.costo_total || 0), 0) || 0;
                  return (
                    <tr key={ent.id}>
                      <td className="p-1 border border-black text-center font-bold">{ent.numero_entrada}</td>
                      <td className="p-1 border border-black text-center">{formatDate(ent.fecha)}</td>
                      <td className="p-1 border border-black font-sans uppercase">{ent.nombre_proveedor || '-'}</td>
                      <td className="p-1 border border-black text-center font-bold">{ent.numero_nota_entrega || 'S/N'}</td>
                      <td className="p-1 border border-black text-center uppercase font-bold text-[9px]">{ent.tipo_entrada}</td>
                      <td className="p-1 border border-black font-sans">
                        {ent.tipo_entrada === 'carga_directa'
                          ? `${ent.nombre_centro_costo_destino} (${ent.nombre_personal_recibe})`
                          : 'Almacén Central'}
                      </td>
                      <td className="p-1 border border-black text-right font-bold">{formatCurrency(monto)}</td>
                      <td className="p-1 border border-black text-center uppercase font-bold text-[9px]">
                        {ent.estado}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
              <tfoot className="border-t-2 border-black bg-slate-100 font-bold">
                <tr>
                  <td colSpan={6} className="p-1.5 border border-black text-right uppercase">TOTAL COMPRAS ACTIVAS:</td>
                  <td className="p-1.5 border border-black text-right font-bold text-sm text-green-900">
                    {formatCurrency(
                      entries
                        .filter((e) => e.estado !== 'anulado')
                        .reduce((acc, e) => acc + (e.detalles?.reduce((s, d) => s + (d.costo_total || 0), 0) || 0), 0)
                    )} USD
                  </td>
                  <td className="p-1.5 border border-black"></td>
                </tr>
              </tfoot>
            </table>
          )}

          {reportType === 'exits' && (
            <table className="w-full text-left text-[10px] border border-black border-collapse">
              <thead className="bg-slate-100 font-bold border-b border-black">
                <tr>
                  <th className="p-1.5 border border-black text-center w-20">Vale N°</th>
                  <th className="p-1.5 border border-black text-center w-20">Fecha</th>
                  <th className="p-1.5 border border-black">Centro de Costo / Frente</th>
                  <th className="p-1.5 border border-black">Personal que Retiró</th>
                  <th className="p-1.5 border border-black">Cargo</th>
                  <th className="p-1.5 border border-black text-right w-24">Monto Valorado ($)</th>
                  <th className="p-1.5 border border-black text-center w-16">Estado</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-300 font-mono">
                {exits.map((sal) => {
                  const monto = sal.detalles?.reduce((acc, d) => acc + (d.costo_total || 0), 0) || 0;
                  return (
                    <tr key={sal.id}>
                      <td className="p-1 border border-black text-center font-bold">{sal.numero_salida}</td>
                      <td className="p-1 border border-black text-center">{formatDate(sal.fecha)}</td>
                      <td className="p-1 border border-black font-sans font-bold uppercase">{sal.nombre_centro_costo}</td>
                      <td className="p-1 border border-black font-sans uppercase">{sal.nombre_personal_autorizado}</td>
                      <td className="p-1 border border-black font-sans text-slate-600 text-[9px]">
                        {sal.cargo_personal_autorizado || 'Obrero'}
                      </td>
                      <td className="p-1 border border-black text-right font-bold">{formatCurrency(monto)}</td>
                      <td className="p-1 border border-black text-center uppercase font-bold text-[9px]">
                        {sal.estado}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
              <tfoot className="border-t-2 border-black bg-slate-100 font-bold">
                <tr>
                  <td colSpan={5} className="p-1.5 border border-black text-right uppercase">TOTAL CONSUMO ACTIVO:</td>
                  <td className="p-1.5 border border-black text-right font-bold text-sm text-green-900">
                    {formatCurrency(
                      exits
                        .filter((s) => s.estado !== 'anulado')
                        .reduce((acc, s) => acc + (s.detalles?.reduce((sub, d) => sub + (d.costo_total || 0), 0) || 0), 0)
                    )} USD
                  </td>
                  <td className="p-1.5 border border-black"></td>
                </tr>
              </tfoot>
            </table>
          )}

          {reportType === 'dashboard' && stats && (
            <table className="w-full text-left text-[10px] border border-black border-collapse">
              <thead className="bg-slate-100 font-bold border-b border-black">
                <tr>
                  <th className="p-1.5 border border-black text-center w-10">#</th>
                  <th className="p-1.5 border border-black">Top Insumos de Mayor Valoración</th>
                  <th className="p-1.5 border border-black text-center w-24">UMB</th>
                  <th className="p-1.5 border border-black text-right w-28">Stock Físico</th>
                  <th className="p-1.5 border border-black text-right w-28">Costo PMP ($)</th>
                  <th className="p-1.5 border border-black text-right w-32">Valor Total ($ USD)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-300 font-mono">
                {(stats.top_materiales_valor || []).map((m, idx) => (
                  <tr key={idx}>
                    <td className="p-1.5 border border-black text-center font-bold">{idx + 1}</td>
                    <td className="p-1.5 border border-black font-sans uppercase font-bold">{m.nombre}</td>
                    <td className="p-1.5 border border-black text-center font-bold">{m.umb}</td>
                    <td className="p-1.5 border border-black text-right font-mono">{formatNumber(m.stock)}</td>
                    <td className="p-1.5 border border-black text-right font-mono">{formatCurrency(m.pmp)}</td>
                    <td className="p-1.5 border border-black text-right font-mono font-bold">{formatCurrency(m.valor_total)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {/* Signatures */}
          <div className="grid grid-cols-3 gap-4 pt-6 text-[9px] text-center border-t border-black report-signatures">
            <div className="space-y-1">
              <div className="h-10 border-b border-dotted border-black"></div>
              <p className="font-bold uppercase">Elaborado por</p>
              <p className="text-slate-600">Almacén & Control de Stock</p>
            </div>
            <div className="space-y-1">
              <div className="h-10 border-b border-dotted border-black"></div>
              <p className="font-bold uppercase">Revisado por</p>
              <p className="text-slate-600">Supervisión de Guardia</p>
            </div>
            <div className="space-y-1">
              <div className="h-10 border-b border-dotted border-black"></div>
              <p className="font-bold uppercase">Aprobado por</p>
              <p className="text-slate-600">Gerencia de Operaciones</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
