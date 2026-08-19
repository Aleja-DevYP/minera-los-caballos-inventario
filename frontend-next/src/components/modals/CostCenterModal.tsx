'use client';
import React, { useState, useEffect } from 'react';
import { X, Building2, Save } from 'lucide-react';
import { CostCenter } from '@/types';

interface CostCenterModalProps {
  isOpen: boolean;
  onClose: () => void;
  costCenterToEdit?: CostCenter | null;
  onSave: (data: { id?: number; nombre: string; descripcion?: string }) => Promise<void>;
}

export const CostCenterModal: React.FC<CostCenterModalProps> = ({
  isOpen,
  onClose,
  costCenterToEdit,
  onSave
}) => {
  const [nombre, setNombre] = useState('');
  const [descripcion, setDescripcion] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (costCenterToEdit) {
      setNombre(costCenterToEdit.nombre || '');
      setDescripcion(costCenterToEdit.descripcion || '');
    } else {
      setNombre('');
      setDescripcion('');
    }
    setError('');
  }, [costCenterToEdit, isOpen]);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!nombre.trim()) {
      setError('El nombre del centro de costo es obligatorio');
      return;
    }

    setLoading(true);
    setError('');
    try {
      await onSave({
        id: costCenterToEdit?.id,
        nombre: nombre.trim().toUpperCase(),
        descripcion: descripcion.trim() || undefined
      });
      onClose();
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Error al guardar el centro de costo');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-md overflow-hidden shadow-2xl space-y-4 p-6">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3">
          <div className="flex items-center gap-2">
            <div className="p-2 rounded-lg bg-amber-500/10 text-amber-400">
              <Building2 className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white uppercase">
                {costCenterToEdit ? 'Modificar Centro de Costo' : 'Nuevo Centro de Costo'}
              </h3>
              <p className="text-xs text-slate-400">Frente de Producción, Mina o Taller</p>
            </div>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-white p-1 rounded-lg">
            <X className="w-4 h-4" />
          </button>
        </div>

        {error && (
          <div className="p-3 rounded-lg bg-red-500/10 border border-red-500/30 text-red-400 text-xs font-medium">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1">
              Nombre del Centro de Costo / Frente <span className="text-red-400">*</span>
            </label>
            <input
              type="text"
              required
              value={nombre}
              onChange={(e) => setNombre(e.target.value)}
              placeholder="Ej. PLANTA CLEIBERT, JUMBO 325, MINA -50..."
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white uppercase focus:outline-none focus:border-amber-500"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1">Descripción / Ubicación</label>
            <textarea
              rows={3}
              value={descripcion}
              onChange={(e) => setDescripcion(e.target.value)}
              placeholder="Detalles sobre la labor, ubicación o frente minero..."
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-amber-500"
            />
          </div>

          <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-800">
            <button
              type="button"
              onClick={onClose}
              className="px-3.5 py-2 rounded-lg text-xs font-semibold text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
            >
              Cancelar
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-4 py-2 bg-gradient-to-r from-amber-500 to-yellow-400 hover:from-amber-400 hover:to-yellow-300 text-slate-950 font-bold rounded-lg text-xs flex items-center gap-1.5 shadow-lg shadow-amber-500/20 disabled:opacity-50 transition-all"
            >
              <Save className="w-3.5 h-3.5" />
              <span>{loading ? 'Guardando...' : costCenterToEdit ? 'Actualizar Cambios' : 'Registrar Centro de Costo'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
