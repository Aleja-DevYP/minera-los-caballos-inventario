import React, { useState, useMemo } from 'react';
import { Plus, Printer, Ban, Search, Calendar, Filter, RotateCcw, ChevronLeft, ChevronRight } from 'lucide-react';
import { Entry, Supplier } from '@/types';
import { formatCurrency, formatDate } from '@/lib/utils';

interface EntriesViewProps {
  entries: Entry[];
  suppliers?: Supplier[];
  onOpenCreateModal: () => void;
  onVoidEntry: (id: number) => void;
  onPrintReport: (type: 'entries', options?: { startDate?: string; endDate?: string; entryType?: string; status?: string; query?: string }) => void;
}

const ITEMS_PER_PAGE = 20;

export const EntriesView: React.FC<EntriesViewProps> = ({
  entries,
  suppliers = [],
  onOpenCreateModal,
  onVoidEntry,
  onPrintReport
}) => {
  const [search, setSearch] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [entryType, setEntryType] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [currentPage, setCurrentPage] = useState(1);

  // Filtrado reactivo por texto, fecha, tipo y estado
  const filteredEntries = useMemo(() => {
    return entries.filter((e) => {
      const q = search.trim().toLowerCase();
      const matchSearch =
        !q ||
        e.numero_entrada.toLowerCase().includes(q) ||
        (e.nombre_proveedor && e.nombre_proveedor.toLowerCase().includes(q)) ||
        (e.numero_nota_entrega && e.numero_nota_entrega.toLowerCase().includes(q)) ||
        (e.nombre_centro_costo_destino && e.nombre_centro_costo_destino.toLowerCase().includes(q)) ||
        (e.nombre_personal_recibe && e.nombre_personal_recibe.toLowerCase().includes(q));

      // Filtro por Fecha
      let matchDate = true;
      if (startDate || endDate) {
        const entryDate = new Date(e.fecha).toISOString().slice(0, 10);
        if (startDate && entryDate < startDate) matchDate = false;
        if (endDate && entryDate > endDate) matchDate = false;
      }

      // Filtro por Tipo
      const matchType = entryType ? e.tipo_entrada === entryType : true;

      // Filtro por Estado
      const matchStatus = statusFilter ? e.estado === statusFilter : true;

      return matchSearch && matchDate && matchType && matchStatus;
    });
  }, [entries, search, startDate, endDate, entryType, statusFilter]);

  const totalPages = Math.ceil(filteredEntries.length / ITEMS_PER_PAGE) || 1;
  const startIdx = (currentPage - 1) * ITEMS_PER_PAGE;
  const pageItems = filteredEntries.slice(startIdx, startIdx + ITEMS_PER_PAGE);

  const totalMontoFiltrado = filteredEntries
    .filter((e) => e.estado !== 'anulado')
    .reduce((acc, e) => acc + (e.detalles?.reduce((sub, d) => sub + (d.costo_total || 0), 0) || 0), 0);

  const handleResetFilters = () => {
    setSearch('');
    setStartDate('');
    setEndDate('');
    setEntryType('');
    setStatusFilter('');
    setCurrentPage(1);
  };

  const hasActiveFilters = search || startDate || endDate || entryType || statusFilter;

  return (
    <div className="space-y-4">
      {/* Panel de Búsqueda y Filtros por Fecha */}
      <div className="bg-slate-900/90 p-3.5 sm:p-4 rounded-xl border border-slate-800 space-y-3 shadow-lg">
        {/* Fila 1: Buscador y Filtros Rápidos */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5">
          <div className="relative">
            <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setCurrentPage(1);
              }}
              placeholder="Buscar por vale, proveedor, nota..."
              className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-3 py-2 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-sky-500"
            />
          </div>

          {/* Fecha Desde */}
          <div className="relative flex items-center">
            <span className="text-[11px] text-slate-400 font-medium mr-2 shrink-0">Desde:</span>
            <input
              type="date"
              value={startDate}
              onChange={(e) => {
                setStartDate(e.target.value);
                setCurrentPage(1);
              }}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-sky-500"
            />
          </div>

          {/* Fecha Hasta */}
          <div className="relative flex items-center">
            <span className="text-[11px] text-slate-400 font-medium mr-2 shrink-0">Hasta:</span>
            <input
              type="date"
              value={endDate}
              onChange={(e) => {
                setEndDate(e.target.value);
                setCurrentPage(1);
              }}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-sky-500"
            />
          </div>

          {/* Tipo de Entrada */}
          <div className="relative">
            <select
              value={entryType}
              onChange={(e) => {
                setEntryType(e.target.value);
                setCurrentPage(1);
              }}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-2 text-xs text-slate-200 focus:outline-none focus:border-sky-500"
            >
              <option value="">Todos los Tipos</option>
              <option value="inventario">📦 Inventario (Almacén)</option>
              <option value="carga_directa">🚚 Carga Directa (Mina)</option>
            </select>
          </div>
        </div>

        {/* Fila 2: Resumen y Botones de Acción */}
        <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-800/60">
          <div className="flex items-center gap-3 text-xs text-slate-300">
            <span>
              Registros: <strong className="text-white font-mono">{filteredEntries.length}</strong> de {entries.length}
            </span>
            <span className="text-slate-600">|</span>
            <span>
              Total Valorado: <strong className="text-emerald-400 font-mono">{formatCurrency(totalMontoFiltrado)} USD</strong>
            </span>
            {hasActiveFilters && (
              <button
                onClick={handleResetFilters}
                className="text-[11px] text-slate-400 hover:text-amber-400 flex items-center gap-1 ml-2 transition-colors"
                title="Restablecer todos los filtros"
              >
                <RotateCcw className="w-3 h-3" />
                <span>Limpiar</span>
              </button>
            )}
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => onPrintReport('entries', { startDate, endDate, entryType, status: statusFilter, query: search })}
              className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-amber-400 border border-slate-700 rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow transition-all"
            >
              <Printer className="w-3.5 h-3.5" />
              <span>Imprimir Reporte Filtrado</span>
            </button>
            <button
              onClick={onOpenCreateModal}
              className="px-3.5 py-1.5 bg-sky-600 hover:bg-sky-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow-md shadow-sky-600/20 transition-all"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Crear Entrada</span>
            </button>
          </div>
        </div>
      </div>

      {/* Tabla de Vales */}
      <div className="bg-slate-900/80 border border-slate-800 rounded-xl overflow-hidden shadow-lg">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[760px] text-left text-xs text-slate-300">
            <thead className="bg-slate-950/80 text-slate-400 uppercase font-mono text-[10px] border-b border-slate-800">
              <tr>
                <th className="px-4 py-3 whitespace-nowrap">Vale N°</th>
                <th className="px-4 py-3 whitespace-nowrap">Fecha</th>
                <th className="px-4 py-3 min-w-[200px]">Proveedor / Nota Entrega</th>
                <th className="px-4 py-3 whitespace-nowrap">Tipo</th>
                <th className="px-4 py-3 min-w-[180px]">Destino / Quien Recibe</th>
                <th className="px-4 py-3 text-right whitespace-nowrap">Monto Total ($)</th>
                <th className="px-4 py-3 text-center whitespace-nowrap">Estado</th>
                <th className="px-4 py-3 text-center whitespace-nowrap">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800 font-mono">
              {pageItems.length === 0 ? (
                <tr>
                  <td colSpan={8} className="px-4 py-8 text-center text-slate-500 font-sans">
                    No se encontraron vales de entrada con los filtros aplicados.
                  </td>
                </tr>
              ) : (
                pageItems.map((ent) => {
                  const isDirect = ent.tipo_entrada === 'carga_directa';
                  const isVoid = ent.estado === 'anulado';
                  const totalMonto = ent.detalles?.reduce((acc, d) => acc + (d.costo_total || 0), 0) || 0;

                  return (
                    <tr key={ent.id} className="hover:bg-slate-800/40 transition-colors">
                      <td className="px-4 py-2.5 font-bold text-sky-400 whitespace-nowrap">{ent.numero_entrada}</td>
                      <td className="px-4 py-2.5 text-slate-400 whitespace-nowrap">{formatDate(ent.fecha)}</td>
                      <td className="px-4 py-2.5 text-white font-sans font-medium">
                        {ent.nombre_proveedor || '-'} <span className="text-slate-400 text-xs font-mono font-normal">({ent.numero_nota_entrega || 'S/N'})</span>
                      </td>
                      <td className="px-4 py-2.5 whitespace-nowrap">
                        {isDirect ? (
                          <span className="px-2 py-0.5 rounded bg-amber-500/10 text-amber-400 text-[10px] font-bold border border-amber-500/20">
                            CARGA DIRECTA
                          </span>
                        ) : (
                          <span className="px-2 py-0.5 rounded bg-sky-500/10 text-sky-400 text-[10px] font-bold border border-sky-500/20">
                            INVENTARIO
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-2.5 text-slate-300 font-sans">
                        {isDirect
                          ? `${ent.nombre_centro_costo_destino} (${ent.nombre_personal_recibe})`
                          : 'Almacén Central'}
                      </td>
                      <td className="px-4 py-2.5 text-right font-bold text-white whitespace-nowrap">
                        {formatCurrency(totalMonto)}
                      </td>
                      <td className="px-4 py-2.5 text-center whitespace-nowrap">
                        {isVoid ? (
                          <span className="px-2 py-0.5 rounded bg-red-500/20 text-red-400 text-[10px] font-bold">ANULADO</span>
                        ) : (
                          <span className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 text-[10px] font-bold">ACTIVO</span>
                        )}
                      </td>
                      <td className="px-4 py-2.5 text-center whitespace-nowrap">
                        {!isVoid ? (
                          <button
                            onClick={() => onVoidEntry(ent.id)}
                            className="text-red-400 hover:text-red-300 p-1 text-xs"
                            title="Anular Vale de Entrada (Revertir Stock)"
                          >
                            <Ban className="w-3.5 h-3.5" />
                          </button>
                        ) : (
                          '-'
                        )}
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="p-3 bg-slate-950/60 border-t border-slate-800 flex items-center justify-between text-xs text-slate-400">
            <div>
              Página <strong className="text-white">{currentPage}</strong> de <strong className="text-white">{totalPages}</strong>
            </div>
            <div className="flex items-center gap-1.5">
              <button
                disabled={currentPage === 1}
                onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                className="p-1 rounded bg-slate-800 text-slate-300 hover:bg-slate-700 disabled:opacity-30 disabled:cursor-not-allowed"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <button
                disabled={currentPage === totalPages}
                onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                className="p-1 rounded bg-slate-800 text-slate-300 hover:bg-slate-700 disabled:opacity-30 disabled:cursor-not-allowed"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
