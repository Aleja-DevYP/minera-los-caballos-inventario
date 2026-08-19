'use client';
import React from 'react';
import { Plus, Building2, Phone, Mail, MapPin } from 'lucide-react';
import { Supplier } from '@/types';

interface SuppliersViewProps {
  suppliers: Supplier[];
  onOpenCreateModal: () => void;
}

export const SuppliersView: React.FC<SuppliersViewProps> = ({ suppliers, onOpenCreateModal }) => {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between bg-slate-900/60 p-3 sm:p-4 rounded-xl border border-slate-800">
        <div className="text-xs text-slate-300 font-medium">
          Directorio y Registro Fiscal de Proveedores Autorizados
        </div>
        <button
          onClick={onOpenCreateModal}
          className="px-3.5 py-1.5 bg-purple-600 hover:bg-purple-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow-md shadow-purple-600/20"
        >
          <Plus className="w-3.5 h-3.5" />
          <span>Nuevo Proveedor</span>
        </button>
      </div>

      {suppliers.length === 0 ? (
        <div className="bg-slate-900/40 border border-dashed border-slate-800 rounded-2xl p-12 text-center space-y-3 shadow-inner">
          <div className="w-12 h-12 rounded-xl bg-purple-500/10 text-purple-400 flex items-center justify-center mx-auto">
            <Building2 className="w-6 h-6" />
          </div>
          <h3 className="text-sm font-bold text-white">No hay proveedores registrados</h3>
          <p className="text-xs text-slate-400 max-w-sm mx-auto">
            La lista de proveedores está limpia. Puedes comenzar a registrar tus proveedores oficiales y casas comerciales directamente.
          </p>
          <button
            onClick={onOpenCreateModal}
            className="px-4 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-lg text-xs font-semibold inline-flex items-center gap-1.5 shadow-lg shadow-purple-600/20 transition-all"
          >
            <Plus className="w-4 h-4" />
            <span>Registrar Primer Proveedor</span>
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {suppliers.map((s) => (
            <div
              key={s.id}
              className="bg-slate-900/80 border border-slate-800 p-4 rounded-xl space-y-3 hover:border-purple-500/40 transition-colors shadow-lg"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-purple-400 font-mono">{s.documento_fiscal || 'S/RIF'}</span>
                <span className="px-1.5 py-0.5 rounded bg-emerald-500/10 text-emerald-400 text-[10px]">ACTIVO</span>
              </div>
              <h4 className="text-sm font-bold text-white uppercase">{s.razon_social}</h4>
              <div className="text-xs text-slate-400 space-y-1.5">
                <p className="flex items-center gap-1.5">
                  <Building2 className="w-3.5 h-3.5 text-slate-500" />
                  <span>Contacto: {s.persona_contacto || 'No registrado'}</span>
                </p>
                <p className="flex items-center gap-1.5">
                  <Phone className="w-3.5 h-3.5 text-slate-500" />
                  <span>{s.telefono || 'Sin teléfono'}</span>
                </p>
                <p className="flex items-center gap-1.5">
                  <Mail className="w-3.5 h-3.5 text-slate-500" />
                  <span>{s.correo || 'Sin correo'}</span>
                </p>
                <p className="flex items-center gap-1.5 font-sans">
                  <MapPin className="w-3.5 h-3.5 text-slate-500" />
                  <span>{s.direccion || 'No especificada'}</span>
                </p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
