'use client';
import React, { useState } from 'react';
import { Plus, Printer, Ban, ChevronLeft, ChevronRight } from 'lucide-react';
import { Entry } from '@/types';
import { formatCurrency, formatDate } from '@/lib/utils';

interface EntriesViewProps {
  entries: Entry[];
  onOpenCreateModal: () => void;
  onVoidEntry: (id: number) => void;
  onPrintReport: (type: 'entries') => void;
}

const ITEMS_PER_PAGE = 15;

export const EntriesView: React.FC<EntriesViewProps> = ({
  entries,
  onOpenCreateModal,
  onVoidEntry,
  onPrintReport
}) => {
  const [currentPage, setCurrentPage] = useState(1);
  const totalPages = Math.ceil(entries.length / ITEMS_PER_PAGE) || 1;
  const startIdx = (currentPage - 1) * ITEMS_PER_PAGE;
  const pageItems = entries.slice(startIdx, startIdx + ITEMS_PER_PAGE);

  return (
    <div className="space-y-4">
      {/* Action Header */}
      <div className="flex flex-wrap items-center justify-between gap-2 bg-slate-900/60 p-3 sm:p-4 rounded-xl border border-slate-800">
        <div className="text-xs text-slate-300 font-medium">
          Registro de Compras, Facturas, Notas de Entrega y Carga Directa
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => onPrintReport('entries')}
            className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-amber-400 border border-slate-700 rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow"
          >
            <Printer className="w-3.5 h-3.5" />
            <span>Imprimir Reporte Entradas</span>
          </button>
          <button
            onClick={onOpenCreateModal}
            className="px-3.5 py-1.5 bg-sky-600 hover:bg-sky-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow-md shadow-sky-600/20"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>Crear Entrada</span>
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
                <th className="px-4 py-3 min-w-[200px]">Proveedor / Nota Entrega</th>
                <th className="px-4 py-3 whitespace-nowrap">Tipo</th>
                <th className="px-4 py-3 min-w-[180px]">Destino / Quien Recibe</th>
                <th className="px-4 py-3 text-center whitespace-nowrap">Estado</th>
                <th className="px-4 py-3 text-center whitespace-nowrap">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800 font-mono">
              {pageItems.map((ent) => {
                const isDirect = ent.tipo_entrada === 'carga_directa';
                const isVoid = ent.estado === 'anulado';

                return (
                  <tr key={ent.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="px-4 py-2.5 font-bold text-sky-400 whitespace-nowrap">{ent.numero_entrada}</td>
                    <td className="px-4 py-2.5 text-slate-400 whitespace-nowrap">{formatDate(ent.fecha)}</td>
                    <td className="px-4 py-2.5 text-white font-sans">
                      {ent.nombre_proveedor || '-'} <span className="text-slate-400 text-xs font-mono">({ent.numero_nota_entrega || 'S/N'})</span>
                    </td>
                    <td className="px-4 py-2.5 whitespace-nowrap">
                      {isDirect ? (
                        <span className="px-2 py-0.5 rounded bg-amber-500/10 text-amber-400 text-[10px] font-bold">CARGA DIRECTA</span>
                      ) : (
                        <span className="px-2 py-0.5 rounded bg-sky-500/10 text-sky-400 text-[10px] font-bold">INVENTARIO</span>
                      )}
                    </td>
                    <td className="px-4 py-2.5 text-slate-300 font-sans">
                      {isDirect
                        ? `${ent.nombre_centro_costo_destino} (${ent.nombre_personal_recibe})`
                        : 'Almacén Central'}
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
                          onClick={() => onVoidEntry(ent.id)}
                          className="text-red-400 hover:text-red-300 p-1 text-xs"
                          title="Anular Vale de Entrada"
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
            Mostrando {entries.length > 0 ? `${startIdx + 1}-${Math.min(startIdx + ITEMS_PER_PAGE, entries.length)}` : '0'} de {entries.length} vales de entrada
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
            <span className="px-3 py-1 font-bold text-sky-400 bg-slate-900 rounded border border-slate-800">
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
