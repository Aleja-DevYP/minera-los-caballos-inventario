'use client';
import React, { useState } from 'react';
import { Plus, Building2, Edit2, Trash2, Search, MapPin, Users, ArrowUpRight } from 'lucide-react';
import { CostCenter, Personnel, Exit } from '@/types';

interface CostCentersViewProps {
  costCenters: CostCenter[];
  personnel?: Personnel[];
  exits?: Exit[];
  onOpenCreateModal: () => void;
  onOpenEditModal: (costCenter: CostCenter) => void;
  onDeleteCostCenter: (id: number) => void;
}

export const CostCentersView: React.FC<CostCentersViewProps> = ({
  costCenters,
  personnel = [],
  exits = [],
  onOpenCreateModal,
  onOpenEditModal,
  onDeleteCostCenter
}) => {
  const [search, setSearch] = useState('');

  const filtered = costCenters.filter((cc) => {
    const q = search.trim().toLowerCase();
    return !q || cc.nombre.toLowerCase().includes(q) || (cc.descripcion && cc.descripcion.toLowerCase().includes(q));
  });

  return (
    <div className="space-y-4">
      {/* Action Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/60 p-3.5 sm:p-4 rounded-xl border border-slate-800 shadow-md">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-amber-500/10 text-amber-400">
            <Building2 className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-xs font-bold text-white uppercase tracking-tight">Centros de Costo y Frentes Mineros</h3>
            <p className="text-[11px] text-slate-400">Destinos autorizados para imputación de consumo y vales de despacho</p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <div className="relative w-48 sm:w-64">
            <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Buscar frente o centro..."
              className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-3 py-1.5 text-xs text-white focus:outline-none focus:border-amber-500"
            />
          </div>
          <button
            onClick={onOpenCreateModal}
            className="px-3.5 py-1.5 bg-gradient-to-r from-amber-500 to-yellow-400 hover:from-amber-400 hover:to-yellow-300 text-slate-950 font-bold rounded-lg text-xs flex items-center gap-1.5 shadow-lg shadow-amber-500/20 transition-all shrink-0"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>Nuevo Centro</span>
          </button>
        </div>
      </div>

      {/* Grid de Centros de Costo */}
      {filtered.length === 0 ? (
        <div className="bg-slate-900/40 border border-dashed border-slate-800 rounded-2xl p-12 text-center space-y-3">
          <div className="w-12 h-12 rounded-xl bg-amber-500/10 text-amber-400 flex items-center justify-center mx-auto">
            <Building2 className="w-6 h-6" />
          </div>
          <h4 className="text-sm font-bold text-white">No se encontraron centros de costo</h4>
          <p className="text-xs text-slate-400 max-w-sm mx-auto">
            Puedes registrar un nuevo frente minero, planta o taller para empezar a imputar consumos.
          </p>
          <button
            onClick={onOpenCreateModal}
            className="px-4 py-2 bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold rounded-lg text-xs inline-flex items-center gap-1.5 shadow"
          >
            <Plus className="w-4 h-4" />
            <span>Crear Primer Centro de Costo</span>
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filtered.map((cc) => {
            const personalCount = personnel.filter((p) => p.id_centro_costo === cc.id).length;
            const exitsCount = exits.filter((e) => e.id_centro_costo === cc.id).length;

            return (
              <div
                key={cc.id}
                className="bg-slate-900/80 border border-slate-800 hover:border-amber-500/40 p-4 rounded-xl space-y-3 transition-colors shadow-lg flex flex-col justify-between"
              >
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded bg-slate-950 text-slate-400 border border-slate-800">
                      ID: #{cc.id}
                    </span>
                    <span className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 text-[10px] font-bold">
                      ACTIVO
                    </span>
                  </div>

                  <h4 className="text-sm font-bold text-white uppercase tracking-tight flex items-center gap-1.5">
                    <MapPin className="w-4 h-4 text-amber-400 shrink-0" />
                    <span>{cc.nombre}</span>
                  </h4>

                  <p className="text-xs text-slate-400 line-clamp-2 min-h-[32px]">
                    {cc.descripcion || 'Sin descripción adicional registrada.'}
                  </p>
                </div>

                {/* Métricas y Botones de Acción */}
                <div className="pt-3 border-t border-slate-800/80 flex items-center justify-between">
                  <div className="flex items-center gap-3 text-[11px] text-slate-400">
                    <span className="flex items-center gap-1" title="Personal asignado">
                      <Users className="w-3.5 h-3.5 text-sky-400" />
                      <strong>{personalCount}</strong>
                    </span>
                    <span className="flex items-center gap-1" title="Vales de salida despachados">
                      <ArrowUpRight className="w-3.5 h-3.5 text-amber-400" />
                      <strong>{exitsCount}</strong> vales
                    </span>
                  </div>

                  <div className="flex items-center gap-1.5">
                    <button
                      onClick={() => onOpenEditModal(cc)}
                      className="p-1.5 rounded-lg bg-slate-800 hover:bg-amber-500/20 text-slate-300 hover:text-amber-400 border border-slate-700 transition-colors flex items-center gap-1 text-xs font-medium"
                      title="Modificar nombre o descripción del centro de costo"
                    >
                      <Edit2 className="w-3.5 h-3.5" />
                      <span>Modificar</span>
                    </button>
                    <button
                      onClick={() => onDeleteCostCenter(cc.id)}
                      className="p-1.5 rounded-lg bg-slate-800 hover:bg-red-500/20 text-slate-400 hover:text-red-400 border border-slate-700 transition-colors"
                      title="Desactivar centro de costo"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
