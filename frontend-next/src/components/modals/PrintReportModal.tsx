import React, { useState, useEffect, useMemo, useRef } from 'react';
import { X, Printer, Filter, Layers } from 'lucide-react';
import { Product, Entry, Exit, DashboardStats, Category } from '@/types';
import { formatCurrency, formatNumber, formatDate } from '@/lib/utils';

interface PrintReportModalProps {
  isOpen: boolean;
  onClose: () => void;
  reportType: 'inventory' | 'entries' | 'exits' | 'dashboard' | null;
  products: Product[];
  entries: Entry[];
  exits: Exit[];
  stats: DashboardStats | null;
  categories?: Category[];
  initialCategory?: string;
  initialLowStock?: boolean;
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
  categories = [],
  initialCategory = '',
  initialLowStock = false,
  userFullName = 'Ing. Carlos Zorrilla'
}) => {
  const printableRef = useRef<HTMLDivElement>(null);
  const [selectedCategory, setSelectedCategory] = useState<string>(initialCategory);
  const [stockFilter, setStockFilter] = useState<'all' | 'low' | 'in_stock' | 'out_of_stock'>(
    initialLowStock ? 'low' : 'all'
  );

  useEffect(() => {
    if (isOpen) {
      setSelectedCategory(initialCategory);
      setStockFilter(initialLowStock ? 'low' : 'all');
    }
  }, [isOpen, initialCategory, initialLowStock]);

  // Filtrado de productos para el reporte de inventario
  const filteredProducts = useMemo(() => {
    return products.filter((p) => {
      const matchCat = selectedCategory ? p.id_categoria === parseInt(selectedCategory) : true;
      const inv = p.inventario || { stock_actual: 0, stock_minimo: 0 };
      if (!matchCat) return false;
      if (stockFilter === 'low') return inv.stock_actual <= inv.stock_minimo;
      if (stockFilter === 'in_stock') return inv.stock_actual > 0;
      if (stockFilter === 'out_of_stock') return inv.stock_actual === 0;
      return true;
    });
  }, [products, selectedCategory, stockFilter]);

  if (!isOpen || !reportType) return null;

  const now = new Date();
  const dateStr = now.toLocaleDateString('es-VE') + ' ' + now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

  // Resolver nombre de categoría seleccionada
  const catObj = categories.find((c) => String(c.id) === selectedCategory);
  const categoryName = catObj ? catObj.nombre : '';

  let title = 'INFORME GENERAL';
  let subtitle = '';

  if (reportType === 'inventory') {
    if (stockFilter === 'low') {
      title = 'REPORTE OFICIAL DE REABASTECIMIENTO Y STOCK CRÍTICO';
      subtitle = `${categoryName ? `Categoría: ${categoryName} | ` : 'Todas las Categorías | '}${filteredProducts.length} Materiales que Requieren Compra Inmediata`;
    } else if (selectedCategory) {
      title = `INFORME DE INVENTARIO: CATEGORÍA ${categoryName.toUpperCase()}`;
      subtitle = `Sub-Catálogo Oficial: ${filteredProducts.length} Materiales Clasificados | Valuación PMP en USD`;
    } else {
      title = 'INFORME GENERAL DE INVENTARIO Y COSTEO PMP';
      subtitle = `Catálogo Maestro: ${filteredProducts.length} Materiales Registrados | Valuación Oficial en USD`;
    }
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

  // Cálculos consolidados del reporte filtrado
  const totalStockActual = filteredProducts.reduce((acc, p) => acc + (p.inventario?.stock_actual || 0), 0);
  const totalValuacionUsd = filteredProducts.reduce((acc, p) => acc + (p.inventario?.costo_total || 0), 0);
  const totalDeficitItems = filteredProducts.filter((p) => (p.inventario?.stock_actual || 0) <= (p.inventario?.stock_minimo || 0)).length;
  const totalCostoEstimadoReposicion = filteredProducts.reduce((acc, p) => {
    const inv = p.inventario || { stock_actual: 0, stock_minimo: 0, costo_unitario_promedio: 0 };
    const deficit = Math.max(0, inv.stock_minimo - inv.stock_actual);
    return acc + (deficit * inv.costo_unitario_promedio);
  }, 0);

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
          .bg-red-50 { background-color: #fef2f2; }
          .bg-amber-50 { background-color: #fffbeb; }
          .border-b-2 { border-bottom: 2px solid #000; }
          .border-t-2 { border-top: 2px solid #000; }
          .border-t { border-top: 1px solid #000; }
          .border-b { border-bottom: 1px solid #000; }
          .border-2 { border: 2px solid #000; }
          .border { border: 1px solid #000; }
          .border-dotted { border-style: dotted; }
          .grid { display: flex; gap: 10px; }
          .grid-cols-3 > div { flex: 1; }
          .grid-cols-4 > div { flex: 1; }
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
      <div className="bg-white text-slate-900 rounded-xl w-full max-w-5xl overflow-hidden shadow-2xl my-auto">
        {/* Barra Superior Interactiva de Filtros y Controles (Oculta al Imprimir) */}
        <div className="p-3.5 bg-slate-900 text-white flex flex-col md:flex-row md:items-center justify-between gap-3 border-b border-slate-800 print:hidden">
          <div className="flex items-center gap-2">
            <span className="p-1.5 rounded-lg bg-amber-500/10 text-amber-400">
              <Printer className="w-4 h-4" />
            </span>
            <div>
              <h4 className="text-xs font-bold text-white uppercase tracking-tight">Generador de Reportes Oficiales</h4>
              <p className="text-[10px] text-slate-400">Formato Estándar Carta para Impresión y PDF</p>
            </div>
          </div>

          {/* Filtros en Vivo (Solo si es reporte de inventario) */}
          {reportType === 'inventory' && (
            <div className="flex flex-wrap items-center gap-2">
              {/* Filtro de Categoría */}
              <div className="flex items-center gap-1.5 bg-slate-950 px-2.5 py-1.5 rounded-lg border border-slate-800 text-xs">
                <Layers className="w-3.5 h-3.5 text-slate-400" />
                <select
                  value={selectedCategory}
                  onChange={(e) => setSelectedCategory(e.target.value)}
                  className="bg-transparent text-slate-200 text-xs focus:outline-none cursor-pointer"
                >
                  <option value="" className="bg-slate-900 text-white">Todas las Categorías</option>
                  {categories.map((c) => (
                    <option key={c.id} value={c.id} className="bg-slate-900 text-white">
                      {c.nombre}
                    </option>
                  ))}
                </select>
              </div>

              {/* Filtro de Stock */}
              <div className="flex items-center gap-1.5 bg-slate-950 px-2.5 py-1.5 rounded-lg border border-slate-800 text-xs">
                <Filter className="w-3.5 h-3.5 text-slate-400" />
                <select
                  value={stockFilter}
                  onChange={(e) => setStockFilter(e.target.value as any)}
                  className="bg-transparent text-slate-200 text-xs focus:outline-none cursor-pointer font-medium"
                >
                  <option value="all" className="bg-slate-900 text-white">📦 Todo el Inventario</option>
                  <option value="low" className="bg-slate-900 text-amber-400 font-bold">⚠️ Solo Stock Bajo (Reabastecimiento)</option>
                  <option value="in_stock" className="bg-slate-900 text-emerald-400">✅ Con Existencias (&gt; 0)</option>
                  <option value="out_of_stock" className="bg-slate-900 text-red-400">❌ Agotados (Stock = 0)</option>
                </select>
              </div>
            </div>
          )}

          {/* Botones de Acción */}
          <div className="flex items-center gap-2">
            <button
              onClick={handlePrint}
              className="px-4 py-2 bg-gradient-to-r from-amber-500 to-yellow-400 hover:from-amber-400 hover:to-yellow-300 text-slate-950 font-bold text-xs rounded-lg flex items-center gap-1.5 shadow-lg shadow-amber-500/20 transition-all cursor-pointer"
            >
              <Printer className="w-4 h-4" />
              <span>Imprimir / Guardar PDF</span>
            </button>
            <button
              onClick={onClose}
              className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Área Imprimible Oficial */}
        <div ref={printableRef} className="p-6 sm:p-8 space-y-5 font-sans text-xs bg-white text-black max-h-[82vh] overflow-y-auto">
          {/* Encabezado Corporativo Oficial */}
          <div className="border-b-2 border-black pb-3 flex items-center justify-between">
            <div className="space-y-0.5">
              <h2 className="text-base font-black tracking-wide uppercase">MINERA LOS CABALLOS, C.A.</h2>
              <p className="text-[11px] font-mono font-bold text-slate-700">RIF: J-41110111-2</p>
              <p className="text-[10px] text-slate-600">Sistema Automatizado de Control de Inventario y Almacén</p>
            </div>
            <div className="text-right space-y-0.5">
              <h1 className="text-sm font-black uppercase text-amber-900">{title}</h1>
              <p className="text-[10px] font-medium text-slate-700">{subtitle}</p>
              <p className="text-[9.5px] text-slate-500 font-mono">
                Emisión: <span>{dateStr}</span> | Por: <span>{userFullName}</span>
              </p>
            </div>
          </div>

          {/* Tarjetas KPI de Resumen según el Filtro Aplicado */}
          {reportType === 'inventory' && (
            <div className={`grid ${stockFilter === 'low' ? 'grid-cols-4' : 'grid-cols-3'} gap-2.5`}>
              <div className="border-2 border-black p-2 text-center bg-slate-50">
                <p className="text-[8.5px] font-bold text-slate-600 uppercase">Materiales en Reporte</p>
                <p className="text-sm font-black font-mono">{filteredProducts.length}</p>
              </div>
              <div className="border-2 border-black p-2 text-center bg-slate-50">
                <p className="text-[8.5px] font-bold text-slate-600 uppercase">Unidades Físicas</p>
                <p className="text-sm font-black font-mono">{formatNumber(totalStockActual)}</p>
              </div>
              <div className="border-2 border-black p-2 text-center bg-slate-50">
                <p className="text-[8.5px] font-bold text-slate-600 uppercase">Valuación Actual (PMP)</p>
                <p className="text-sm font-black font-mono text-green-900">{formatCurrency(totalValuacionUsd)} USD</p>
              </div>
              {stockFilter === 'low' && (
                <div className="border-2 border-red-700 p-2 text-center bg-red-50">
                  <p className="text-[8.5px] font-bold text-red-700 uppercase">Costo Estimado de Reposición</p>
                  <p className="text-sm font-black font-mono text-red-700">{formatCurrency(totalCostoEstimadoReposicion)} USD</p>
                </div>
              )}
            </div>
          )}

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

          {/* Tabla de Inventario / Categorías / Stock Bajo */}
          {reportType === 'inventory' && (
            <div>
              {filteredProducts.length === 0 ? (
                <div className="p-8 text-center border border-black text-slate-500 font-medium">
                  No se encontraron materiales bajo los filtros seleccionados ({categoryName || 'Todas las categorías'}, {stockFilter}).
                </div>
              ) : (
                <table className="w-full text-left text-[9.5px] border border-black border-collapse">
                  <thead className="bg-slate-100 font-bold border-b border-black">
                    <tr>
                      <th className="p-1 border border-black text-center w-10">SKU</th>
                      <th className="p-1 border border-black min-w-[170px]">Nombre del Material</th>
                      <th className="p-1 border border-black">Categoría</th>
                      <th className="p-1 border border-black text-center w-12">UMB</th>
                      <th className="p-1 border border-black text-right w-16">Stock Mín.</th>
                      <th className="p-1 border border-black text-right w-16">Stock Actual</th>
                      {stockFilter === 'low' && (
                        <th className="p-1 border border-black text-right w-16 bg-red-100 text-red-800 font-bold">
                          Déficit / Comprar
                        </th>
                      )}
                      <th className="p-1 border border-black text-right w-20">Costo PMP ($)</th>
                      <th className="p-1 border border-black text-right w-22">Valor Total ($)</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-300 font-mono">
                    {filteredProducts.map((p) => {
                      const inv = p.inventario || { stock_actual: 0, stock_minimo: 0, costo_unitario_promedio: 0, costo_total: 0 };
                      const isLow = inv.stock_actual <= inv.stock_minimo;
                      const deficit = Math.max(0, inv.stock_minimo - inv.stock_actual);

                      return (
                        <tr key={p.id} className={isLow ? 'bg-amber-50/40' : ''}>
                          <td className="p-1 border border-black text-center font-bold">{p.id}</td>
                          <td className="p-1 border border-black font-sans uppercase font-medium">{p.nombre}</td>
                          <td className="p-1 border border-black font-sans uppercase text-[8.5px] text-slate-700">
                            {p.nombre_categoria || '-'}
                          </td>
                          <td className="p-1 border border-black text-center font-bold">{p.unidad_medida_abreviatura || 'UND'}</td>
                          <td className="p-1 border border-black text-right">{formatNumber(inv.stock_minimo)}</td>
                          <td className={`p-1 border border-black text-right font-bold ${isLow ? 'text-red-700' : ''}`}>
                            {formatNumber(inv.stock_actual)}
                          </td>
                          {stockFilter === 'low' && (
                            <td className="p-1 border border-black text-right font-bold text-red-700 bg-red-50">
                              {formatNumber(deficit)}
                            </td>
                          )}
                          <td className="p-1 border border-black text-right">{formatCurrency(inv.costo_unitario_promedio)}</td>
                          <td className="p-1 border border-black text-right font-bold">{formatCurrency(inv.costo_total)}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                  <tfoot className="border-t-2 border-black bg-slate-100 font-bold">
                    <tr>
                      <td colSpan={4} className="p-1.5 border border-black text-right uppercase">
                        TOTALES CONSOLIDADOS:
                      </td>
                      <td className="p-1.5 border border-black text-right font-bold">
                        {formatNumber(filteredProducts.reduce((acc, p) => acc + (p.inventario?.stock_minimo || 0), 0))}
                      </td>
                      <td className="p-1.5 border border-black text-right font-bold">
                        {formatNumber(totalStockActual)}
                      </td>
                      {stockFilter === 'low' && (
                        <td className="p-1.5 border border-black text-right font-bold text-red-700 bg-red-50">
                          {formatNumber(
                            filteredProducts.reduce((acc, p) => {
                              const inv = p.inventario || { stock_actual: 0, stock_minimo: 0 };
                              return acc + Math.max(0, inv.stock_minimo - inv.stock_actual);
                            }, 0)
                          )}
                        </td>
                      )}
                      <td className="p-1.5 border border-black text-right">-</td>
                      <td className="p-1.5 border border-black text-right font-bold text-sm text-green-900">
                        {formatCurrency(totalValuacionUsd)} USD
                      </td>
                    </tr>
                  </tfoot>
                </table>
              )}
            </div>
          )}

          {/* Tabla de Entradas */}
          {reportType === 'entries' && (
            <table className="w-full text-left text-[9.5px] border border-black border-collapse">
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

          {/* Tabla de Salidas */}
          {reportType === 'exits' && (
            <table className="w-full text-left text-[9.5px] border border-black border-collapse">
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

          {/* Top Insumos para Dashboard */}
          {reportType === 'dashboard' && stats && (
            <table className="w-full text-left text-[9.5px] border border-black border-collapse">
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

          {/* Firmas de Control Operativo Minero */}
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
