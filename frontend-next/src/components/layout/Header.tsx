'use client';
import React from 'react';
import { Menu, Plus, ArrowDownLeft, ArrowUpRight, ShieldCheck } from 'lucide-react';

interface HeaderProps {
  currentView: string;
  onOpenMobileSidebar: () => void;
  onOpenEntryModal: () => void;
  onOpenExitModal: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  currentView,
  onOpenMobileSidebar,
  onOpenEntryModal,
  onOpenExitModal
}) => {
  const titles: Record<string, string> = {
    dashboard: 'Dashboard General',
    inventory: 'Inventario General & Stock',
    entries: 'Vales de Entrada',
    exits: 'Vales de Salida',
    'cost-centers': 'Centros de Costo & Frentes Mineros',
    suppliers: 'Directorio de Proveedores',
    personnel: 'Personal Autorizado'
  };

  return (
    <header className="h-16 border-b border-slate-800/80 bg-slate-900/60 backdrop-blur-md px-4 sm:px-6 flex items-center justify-between sticky top-0 z-30">
      <div className="flex items-center gap-3">
        <button
          onClick={onOpenMobileSidebar}
          className="md:hidden p-2 rounded-lg bg-slate-800 text-slate-400 hover:text-white"
        >
          <Menu className="w-5 h-5" />
        </button>
        <div>
          <h2 className="text-base sm:text-lg font-bold text-white tracking-tight">
            {titles[currentView] || 'Inventario'}
          </h2>
          <div className="flex items-center gap-1.5 text-[10px] text-emerald-400 font-mono">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
            <span>PMP CONTABLE EN TIEMPO REAL (USD)</span>
          </div>
        </div>
      </div>

      {/* Quick Action Buttons */}
      <div className="flex items-center gap-2 sm:gap-3">
        <button
          onClick={onOpenEntryModal}
          className="px-3 py-1.5 bg-sky-600 hover:bg-sky-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow-md shadow-sky-600/20 transition-all"
        >
          <Plus className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">Entrada</span>
        </button>
        <button
          onClick={onOpenExitModal}
          className="px-3 py-1.5 bg-amber-600 hover:bg-amber-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow-md shadow-amber-600/20 transition-all"
        >
          <ArrowUpRight className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">Salida</span>
        </button>
      </div>
    </header>
  );
};
