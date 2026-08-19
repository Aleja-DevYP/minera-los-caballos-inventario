import React, { useState, useMemo } from 'react';
import { Plus, Printer, Ban, Search, RotateCcw, ChevronLeft, ChevronRight } from 'lucide-react';
import { Exit, CostCenter } from '@/types';
import { formatCurrency, formatDate } from '@/lib/utils';

interface ExitsViewProps {
  exits: Exit[];
  costCenters?: CostCenter[];
  onOpenCreateModal: () => void;
  onVoidExit: (id: number) => void;
  onPrintReport: (type: 'exits', options?: { startDate?: string; endDate?: string; costCenterId?: string; status?: string; query?: string }) => void;
}

const ITEMS_PER_PAGE = 20;

export const ExitsView: React.FC<ExitsViewProps> = ({
  exits,
  costCenters = [],
  onOpenCreateModal,
  onVoidExit,
  onPrintReport
}) => {
  const [search, setSearch] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [costCenterFilter, setCostCenterFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [currentPage, setCurrentPage] = useState(1);

  // Filtrado reactivo por texto, fecha, centro de costo y estado
  const filteredExits = useMemo(() => {
    return exits.filter((s) => {
      const q = search.trim().toLowerCase();
      const matchSearch =
        !q ||
        s.numero_salida.toLowerCase().includes(q) ||
        (s.nombre_centro_costo && s.nombre_centro_costo.toLowerCase().includes(q)) ||
        (s.nombre_personal_autorizado && s.nombre_personal_autorizado.toLowerCase().includes(q)) ||
        (s.observaciones && s.observaciones.toLowerCase().includes(q));

      // Filtro por Fecha
      let matchDate = true;
      if (startDate || endDate) {
        const exitDate = new Date(s.fecha).toISOString().slice(0, 10);
        if (startDate && exitDate < startDate) matchDate = false;
        if (endDate && exitDate > endDate) matchDate = false;
      }

      // Filtro por Centro de Costo
      const matchCC = costCenterFilter ? s.id_centro_costo === parseInt(costCenterFilter) : true;

      // Filtro por Estado
      const matchStatus = statusFilter ? s.estado === statusFilter : true;

      return matchSearch && matchDate && matchCC && matchStatus;
    });
  }, [exits, search, startDate, endDate, costCenterFilter, statusFilter]);

  const totalPages = Math.ceil(filteredExits.length / ITEMS_PER_PAGE) || 1;
  const startIdx = (currentPage - 1) * ITEMS_PER_PAGE;
  const pageItems = filteredExits.slice(startIdx, startIdx + ITEMS_PER_PAGE);

  const totalMontoFiltrado = filteredExits
    .filter((s) => s.estado !== 'anulado')
    .reduce((acc, s) => acc + (s.detalles?.reduce((sub, d) => sub + (d.costo_total || 0), 0) || 0), 0);

  const handleResetFilters = () => {
    setSearch('');
    setStartDate('');
    setEndDate('');
    setCostCenterFilter('');
    setStatusFilter('');
    setCurrentPage(1);
  };

  const hasActiveFilters = search || startDate || endDate || costCenterFilter || statusFilter;

  return (
    <div className="space-y-4">
      {/* Panel de Búsqueda y Filtros por Fecha */}
      <div className="bg-slate-900/90 p-3.5 sm:p-4 rounded-xl border border-slate-800 space-y-3 shadow-lg">
        {/* Fila 1: Buscador y Filtros */}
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
              placeholder="Buscar por vale, frente, personal..."
              className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-3 py-2 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-amber-500"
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
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-amber-500"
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
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-amber-500"
            />
          </div>

          {/* Centro de Costo */}
          <div className="relative">
            <select
              value={costCenterFilter}
              onChange={(e) => {
                setCostCenterFilter(e.target.value);
                setCurrentPage(1);
              }}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-2 text-xs text-slate-200 focus:outline-none focus:border-amber-500"
            >
              <option value="">Todos los Centros de Costo</option>
              {costCenters.map((cc) => (
                <option key={cc.id} value={cc.id}>
                  {cc.nombre}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Fila 2: Resumen y Acciones */}
        <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-800/60">
          <div className="flex items-center gap-3 text-xs text-slate-300">
            <span>
              Despachos: <strong className="text-white font-mono">{filteredExits.length}</strong> de {exits.length}
            </span>
            <span className="text-slate-600">|</span>
            <span>
              Consumo Valorado: <strong className="text-amber-400 font-mono">{formatCurrency(totalMontoFiltrado)} USD</strong>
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
              onClick={() => onPrintReport('exits', { startDate, endDate, costCenterId: costCenterFilter, status: statusFilter, query: search })}
              className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-amber-400 border border-slate-700 rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow transition-all"
            >
              <Printer className="w-3.5 h-3.5" />
              <span>Imprimir Reporte Filtrado</span>
            </button>
            <button
              onClick={onOpenCreateModal}
              className="px-3.5 py-1.5 bg-amber-600 hover:bg-amber-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow-md shadow-amber-600/20 transition-all"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Crear Salida</span>
            </button>
          </div>
        </div>
      </div>

      {/* Table */}
      <div className="bg-slate-900/80 border border-slate-800 rounded-xl overflow-hidden shadow-lg">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[760px] text-left text-xs text-slate-300">
            <thead className="bg-slate-950/80 text-slate-400 uppercase font-mono text-[10px] border-b border-slate-800">
              <tr>
                <th className="px-4 py-3 whitespace-nowrap">Vale N°</th>
                <th className="px-4 py-3 whitespace-nowrap">Fecha</th>
                <th className="px-4 py-3 min-w-[160px]">Centro de Costo / Frente</th>
                <th className="px-4 py-3 min-w-[180px]">Personal Autorizado</th>
                <th className="px-4 py-3 text-right whitespace-nowrap">Monto Valorado ($)</th>
                <th className="px-4 py-3 text-center whitespace-nowrap">Estado</th>
                <th className="px-4 py-3 text-center whitespace-nowrap">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800 font-mono">
              {pageItems.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-4 py-8 text-center text-slate-500 font-sans">
                    No se encontraron vales de salida con los filtros aplicados.
                  </td>
                </tr>
              ) : (
                pageItems.map((sal) => {
                  const isVoid = sal.estado === 'anulado';
                  const totalMonto = sal.detalles?.reduce((acc, d) => acc + (d.costo_total || 0), 0) || 0;

                  return (
                    <tr key={sal.id} className="hover:bg-slate-800/40 transition-colors">
                      <td className="px-4 py-2.5 font-bold text-amber-400 whitespace-nowrap">{sal.numero_salida}</td>
                      <td className="px-4 py-2.5 text-slate-400 whitespace-nowrap">{formatDate(sal.fecha)}</td>
                      <td className="px-4 py-2.5 text-white font-sans font-medium">{sal.nombre_centro_costo}</td>
                      <td className="px-4 py-2.5 text-slate-300 font-sans">
                        {sal.nombre_personal_autorizado} <span className="text-slate-500 text-xs font-mono font-normal">({sal.cargo_personal_autorizado || 'Obrero'})</span>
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
                            onClick={() => onVoidExit(sal.id)}
                            className="text-red-400 hover:text-red-300 p-1 text-xs"
                            title="Anular Vale de Salida (Restituir Stock)"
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
