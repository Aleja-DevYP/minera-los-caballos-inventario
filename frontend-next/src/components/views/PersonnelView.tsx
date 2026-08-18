'use client';
import React from 'react';
import { Plus, Users, Badge, Layers } from 'lucide-react';
import { Personnel } from '@/types';

interface PersonnelViewProps {
  personnel: Personnel[];
  onOpenCreateModal: () => void;
}

export const PersonnelView: React.FC<PersonnelViewProps> = ({ personnel, onOpenCreateModal }) => {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between bg-slate-900/60 p-3 sm:p-4 rounded-xl border border-slate-800">
        <div className="text-xs text-slate-300 font-medium">
          Nómina de Personal Autorizado para Despachos y Consumo de Almacén
        </div>
        <button
          onClick={onOpenCreateModal}
          className="px-3.5 py-1.5 bg-cyan-600 hover:bg-cyan-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow-md shadow-cyan-600/20"
        >
          <Plus className="w-3.5 h-3.5" />
          <span>Registrar Personal</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {personnel.map((p) => (
          <div
            key={p.id}
            className="bg-slate-900/80 border border-slate-800 p-4 rounded-xl space-y-2 hover:border-cyan-500/40 transition-colors shadow-lg"
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-cyan-400 font-mono">{p.cedula}</span>
              <span className="px-1.5 py-0.5 rounded bg-emerald-500/10 text-emerald-400 text-[10px]">AUTORIZADO</span>
            </div>
            <h4 className="text-sm font-bold text-white uppercase">{p.nombre_completo}</h4>
            <div className="text-xs text-slate-400 space-y-1">
              <p className="text-amber-400 font-medium font-sans flex items-center gap-1.5">
                <Badge className="w-3.5 h-3.5" />
                <span>Cargo: {p.cargo}</span>
              </p>
              <p className="text-slate-400 font-sans flex items-center gap-1.5">
                <Layers className="w-3.5 h-3.5" />
                <span>Destino: {p.nombre_centro_costo || 'General'}</span>
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
