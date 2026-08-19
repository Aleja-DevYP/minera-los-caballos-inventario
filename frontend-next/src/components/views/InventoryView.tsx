'use client';
import React, { useState, useMemo } from 'react';
import { 
  Search, 
  AlertCircle, 
  Plus, 
  Printer, 
  ChevronLeft, 
  ChevronRight 
} from 'lucide-react';
import { Product, Category } from '@/types';
import { formatCurrency, formatNumber } from '@/lib/utils';

interface InventoryViewProps {
  products: Product[];
  categories: Category[];
  onOpenCreateModal: () => void;
  onPrintReport: (type: 'inventory', options?: { categoryId?: string; onlyLowStock?: boolean }) => void;
}

const ITEMS_PER_PAGE = 25;

export const InventoryView: React.FC<InventoryViewProps> = ({
  products,
  categories,
  onOpenCreateModal,
  onPrintReport
}) => {
  const [search, setSearch] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [onlyLowStock, setOnlyLowStock] = useState(false);
  const [currentPage, setCurrentPage] = useState(1);

  const filteredProducts = useMemo(() => {
    return products.filter((p) => {
      const q = search.trim().toLowerCase();
      const matchSearch = p.nombre.toLowerCase().includes(q) || String(p.id).includes(q);
      const matchCat = categoryFilter ? p.id_categoria === parseInt(categoryFilter) : true;
      const inv = p.inventario || { stock_actual: 0, stock_minimo: 0 };
      const matchLow = onlyLowStock ? inv.stock_actual <= inv.stock_minimo : true;
      return matchSearch && matchCat && matchLow;
    });
  }, [products, search, categoryFilter, onlyLowStock]);

  const totalPages = Math.ceil(filteredProducts.length / ITEMS_PER_PAGE) || 1;
  const startIdx = (currentPage - 1) * ITEMS_PER_PAGE;
  const pageItems = filteredProducts.slice(startIdx, startIdx + ITEMS_PER_PAGE);

  const handleSearchChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setSearch(e.target.value);
    setCurrentPage(1);
  };

  const handleCategoryChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setCategoryFilter(e.target.value);
    setCurrentPage(1);
  };

  return (
    <div className="space-y-4">
      {/* Filtros Responsivos */}
      <div className="bg-slate-900/90 p-3 sm:p-4 rounded-xl border border-slate-800 space-y-3 shadow-md">
        {/* Fila 1: Buscador y Selector */}
        <div className="flex flex-col md:flex-row gap-2.5">
          <div className="relative flex-1">
            <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              value={search}
              onChange={handleSearchChange}
              placeholder="Buscar por código SKU, nombre de material..."
              className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-4 py-2.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-amber-500"
            />
          </div>
          <div className="relative md:w-64 shrink-0">
            <select
              value={categoryFilter}
              onChange={handleCategoryChange}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2.5 text-xs text-slate-200 focus:outline-none focus:border-amber-500"
            >
              <option value="">Todas las Categorías</option>
              {categories.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.nombre}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Fila 2: Botones de Acción */}
        <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-800/60">
          <div className="flex flex-wrap items-center gap-2 flex-1 sm:flex-none">
            <button
              onClick={() => {
                setOnlyLowStock(!onlyLowStock);
                setCurrentPage(1);
              }}
              className={`px-3 py-2 rounded-lg border text-xs font-medium transition-colors flex items-center gap-1.5 ${
                onlyLowStock
                  ? 'bg-red-500/20 text-red-400 border-red-500/40'
                  : 'border-slate-800 text-slate-400 hover:text-red-400'
              }`}
            >
              <AlertCircle className="w-3.5 h-3.5" />
              <span>Solo Stock Bajo</span>
            </button>
            <button
              onClick={() => onPrintReport('inventory', { categoryId: categoryFilter, onlyLowStock })}
              className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-amber-400 border border-slate-700 text-xs font-semibold flex items-center gap-1.5 shadow transition-all"
              title="Imprimir reporte con los filtros actuales"
            >
              <Printer className="w-3.5 h-3.5" />
              <span>Imprimir Reporte</span>
            </button>
            <button
              onClick={() => onPrintReport('inventory', { categoryId: categoryFilter, onlyLowStock: true })}
              className="px-3 py-2 rounded-lg bg-red-950/60 hover:bg-red-900/80 text-red-300 border border-red-800/60 text-xs font-semibold flex items-center gap-1.5 shadow transition-all"
              title="Generar informe directo de alerta de reabastecimiento y stock crítico"
            >
              <AlertCircle className="w-3.5 h-3.5 text-red-400" />
              <span>Reporte Stock Bajo (PDF)</span>
            </button>
          </div>
          <button
            onClick={onOpenCreateModal}
            className="px-3.5 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow-md shadow-emerald-600/20"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>Nuevo Producto</span>
          </button>
        </div>
      </div>

      {/* Tabla de Productos */}
      <div className="bg-slate-900/80 border border-slate-800 rounded-xl overflow-hidden shadow-lg">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300 min-w-[760px]">
            <thead className="bg-slate-950/80 text-slate-400 uppercase font-mono text-[10px] border-b border-slate-800">
              <tr>
                <th className="px-4 py-3 whitespace-nowrap">SKU</th>
                <th className="px-4 py-3 min-w-[200px]">Nombre del Material</th>
                <th className="px-4 py-3 min-w-[150px]">Categoría</th>
                <th className="px-4 py-3 text-center whitespace-nowrap">UMB</th>
                <th className="px-4 py-3 text-right whitespace-nowrap">Stock Mínimo</th>
                <th className="px-4 py-3 text-right whitespace-nowrap">Stock Actual</th>
                <th className="px-4 py-3 text-right whitespace-nowrap">Costo Promedio (PMP)</th>
                <th className="px-4 py-3 text-right whitespace-nowrap">Valor Total ($ USD)</th>
                <th className="px-4 py-3 text-center whitespace-nowrap">Estado</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800 font-mono">
              {pageItems.map((p) => {
                const inv = p.inventario || { stock_actual: 0, stock_minimo: 0, costo_unitario_promedio: 0, costo_total: 0 };
                const isZero = inv.stock_actual === 0;
                const isLow = inv.stock_actual <= inv.stock_minimo && inv.stock_actual > 0;

                return (
                  <tr key={p.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="px-4 py-2.5 font-bold text-amber-400 whitespace-nowrap">{p.id}</td>
                    <td className="px-4 py-2.5 font-sans font-medium text-white">{p.nombre}</td>
                    <td className="px-4 py-2.5 font-sans text-slate-400 text-[11px]">{p.nombre_categoria || '-'}</td>
                    <td className="px-4 py-2.5 text-center font-bold text-slate-300 whitespace-nowrap">{p.unidad_medida_abreviatura || 'UND'}</td>
                    <td className="px-4 py-2.5 text-right text-slate-400 whitespace-nowrap">{formatNumber(inv.stock_minimo)}</td>
                    <td className={`px-4 py-2.5 text-right font-bold whitespace-nowrap ${inv.stock_actual > 0 ? 'text-white' : 'text-slate-500'}`}>
                      {formatNumber(inv.stock_actual)}
                    </td>
                    <td className="px-4 py-2.5 text-right text-emerald-400 whitespace-nowrap font-mono">{formatCurrency(inv.costo_unitario_promedio)}</td>
                    <td className="px-4 py-2.5 text-right font-bold text-white whitespace-nowrap font-mono">{formatCurrency(inv.costo_total)}</td>
                    <td className="px-4 py-2.5 text-center whitespace-nowrap">
                      {isZero ? (
                        <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-400 text-[10px]">SIN STOCK</span>
                      ) : isLow ? (
                        <span className="px-2 py-0.5 rounded bg-red-500/20 text-red-400 text-[10px] animate-pulse">REABASTECER</span>
                      ) : (
                        <span className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 text-[10px]">ÓPTIMO</span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        {/* Paginación */}
        <div className="p-3 bg-slate-950/80 border-t border-slate-800 flex flex-wrap items-center justify-between gap-2 text-xs">
          <span className="text-slate-400 font-mono">
            Mostrando {filteredProducts.length > 0 ? `${startIdx + 1}-${Math.min(startIdx + ITEMS_PER_PAGE, filteredProducts.length)}` : '0'} de {filteredProducts.length} productos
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
