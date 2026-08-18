'use client';
import React, { useState } from 'react';
import { X, ArrowUpRight, Plus, Trash2 } from 'lucide-react';
import { CostCenter, Personnel, Product } from '@/types';

interface ExitModalProps {
  isOpen: boolean;
  onClose: () => void;
  products: Product[];
  costCenters: CostCenter[];
  personnel: Personnel[];
  onCreateExit: (data: any) => Promise<void>;
}

export const ExitModal: React.FC<ExitModalProps> = ({
  isOpen,
  onClose,
  products,
  costCenters,
  personnel,
  onCreateExit
}) => {
  const [idCentroCosto, setIdCentroCosto] = useState('');
  const [idPersonal, setIdPersonal] = useState('');
  const [observaciones, setObservaciones] = useState('');
  const [loading, setLoading] = useState(false);

  const [items, setItems] = useState<Array<{ id_producto: string; cantidad: string }>>([
    { id_producto: products[0]?.id ? String(products[0].id) : '', cantidad: '' }
  ]);

  if (!isOpen) return null;

  const addItemRow = () => {
    setItems((prev) => [
      ...prev,
      { id_producto: products[0]?.id ? String(products[0].id) : '', cantidad: '' }
    ]);
  };

  const removeItemRow = (idx: number) => {
    if (items.length <= 1) return;
    setItems((prev) => prev.filter((_, i) => i !== idx));
  };

  const updateItem = (idx: number, field: string, value: string) => {
    setItems((prev) => {
      const copy = [...prev];
      copy[idx] = { ...copy[idx], [field]: value };
      return copy;
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const detalles = items
      .map((it) => ({
        id_producto: parseInt(it.id_producto),
        cantidad: parseFloat(it.cantidad) || 0
      }))
      .filter((d) => d.id_producto && d.cantidad > 0);

    if (detalles.length === 0) {
      alert('Debe agregar al menos un material con cantidad válida');
      return;
    }

    setLoading(true);
    try {
      await onCreateExit({
        id_centro_costo: parseInt(idCentroCosto),
        id_personal_autorizado: parseInt(idPersonal),
        observaciones: observaciones.trim() || null,
        detalles
      });
      onClose();
      setItems([{ id_producto: products[0]?.id ? String(products[0].id) : '', cantidad: '' }]);
      setObservaciones('');
    } catch (err) {
      // error handled in parent
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-2 sm:p-4 overflow-y-auto">
      <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-2xl overflow-hidden shadow-2xl my-auto">
        <div className="p-4 border-b border-slate-800 flex items-center justify-between bg-slate-900/50">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <ArrowUpRight className="w-4 h-4 text-amber-400" />
            Crear Vale de Salida / Despacho
          </h3>
          <button onClick={onClose} className="text-slate-400 hover:text-white">
            <X className="w-4 h-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-4 space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-[11px] font-medium text-slate-300 mb-1">Centro de Costo / Destino *</label>
              <select
                required
                value={idCentroCosto}
                onChange={(e) => setIdCentroCosto(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-amber-500"
              >
                <option value="">Seleccione frente de consumo...</option>
                {costCenters.map((cc) => (
                  <option key={cc.id} value={cc.id}>{cc.nombre}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-300 mb-1">Personal Autorizado *</label>
              <select
                required
                value={idPersonal}
                onChange={(e) => setIdPersonal(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-amber-500"
              >
                <option value="">Seleccione trabajador...</option>
                {personnel.map((p) => (
                  <option key={p.id} value={p.id}>{p.nombre_completo} ({p.cargo})</option>
                ))}
              </select>
            </div>
          </div>

          {/* Items */}
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <label className="text-[11px] font-bold text-slate-300 uppercase">Materiales a Despachar</label>
              <button
                type="button"
                onClick={addItemRow}
                className="text-xs text-amber-400 hover:text-amber-300 flex items-center gap-1 font-semibold"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>Agregar Producto</span>
              </button>
            </div>

            <div className="space-y-2 max-h-56 overflow-y-auto pr-1">
              {items.map((row, idx) => {
                const prod = products.find((p) => String(p.id) === row.id_producto);
                const currentStock = prod?.inventario?.stock_actual || 0;

                return (
                  <div key={idx} className="grid grid-cols-12 gap-2 items-center bg-slate-950 p-2 rounded-lg border border-slate-800">
                    <div className="col-span-8">
                      <select
                        value={row.id_producto}
                        onChange={(e) => updateItem(idx, 'id_producto', e.target.value)}
                        className="w-full bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white focus:outline-none focus:border-amber-500"
                      >
                        {products.map((p) => (
                          <option key={p.id} value={p.id}>
                            {p.nombre} (Stock: {p.inventario?.stock_actual || 0} {p.unidad_medida_abreviatura || 'UND'})
                          </option>
                        ))}
                      </select>
                    </div>
                    <div className="col-span-3">
                      <input
                        type="number"
                        step="any"
                        required
                        placeholder={`Máx: ${currentStock}`}
                        value={row.cantidad}
                        onChange={(e) => updateItem(idx, 'cantidad', e.target.value)}
                        className="w-full bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white font-mono focus:outline-none focus:border-amber-500"
                      />
                    </div>
                    <div className="col-span-1 text-center">
                      <button
                        type="button"
                        onClick={() => removeItemRow(idx)}
                        className="text-slate-500 hover:text-red-400 p-1"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div>
            <label className="block text-[11px] font-medium text-slate-300 mb-1">Observaciones / Motivo</label>
            <input
              type="text"
              value={observaciones}
              onChange={(e) => setObservaciones(e.target.value)}
              placeholder="Destino específico, máquina..."
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-amber-500"
            />
          </div>

          <div className="pt-2 flex justify-end gap-2">
            <button
              type="button"
              onClick={onClose}
              className="px-3 py-1.5 rounded-lg border border-slate-800 text-xs font-medium text-slate-400 hover:text-white"
            >
              Cancelar
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-4 py-1.5 bg-amber-600 hover:bg-amber-500 text-white rounded-lg text-xs font-semibold shadow-md shadow-amber-600/20 disabled:opacity-50"
            >
              {loading ? 'Generando Vale...' : 'Guardar Vale de Salida'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
