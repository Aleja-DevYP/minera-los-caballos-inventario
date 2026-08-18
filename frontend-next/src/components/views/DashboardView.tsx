'use client';
import React from 'react';
import { 
  DollarSign, 
  Boxes, 
  AlertTriangle, 
  Users, 
  Printer, 
  BarChart3, 
  PieChart as PieIcon 
} from 'lucide-react';
import { DashboardStats } from '@/types';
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
  onPrintReport: (type: 'dashboard') => void;
}

export const DashboardView: React.FC<DashboardViewProps> = ({ stats, onPrintReport }) => {
  const topMaterials = stats?.top_materiales_valor || [
    { nombre: 'CAL HIDRATADA', stock: 16415, umb: 'KG', pmp: 0.31, valor_total: 5088.65 },
    { nombre: 'DIBK', stock: 112, umb: 'LTS', pmp: 35.00, valor_total: 3920.00 },
    { nombre: 'CIANURO DE SODIO 98%', stock: 1000, umb: 'KG', pmp: 3.50, valor_total: 3500.00 },
    { nombre: 'CUERPOS MOLEDORES 2"', stock: 1610, umb: 'KG', pmp: 2.00, valor_total: 3220.00 },
    { nombre: 'CIANURO DE SODIO', stock: 405, umb: 'KG', pmp: 3.65, valor_total: 1478.25 }
  ];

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

  const doughnutData = {
    labels: ['Planta Cleibert', 'Jumbo 325', 'Mina Subterránea', 'Serv. Generales', 'Laboratorio'],
    datasets: [
      {
        data: [45, 25, 15, 10, 5],
        backgroundColor: ['#10B981', '#F59E0B', '#0284C7', '#8B5CF6', '#EC4899'],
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
        labels: { color: '#94A3B8', font: { size: 10 } },
      },
    },
  };

  return (
    <div className="space-y-4 sm:space-y-6">
      {/* Top Banner & Report Action */}
      <div className="flex flex-wrap items-center justify-between gap-2 bg-slate-900/60 p-3 sm:p-4 rounded-xl border border-slate-800">
        <div className="text-xs text-slate-300 font-medium">
          Resumen Ejecutivo de Gestión, Valuación PMP y Centros de Consumo
        </div>
        <button
          onClick={() => onPrintReport('dashboard')}
          className="px-3.5 py-1.5 bg-slate-800 hover:bg-slate-700 text-amber-400 border border-slate-700 rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow transition-all"
        >
          <Printer className="w-3.5 h-3.5" />
          <span>Imprimir Reporte General</span>
        </button>
      </div>

      {/* 4 KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        {/* KPI 1 */}
        <div className="bg-slate-900/80 border border-slate-800 p-4 rounded-xl relative overflow-hidden shadow-lg">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium mb-2">
            <span>Valor Total Inventario</span>
            <div className="p-2 rounded-lg bg-emerald-500/10 text-emerald-400">
              <DollarSign className="w-4 h-4" />
            </div>
          </div>
          <div className="text-2xl font-bold font-mono text-white">
            {formatCurrency(stats?.valor_total_inventario_usd || 0)}
          </div>
          <p className="text-[11px] text-slate-400 mt-1 font-mono">Valuación en tiempo real (USD)</p>
        </div>

        {/* KPI 2 */}
        <div className="bg-slate-900/80 border border-slate-800 p-4 rounded-xl relative overflow-hidden shadow-lg">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium mb-2">
            <span>Existencias Físicas</span>
            <div className="p-2 rounded-lg bg-amber-500/10 text-amber-400">
              <Boxes className="w-4 h-4" />
            </div>
          </div>
          <div className="text-2xl font-bold font-mono text-white">
            {stats?.productos_con_stock || 0} / {stats?.total_productos || 278}
          </div>
          <p className="text-[11px] text-slate-400 mt-1 font-mono">Productos con saldo &gt; 0</p>
        </div>

        {/* KPI 3 */}
        <div className="bg-slate-900/80 border border-slate-800 p-4 rounded-xl relative overflow-hidden shadow-lg">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium mb-2">
            <span>Alertas de Compra</span>
            <div className="p-2 rounded-lg bg-red-500/10 text-red-400">
              <AlertTriangle className="w-4 h-4" />
            </div>
          </div>
          <div className="text-2xl font-bold font-mono text-red-400">
            {stats?.alertas_stock_minimo || 0}
          </div>
          <p className="text-[11px] text-slate-400 mt-1 font-mono">Stock &le; Mínimo de seguridad</p>
        </div>

        {/* KPI 4 */}
        <div className="bg-slate-900/80 border border-slate-800 p-4 rounded-xl relative overflow-hidden shadow-lg">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium mb-2">
            <span>Frentes & Personal</span>
            <div className="p-2 rounded-lg bg-sky-500/10 text-sky-400">
              <Users className="w-4 h-4" />
            </div>
          </div>
          <div className="text-2xl font-bold font-mono text-white">
            {stats?.total_centros_costo || 0} / {stats?.total_personal || 0}
          </div>
          <p className="text-[11px] text-slate-400 mt-1 font-mono">Áreas activas / Trabajadores</p>
        </div>
      </div>

      {/* Gráficos de Análisis */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 sm:gap-6">
        {/* Gráfico 1 */}
        <div className="lg:col-span-2 bg-slate-900/80 border border-slate-800 p-4 sm:p-5 rounded-xl">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-amber-400" />
              Top Insumos por Valor Total en Bodega ($ USD)
            </h3>
          </div>
          <div className="h-64 relative">
            <Bar data={barData} options={barOptions} />
          </div>
        </div>

        {/* Gráfico 2 */}
        <div className="bg-slate-900/80 border border-slate-800 p-4 sm:p-5 rounded-xl">
          <h3 className="text-sm font-bold text-white flex items-center gap-2 mb-4">
            <PieIcon className="w-4 h-4 text-emerald-400" />
            Consumo por Frente Minero
          </h3>
          <div className="h-64 relative flex items-center justify-center">
            <Doughnut data={doughnutData} options={doughnutOptions} />
          </div>
        </div>
      </div>
    </div>
  );
};
