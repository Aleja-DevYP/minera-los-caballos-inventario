'use client';
import React from 'react';
import { 
  DollarSign, 
  Boxes, 
  AlertTriangle, 
  Users, 
  Printer, 
  BarChart3, 
  PieChart as PieIcon,
  Loader2,
  Building2,
  TrendingDown,
  ArrowDownLeft,
  ArrowUpRight,
  Plus,
  Truck,
  ArrowRight,
  Sparkles,
  ClipboardList,
  ChevronRight
} from 'lucide-react';
import { DashboardStats, Exit } from '@/types';
import { formatCurrency, formatNumber } from '@/lib/utils';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
} from 'chart.js';
import { Bar, Doughnut } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

interface DashboardViewProps {
  stats: DashboardStats | null;
  exits?: Exit[];
  onNavigate: (view: string) => void;
  onOpenProductModal: () => void;
  onOpenEntryModal: () => void;
  onOpenExitModal: () => void;
  onPrintReport: (type: 'inventory' | 'entries' | 'exits' | 'dashboard', options?: { categoryId?: string; onlyLowStock?: boolean }) => void;
}

export const DashboardView: React.FC<DashboardViewProps> = ({ 
  stats, 
  exits = [], 
  onNavigate,
  onOpenProductModal,
  onOpenEntryModal,
  onOpenExitModal,
  onPrintReport 
}) => {
  if (!stats) {
    return (
      <div className="space-y-6">
        <div className="bg-slate-900/60 p-4 rounded-xl border border-slate-800 flex items-center justify-between animate-pulse">
          <div className="flex items-center gap-3">
            <Loader2 className="w-5 h-5 text-amber-400 animate-spin" />
            <div>
              <h3 className="text-sm font-bold text-white">Sincronizando con Base de Datos en la Nube...</h3>
              <p className="text-xs text-slate-400">Calculando indicadores financieros y balances en tiempo real</p>
            </div>
          </div>
        </div>

        {/* Skeleton Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="bg-slate-900/80 border border-slate-800 p-5 rounded-2xl animate-pulse space-y-3">
              <div className="w-8 h-8 rounded-xl bg-slate-800" />
              <div className="w-24 h-3 bg-slate-800 rounded" />
              <div className="w-32 h-6 bg-slate-800 rounded" />
            </div>
          ))}
        </div>
      </div>
    );
  }

  const topMaterials = stats.top_materiales_valor || [];

  const barData = {
    labels: topMaterials.map((m) => m.nombre),
    datasets: [
      {
        label: 'Valor Total ($ USD)',
        data: topMaterials.map((m) => m.valor_total),
        backgroundColor: 'rgba(245, 158, 11, 0.85)',
        borderColor: '#F59E0B',
        borderWidth: 1,
        borderRadius: 6,
      },
    ],
  };

  const barOptions = {
    indexAxis: 'y' as const,
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      tooltip: {
        callbacks: {
          label: (context: any) => ` $${context.raw?.toLocaleString('en-US', { minimumFractionDigits: 2 })} USD`,
        },
      },
    },
    scales: {
      x: {
        ticks: { color: '#94A3B8', font: { size: 10 } },
        grid: { color: '#1E293B' },
      },
      y: {
        ticks: { color: '#F1F5F9', font: { size: 10 } },
        grid: { display: false },
      },
    },
  };

  // Calcular consumos por centro de costo en vivo agrupando únicamente frentes activos
  const ccCounts: Record<string, { monto: number; vales: number }> = {};
  exits.forEach((e) => {
    if (e.estado !== 'anulado' && e.nombre_centro_costo) {
      const totalVale = e.detalles?.reduce((acc, d) => acc + (d.costo_total || 0), 0) || 0;
      if (!ccCounts[e.nombre_centro_costo]) {
        ccCounts[e.nombre_centro_costo] = { monto: 0, vales: 0 };
      }
      ccCounts[e.nombre_centro_costo].monto += totalVale;
      ccCounts[e.nombre_centro_costo].vales += 1;
    }
  });

  // Filtrar solo frentes con movimientos y ordenar de mayor a menor
  const sortedCC = Object.entries(ccCounts)
    .filter(([_, data]) => data.monto > 0 || data.vales > 0)
    .sort((a, b) => (b[1].monto || b[1].vales) - (a[1].monto || a[1].vales));

  const hasMonetaryValue = sortedCC.some(([_, d]) => d.monto > 0);
  let displayLabels: string[] = [];
  let displayValues: number[] = [];
  const palette = ['#0284C7', '#F59E0B', '#10B981', '#8B5CF6', '#EC4899', '#64748B'];

  if (sortedCC.length > 0) {
    if (sortedCC.length <= 5) {
      displayLabels = sortedCC.map(([name]) => name);
      displayValues = sortedCC.map(([_, d]) => (hasMonetaryValue ? d.monto : d.vales));
    } else {
      const top4 = sortedCC.slice(0, 4);
      const rest = sortedCC.slice(4);
      displayLabels = [...top4.map(([name]) => name), 'Otros Frentes'];
      const restSum = rest.reduce((acc, [_, d]) => acc + (hasMonetaryValue ? d.monto : d.vales), 0);
      displayValues = [...top4.map(([_, d]) => (hasMonetaryValue ? d.monto : d.vales)), restSum];
    }
  }

  const hasChartData = displayValues.length > 0 && displayValues.some((v) => v > 0);

  const doughnutData = {
    labels: displayLabels,
    datasets: [
      {
        data: displayValues,
        backgroundColor: palette.slice(0, displayLabels.length),
        borderColor: '#0F172A',
        borderWidth: 2,
      },
    ],
  };

  const doughnutOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'bottom' as const,
        labels: { color: '#94A3B8', boxWidth: 10, font: { size: 10 }, padding: 8 },
      },
      tooltip: {
        callbacks: {
          label: (context: any) => {
            const val = context.raw || 0;
            const total = context.dataset.data.reduce((a: number, b: number) => a + b, 0);
            const pct = total > 0 ? ((val / total) * 100).toFixed(1) : '0';
            return hasMonetaryValue
              ? ` ${context.label}: $${val.toLocaleString('en-US', { minimumFractionDigits: 2 })} USD (${pct}%)`
              : ` ${context.label}: ${val} vales (${pct}%)`;
          },
        },
      },
    },
    cutout: '68%',
  };

  return (
    <div className="space-y-6">
      {/* Header Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/60 p-4 rounded-xl border border-slate-800 shadow-md">
        <div>
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <span>Panel de Control & Indicadores Mineros</span>
            <span className="px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 text-[10px] font-mono font-bold border border-emerald-500/20">
              LIVE
            </span>
          </h3>
          <p className="text-xs text-slate-400">Valuación contable al método PMP y auditoría operativa en tiempo real</p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => onPrintReport('dashboard')}
            className="px-3.5 py-1.5 bg-slate-800 hover:bg-slate-700 text-amber-400 border border-slate-700 rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow transition-all cursor-pointer"
          >
            <Printer className="w-3.5 h-3.5" />
            <span>Imprimir Informe Ejecutivo</span>
          </button>
        </div>
      </div>

      {/* Barra de Accesos Directos Operativos Rápidos */}
      <div className="bg-slate-900/80 border border-slate-800/80 p-3.5 sm:p-4 rounded-2xl shadow-lg space-y-2.5">
        <div className="flex items-center justify-between text-xs text-slate-400 font-medium">
          <span className="flex items-center gap-1.5 font-bold uppercase tracking-wider text-slate-300 text-[11px]">
            <Sparkles className="w-3.5 h-3.5 text-amber-400" />
            <span>Accesos Directos Operativos</span>
          </span>
          <span className="text-[10px] text-slate-500">Acciones rápidas de 1 clic</span>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2 sm:gap-2.5">
          <button
            onClick={onOpenEntryModal}
            className="p-2.5 rounded-xl bg-sky-500/10 hover:bg-sky-500/20 border border-sky-500/30 hover:border-sky-500/60 text-sky-300 flex flex-col items-center justify-center gap-1.5 transition-all text-xs font-semibold shadow-sm group cursor-pointer"
          >
            <div className="p-1.5 rounded-lg bg-sky-500/20 text-sky-400 group-hover:scale-110 transition-transform">
              <ArrowDownLeft className="w-4 h-4" />
            </div>
            <span className="text-[11px] text-center text-white">+ Entrada / Compra</span>
          </button>

          <button
            onClick={onOpenExitModal}
            className="p-2.5 rounded-xl bg-amber-500/10 hover:bg-amber-500/20 border border-amber-500/30 hover:border-amber-500/60 text-amber-300 flex flex-col items-center justify-center gap-1.5 transition-all text-xs font-semibold shadow-sm group cursor-pointer"
          >
            <div className="p-1.5 rounded-lg bg-amber-500/20 text-amber-400 group-hover:scale-110 transition-transform">
              <ArrowUpRight className="w-4 h-4" />
            </div>
            <span className="text-[11px] text-center text-white">+ Despacho / Salida</span>
          </button>

          <button
            onClick={onOpenProductModal}
            className="p-2.5 rounded-xl bg-emerald-500/10 hover:bg-emerald-500/20 border border-emerald-500/30 hover:border-emerald-500/60 text-emerald-300 flex flex-col items-center justify-center gap-1.5 transition-all text-xs font-semibold shadow-sm group cursor-pointer"
          >
            <div className="p-1.5 rounded-lg bg-emerald-500/20 text-emerald-400 group-hover:scale-110 transition-transform">
              <Plus className="w-4 h-4" />
            </div>
            <span className="text-[11px] text-center text-white">+ Nuevo Material</span>
          </button>

          <button
            onClick={() => onNavigate('inventory')}
            className="p-2.5 rounded-xl bg-slate-800/60 hover:bg-slate-800 border border-slate-700 hover:border-slate-600 text-slate-300 flex flex-col items-center justify-center gap-1.5 transition-all text-xs font-semibold shadow-sm group cursor-pointer"
          >
            <div className="p-1.5 rounded-lg bg-slate-700/60 text-slate-300 group-hover:scale-110 transition-transform">
              <Boxes className="w-4 h-4" />
            </div>
            <span className="text-[11px] text-center text-white">Inventario General</span>
          </button>

          <button
            onClick={() => onNavigate('cost-centers')}
            className="p-2.5 rounded-xl bg-purple-500/10 hover:bg-purple-500/20 border border-purple-500/30 hover:border-purple-500/60 text-purple-300 flex flex-col items-center justify-center gap-1.5 transition-all text-xs font-semibold shadow-sm group cursor-pointer"
          >
            <div className="p-1.5 rounded-lg bg-purple-500/20 text-purple-400 group-hover:scale-110 transition-transform">
              <Building2 className="w-4 h-4" />
            </div>
            <span className="text-[11px] text-center text-white">Centros de Costo</span>
          </button>

          <button
            onClick={() => onPrintReport('inventory', { onlyLowStock: true })}
            className="p-2.5 rounded-xl bg-red-500/10 hover:bg-red-500/20 border border-red-500/30 hover:border-red-500/60 text-red-300 flex flex-col items-center justify-center gap-1.5 transition-all text-xs font-semibold shadow-sm group cursor-pointer"
          >
            <div className="p-1.5 rounded-lg bg-red-500/20 text-red-400 group-hover:scale-110 transition-transform">
              <AlertTriangle className="w-4 h-4" />
            </div>
            <span className="text-[11px] text-center text-white">Reporte Stock Bajo</span>
          </button>
        </div>
      </div>

      {/* KPI Cards Interactivos con Acceso Directo */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Card 1: Valuación Total -> Click lleva a Inventario */}
        <div 
          onClick={() => onNavigate('inventory')}
          className="bg-gradient-to-b from-slate-900 to-slate-900/80 border border-slate-800/80 hover:border-emerald-500/50 p-5 rounded-2xl space-y-3 shadow-lg relative overflow-hidden transition-all hover:scale-[1.01] cursor-pointer group"
          title="Ver inventario valorado completo"
        >
          <div className="absolute top-0 right-0 w-24 h-24 bg-emerald-500/5 rounded-full blur-xl pointer-events-none" />
          <div className="flex items-center justify-between">
            <span className="text-xs text-slate-400 font-medium group-hover:text-emerald-400 transition-colors">
              Valor Total Inventario
            </span>
            <div className="w-8 h-8 rounded-xl bg-emerald-500/10 text-emerald-400 flex items-center justify-center group-hover:bg-emerald-500 group-hover:text-slate-950 transition-colors">
              <DollarSign className="w-4 h-4" />
            </div>
          </div>
          <div>
            <h3 className="text-2xl font-extrabold text-white tracking-tight font-mono">
              {formatCurrency(stats.valor_total_inventario_usd)}
            </h3>
            <div className="flex items-center justify-between mt-1 text-[11px]">
              <span className="text-emerald-400 font-medium">Valuado al costo PMP (USD)</span>
              <span className="text-slate-500 group-hover:text-emerald-400 flex items-center gap-0.5 transition-colors font-medium">
                <span>Ver todo</span>
                <ChevronRight className="w-3 h-3" />
              </span>
            </div>
          </div>
        </div>

        {/* Card 2: Materiales Activos -> Click lleva a Inventario */}
        <div 
          onClick={() => onNavigate('inventory')}
          className="bg-gradient-to-b from-slate-900 to-slate-900/80 border border-slate-800/80 hover:border-sky-500/50 p-5 rounded-2xl space-y-3 shadow-lg relative overflow-hidden transition-all hover:scale-[1.01] cursor-pointer group"
          title="Ver catálogo de 278 materiales"
        >
          <div className="absolute top-0 right-0 w-24 h-24 bg-sky-500/5 rounded-full blur-xl pointer-events-none" />
          <div className="flex items-center justify-between">
            <span className="text-xs text-slate-400 font-medium group-hover:text-sky-400 transition-colors">
              Materiales con Existencias
            </span>
            <div className="w-8 h-8 rounded-xl bg-sky-500/10 text-sky-400 flex items-center justify-center group-hover:bg-sky-500 group-hover:text-slate-950 transition-colors">
              <Boxes className="w-4 h-4" />
            </div>
          </div>
          <div>
            <h3 className="text-2xl font-extrabold text-white tracking-tight font-mono">
              {stats.productos_con_stock} <span className="text-sm font-normal text-slate-500">/ {stats.total_productos}</span>
            </h3>
            <div className="flex items-center justify-between mt-1 text-[11px]">
              <span className="text-sky-400 font-medium">En {stats.total_categorias} categorías mineras</span>
              <span className="text-slate-500 group-hover:text-sky-400 flex items-center gap-0.5 transition-colors font-medium">
                <span>Catálogo</span>
                <ChevronRight className="w-3 h-3" />
              </span>
            </div>
          </div>
        </div>

        {/* Card 3: Alertas de Stock Mínimo -> Click abre Reporte de Stock Bajo */}
        <div 
          onClick={() => onPrintReport('inventory', { onlyLowStock: true })}
          className="bg-gradient-to-b from-slate-900 to-slate-900/80 border border-slate-800/80 hover:border-amber-500/50 p-5 rounded-2xl space-y-3 shadow-lg relative overflow-hidden transition-all hover:scale-[1.01] cursor-pointer group"
          title="Generar reporte de déficit y reposición urgente"
        >
          <div className="absolute top-0 right-0 w-24 h-24 bg-amber-500/5 rounded-full blur-xl pointer-events-none" />
          <div className="flex items-center justify-between">
            <span className="text-xs text-slate-400 font-medium group-hover:text-amber-400 transition-colors">
              Alertas de Stock Bajo
            </span>
            <div className="w-8 h-8 rounded-xl bg-amber-500/10 text-amber-400 flex items-center justify-center group-hover:bg-amber-500 group-hover:text-slate-950 transition-colors">
              <AlertTriangle className="w-4 h-4" />
            </div>
          </div>
          <div>
            <h3 className="text-2xl font-extrabold text-amber-400 tracking-tight font-mono">
              {stats.alertas_stock_minimo}
            </h3>
            <div className="flex items-center justify-between mt-1 text-[11px]">
              <span className="text-slate-400 font-medium">Bajo stock de seguridad</span>
              <span className="text-amber-400 flex items-center gap-0.5 font-medium underline underline-offset-2">
                <span>PDF Déficit</span>
                <ChevronRight className="w-3 h-3" />
              </span>
            </div>
          </div>
        </div>

        {/* Card 4: Frentes & Personal -> Click lleva a Centros de Costo */}
        <div 
          onClick={() => onNavigate('cost-centers')}
          className="bg-gradient-to-b from-slate-900 to-slate-900/80 border border-slate-800/80 hover:border-purple-500/50 p-5 rounded-2xl space-y-3 shadow-lg relative overflow-hidden transition-all hover:scale-[1.01] cursor-pointer group"
          title="Administrar centros de costo y frentes mineros"
        >
          <div className="absolute top-0 right-0 w-24 h-24 bg-purple-500/5 rounded-full blur-xl pointer-events-none" />
          <div className="flex items-center justify-between">
            <span className="text-xs text-slate-400 font-medium group-hover:text-purple-400 transition-colors">
              Frentes & Personal
            </span>
            <div className="w-8 h-8 rounded-xl bg-purple-500/10 text-purple-400 flex items-center justify-center group-hover:bg-purple-500 group-hover:text-slate-950 transition-colors">
              <Building2 className="w-4 h-4" />
            </div>
          </div>
          <div>
            <h3 className="text-2xl font-extrabold text-white tracking-tight font-mono">
              {stats.total_centros_costo} <span className="text-sm font-normal text-slate-500">frentes</span>
            </h3>
            <div className="flex items-center justify-between mt-1 text-[11px]">
              <span className="text-purple-400 font-medium">{stats.total_personal_autorizado} trabajadores autorizados</span>
              <span className="text-slate-500 group-hover:text-purple-400 flex items-center gap-0.5 transition-colors font-medium">
                <span>Frentes</span>
                <ChevronRight className="w-3 h-3" />
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Top Insumos por Valor */}
        <div className="lg:col-span-2 bg-slate-900/80 border border-slate-800 p-5 rounded-2xl space-y-4 shadow-lg">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-amber-400" />
              <h4 className="text-xs font-bold text-white uppercase tracking-tight">
                Top 5 Insumos con Mayor Inversión / Valoración PMP
              </h4>
            </div>
            <button
              onClick={() => onNavigate('inventory')}
              className="text-[10px] text-amber-400 hover:text-amber-300 font-mono flex items-center gap-1 cursor-pointer transition-colors"
            >
              <span>Ver catálogo completo</span>
              <ArrowRight className="w-3 h-3" />
            </button>
          </div>
          <div className="h-64">
            {topMaterials.length > 0 ? (
              <Bar data={barData} options={barOptions} />
            ) : (
              <div className="h-full flex items-center justify-center text-xs text-slate-500">
                Sin datos suficientes de stock valorado
              </div>
            )}
          </div>
        </div>

        {/* Consumo por Centro de Costo */}
        <div className="bg-slate-900/80 border border-slate-800 p-5 rounded-2xl space-y-4 shadow-lg">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <PieIcon className="w-4 h-4 text-sky-400" />
              <h4 className="text-xs font-bold text-white uppercase tracking-tight">
                Consumo por Frente Minero
              </h4>
            </div>
            <button
              onClick={() => onNavigate('exits')}
              className="text-[10px] text-sky-400 hover:text-sky-300 font-mono flex items-center gap-1 cursor-pointer transition-colors"
            >
              <span>Ver vales</span>
              <ArrowRight className="w-3 h-3" />
            </button>
          </div>
          <div className="h-64 flex items-center justify-center">
            {hasChartData ? (
              <Doughnut data={doughnutData} options={doughnutOptions} />
            ) : (
              <div className="text-center p-4 space-y-2">
                <PieIcon className="w-8 h-8 text-slate-600 mx-auto" />
                <p className="text-xs text-slate-400 font-medium">Sin consumos valorados en salidas aún</p>
                <p className="text-[10px] text-slate-500 max-w-[200px] mx-auto">
                  La gráfica se generará automáticamente al registrar vales de salida a los frentes mineros.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
