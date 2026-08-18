'use client';
import React, { useState } from 'react';
import { Plus, Printer, Ban, ChevronLeft, ChevronRight } from 'lucide-react';
import { Exit } from '@/types';
import { formatCurrency, formatDate } from '@/lib/utils';

interface ExitsViewProps {
  exits: Exit[];
  onOpenCreateModal: () => void;
  onVoidExit: (id: number) => void;
  onPrintReport: (type: 'exits') => void;
}

const ITEMS_PER_PAGE = 15;

export const ExitsView: React.FC<ExitsViewProps> = ({
  exits,
  onOpenCreateModal,
  onVoidExit,
  onPrintReport
}) => {
  const [currentPage, setCurrentPage] = useState(1);
  const totalPages = Math.ceil(exits.length / ITEMS_PER_PAGE) || 1;
  const startIdx = (currentPage - 1) * ITEMS_PER_PAGE;
  const pageItems = exits.slice(startIdx, startIdx + ITEMS_PER_PAGE);

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-2 bg-slate-900/60 p-3 sm:p-4 rounded-xl border border-slate-800">
        <div className="text-xs text-slate-300 font-medium">
          Vales de Despacho y Consumo a Plantas, Maquinarias y Personal
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => onPrintReport('exits')}
            className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-amber-400 border border-slate-700 rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow"
          >
            <Printer className="w-3.5 h-3.5" />
            <span>Imprimir Reporte Salidas</span>
          </button>
          <button
            onClick={onOpenCreateModal}
            className="px-3.5 py-1.5 bg-amber-600 hover:bg-amber-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow-md shadow-amber-600/20"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>Crear Salida</span>
          </button>
        </div>
      </div>

      {/* Table */}
      <div className="bg-slate-900/80 border border-slate-800 rounded-xl overflow-hidden shadow-lg">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[720px] text-left text-xs text-slate-300">
            <thead className="bg-slate-950/80 text-slate-400 uppercase font-mono text-[10px] border-b border-slate-800">
              <tr>
                <th className="px-4 py-3 whitespace-nowrap">Vale N°</th>
                <th className="px-4 py-3 whitespace-nowrap">Fecha</th>
                <th className="px-4 py-3 min-w-[160px]">Centro de Costo</th>
                <th className="px-4 py-3 min-w-[180px]">Personal Autorizado</th>
                <th className="px-4 py-3 text-right whitespace-nowrap">Monto Total ($)</th>
                <th className="px-4 py-3 text-center whitespace-nowrap">Estado</th>
                <th className="px-4 py-3 text-center whitespace-nowrap">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800 font-mono">
              {pageItems.map((sal) => {
                const isVoid = sal.estado === 'anulado';
                const totalMonto = sal.detalles?.reduce((acc, d) => acc + (d.costo_total || 0), 0) || 0;

                return (
                  <tr key={sal.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="px-4 py-2.5 font-bold text-amber-400 whitespace-nowrap">{sal.numero_salida}</td>
                    <td className="px-4 py-2.5 text-slate-400 whitespace-nowrap">{formatDate(sal.fecha)}</td>
                    <td className="px-4 py-2.5 text-white font-sans font-medium">{sal.nombre_centro_costo}</td>
                    <td className="px-4 py-2.5 text-slate-300 font-sans">
                      {sal.nombre_personal_autorizado} <span className="text-slate-500 text-xs">({sal.cargo_personal_autorizado || 'Obrero'})</span>
                    </td>
                    <td className="px-4 py-2.5 text-right font-bold text-white whitespace-nowrap font-mono">
                      {formatCurrency(totalMonto)}
                    </td>
                    <td className="px-4 py-2.5 text-center whitespace-nowrap">
                      {isVoid ? (
                        <span className="px-2 py-0.5 rounded bg-red-500/20 text-red-400 text-[10px]">ANULADO</span>
                      ) : (
                        <span className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 text-[10px]">ACTIVO</span>
                      )}
                    </td>
                    <td className="px-4 py-2.5 text-center whitespace-nowrap">
                      {!isVoid ? (
                        <button
                          onClick={() => onVoidExit(sal.id)}
                          className="text-red-400 hover:text-red-300 p-1 text-xs"
                          title="Anular Vale de Salida"
                        >
                          <Ban className="w-3.5 h-3.5" />
                        </button>
                      ) : (
                        '-'
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        <div className="p-3 bg-slate-950/80 border-t border-slate-800 flex flex-wrap items-center justify-between gap-2 text-xs">
          <span className="text-slate-400 font-mono">
            Mostrando {exits.length > 0 ? `${startIdx + 1}-${Math.min(startIdx + ITEMS_PER_PAGE, exits.length)}` : '0'} de {exits.length} vales de salida
          </span>
          <div className="flex items-center gap-1.5 font-mono">
            <button
              disabled={currentPage <= 1}
              onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
              className="px-2.5 py-1 rounded bg-slate-900 hover:bg-slate-800 border border-slate-800 text-slate-300 disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1"
            >
              <ChevronLeft className="w-3 h-3" />
              <span>Anterior</span>
            </button>
            <span className="px-3 py-1 font-bold text-amber-400 bg-slate-900 rounded border border-slate-800">
              Pág. {currentPage} / {totalPages}
            </span>
            <button
              disabled={currentPage >= totalPages}
              onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
              className="px-2.5 py-1 rounded bg-slate-900 hover:bg-slate-800 border border-slate-800 text-slate-300 disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1"
            >
              <span>Siguiente</span>
              <ChevronRight className="w-3 h-3" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
