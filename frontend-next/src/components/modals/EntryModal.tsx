'use client';
import React, { useState } from 'react';
import { X, ArrowDownLeft, Plus, Trash2 } from 'lucide-react';
import { Supplier, CostCenter, Personnel, Product } from '@/types';

interface EntryModalProps {
  isOpen: boolean;
  onClose: () => void;
  products: Product[];
  suppliers: Supplier[];
  costCenters: CostCenter[];
  personnel: Personnel[];
  onCreateEntry: (data: any) => Promise<void>;
}

export const EntryModal: React.FC<EntryModalProps> = ({
  isOpen,
  onClose,
  products,
  suppliers,
  costCenters,
  personnel,
  onCreateEntry
}) => {
  const [tipoEntrada, setTipoEntrada] = useState<'compra' | 'carga_directa'>('compra');
  const [idProveedor, setIdProveedor] = useState('');
  const [numeroNotaEntrega, setNumeroNotaEntrega] = useState('');
  const [idCentroCosto, setIdCentroCosto] = useState('');
  const [idPersonal, setIdPersonal] = useState('');
  const [observaciones, setObservaciones] = useState('');
  const [loading, setLoading] = useState(false);

  const [items, setItems] = useState<Array<{ id_producto: string; cantidad: string; costo_total: string }>>([
    { id_producto: products[0]?.id ? String(products[0].id) : '', cantidad: '', costo_total: '' }
  ]);

  if (!isOpen) return null;

  const addItemRow = () => {
    setItems((prev) => [
      ...prev,
      { id_producto: products[0]?.id ? String(products[0].id) : '', cantidad: '', costo_total: '' }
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
        cantidad: parseFloat(it.cantidad) || 0,
        costo_total: parseFloat(it.costo_total) || 0
      }))
      .filter((d) => d.id_producto && d.cantidad > 0 && d.costo_total >= 0);

    if (detalles.length === 0) {
      alert('Debe agregar al menos un producto válido a la entrada');
      return;
    }

    setLoading(true);
    try {
      const payload: any = {
        tipo_entrada: tipoEntrada,
        id_proveedor: parseInt(idProveedor) || null,
        numero_nota_entrega: numeroNotaEntrega.trim() || null,
        observaciones: observaciones.trim() || null,
        detalles
      };

      if (tipoEntrada === 'carga_directa') {
        payload.id_centro_costo_destino = parseInt(idCentroCosto);
        payload.id_personal_recibe = parseInt(idPersonal);
      }

      await onCreateEntry(payload);
      onClose();
      setItems([{ id_producto: products[0]?.id ? String(products[0].id) : '', cantidad: '', costo_total: '' }]);
      setNumeroNotaEntrega('');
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
            <ArrowDownLeft className="w-4 h-4 text-sky-400" />
            Crear Vale de Entrada / Compra
          </h3>
          <button onClick={onClose} className="text-slate-400 hover:text-white">
            <X className="w-4 h-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-4 space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label className="block text-[11px] font-medium text-slate-300 mb-1">Tipo de Entrada</label>
              <select
                value={tipoEntrada}
                onChange={(e) => setTipoEntrada(e.target.value as any)}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-sky-500"
              >
                <option value="compra">Compra (Almacén General)</option>
                <option value="carga_directa">Carga Directa a Frente</option>
              </select>
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-300 mb-1">Proveedor</label>
              <select
                value={idProveedor}
                onChange={(e) => setIdProveedor(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-sky-500"
              >
                <option value="">Seleccione proveedor...</option>
                {suppliers.map((s) => (
                  <option key={s.id} value={s.id}>{s.razon_social}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-300 mb-1">N° Factura / Nota Entrega</label>
              <input
                type="text"
                value={numeroNotaEntrega}
                onChange={(e) => setNumeroNotaEntrega(e.target.value)}
                placeholder="ej. FAC-1002"
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white font-mono uppercase focus:outline-none focus:border-sky-500"
              />
            </div>
          </div>

          {/* Carga Directa Fields */}
          {tipoEntrada === 'carga_directa' && (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 p-3 bg-amber-500/10 border border-amber-500/20 rounded-xl">
              <div>
                <label className="block text-[11px] font-bold text-amber-300 mb-1">Centro de Costo Destino *</label>
                <select
                  required
                  value={idCentroCosto}
                  onChange={(e) => setIdCentroCosto(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-amber-500"
                >
                  <option value="">Seleccione frente...</option>
                  {costCenters.map((cc) => (
                    <option key={cc.id} value={cc.id}>{cc.nombre}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-[11px] font-bold text-amber-300 mb-1">Personal que Recibe en Sitio *</label>
                <select
                  required
                  value={idPersonal}
                  onChange={(e) => setIdPersonal(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-amber-500"
                >
                  <option value="">Seleccione personal...</option>
                  {personnel.map((p) => (
                    <option key={p.id} value={p.id}>{p.nombre_completo} ({p.cargo})</option>
                  ))}
                </select>
              </div>
            </div>
          )}

          {/* Items Container */}
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <label className="text-[11px] font-bold text-slate-300 uppercase">Materiales / Insumos Recibidos</label>
              <button
                type="button"
                onClick={addItemRow}
                className="text-xs text-sky-400 hover:text-sky-300 flex items-center gap-1 font-semibold"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>Agregar Producto</span>
              </button>
            </div>

            <div className="space-y-2 max-h-56 overflow-y-auto pr-1">
              {items.map((row, idx) => (
                <div key={idx} className="grid grid-cols-12 gap-2 items-center bg-slate-950 p-2 rounded-lg border border-slate-800">
                  <div className="col-span-6">
                    <select
                      value={row.id_producto}
                      onChange={(e) => updateItem(idx, 'id_producto', e.target.value)}
                      className="w-full bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white focus:outline-none focus:border-sky-500"
                    >
                      {products.map((p) => (
                        <option key={p.id} value={p.id}>
                          {p.nombre} ({p.unidad_medida_abreviatura || 'UND'})
                        </option>
                      ))}
                    </select>
                  </div>
                  <div className="col-span-2">
                    <input
                      type="number"
                      step="any"
                      required
                      placeholder="Cant."
                      value={row.cantidad}
                      onChange={(e) => updateItem(idx, 'cantidad', e.target.value)}
                      className="w-full bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white font-mono focus:outline-none focus:border-sky-500"
                    />
                  </div>
                  <div className="col-span-3">
                    <input
                      type="number"
                      step="any"
                      required
                      placeholder="Costo Total $"
                      value={row.costo_total}
                      onChange={(e) => updateItem(idx, 'costo_total', e.target.value)}
                      className="w-full bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white font-mono focus:outline-none focus:border-sky-500"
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
              ))}
            </div>
          </div>

          <div>
            <label className="block text-[11px] font-medium text-slate-300 mb-1">Observaciones</label>
            <input
              type="text"
              value={observaciones}
              onChange={(e) => setObservaciones(e.target.value)}
              placeholder="Notas adicionales..."
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-sky-500"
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
              className="px-4 py-1.5 bg-sky-600 hover:bg-sky-500 text-white rounded-lg text-xs font-semibold shadow-md shadow-sky-600/20 disabled:opacity-50"
            >
              {loading ? 'Generando Vale...' : 'Guardar Vale de Entrada'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
