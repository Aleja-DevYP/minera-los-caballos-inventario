'use client';
import React, { useState, useEffect, useCallback } from 'react';
import apiClient from '@/lib/axios';
import { 
  Product, 
  Category, 
  UnitOfMeasure, 
  Supplier, 
  CostCenter, 
  Personnel, 
  Entry, 
  Exit, 
  DashboardStats, 
  User 
} from '@/types';
import { Sidebar } from '@/components/layout/Sidebar';
import { Header } from '@/components/layout/Header';
import { DashboardView } from '@/components/views/DashboardView';
import { InventoryView } from '@/components/views/InventoryView';
import { EntriesView } from '@/components/views/EntriesView';
import { ExitsView } from '@/components/views/ExitsView';
import { CostCentersView } from '@/components/views/CostCentersView';
import { SuppliersView } from '@/components/views/SuppliersView';
import { PersonnelView } from '@/components/views/PersonnelView';
import { LoginModal } from '@/components/modals/LoginModal';
import { ProductModal } from '@/components/modals/ProductModal';
import { EntryModal } from '@/components/modals/EntryModal';
import { ExitModal } from '@/components/modals/ExitModal';
import { CostCenterModal } from '@/components/modals/CostCenterModal';
import { SupplierModal } from '@/components/modals/SupplierModal';
import { PersonnelModal } from '@/components/modals/PersonnelModal';
import { PrintReportModal } from '@/components/modals/PrintReportModal';

export default function HomePage() {
  const [currentView, setCurrentView] = useState('dashboard');
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [currentUser, setCurrentUser] = useState<User | null>(null);

  // Data States
  const [products, setProducts] = useState<Product[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [units, setUnits] = useState<UnitOfMeasure[]>([]);
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [costCenters, setCostCenters] = useState<CostCenter[]>([]);
  const [personnel, setPersonnel] = useState<Personnel[]>([]);
  const [entries, setEntries] = useState<Entry[]>([]);
  const [exits, setExits] = useState<Exit[]>([]);
  const [stats, setStats] = useState<DashboardStats | null>(null);

  // Modal States
  const [showProductModal, setShowProductModal] = useState(false);
  const [showEntryModal, setShowEntryModal] = useState(false);
  const [showExitModal, setShowExitModal] = useState(false);
  const [showCostCenterModal, setShowCostCenterModal] = useState(false);
  const [costCenterToEdit, setCostCenterToEdit] = useState<CostCenter | null>(null);
  const [showSupplierModal, setShowSupplierModal] = useState(false);
  const [showPersonnelModal, setShowPersonnelModal] = useState(false);
  const [printReportType, setPrintReportType] = useState<'inventory' | 'entries' | 'exits' | 'dashboard' | null>(null);
  const [printReportOptions, setPrintReportOptions] = useState<{
    categoryId?: string;
    onlyLowStock?: boolean;
    startDate?: string;
    endDate?: string;
    costCenterId?: string;
    entryType?: string;
  }>({});

  const handleOpenPrintReport = (
    type: 'inventory' | 'entries' | 'exits' | 'dashboard',
    options?: {
      categoryId?: string;
      onlyLowStock?: boolean;
      startDate?: string;
      endDate?: string;
      costCenterId?: string;
      entryType?: string;
    }
  ) => {
    setPrintReportOptions(options || {});
    setPrintReportType(type);
  };

  // Toast State
  const [toast, setToast] = useState<{ msg: string; type: 'success' | 'error' | 'info' } | null>(null);

  const showToast = (msg: string, type: 'success' | 'error' | 'info' = 'info') => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3500);
  };

  const loadAllData = useCallback(async () => {
    try {
      const [uRes, prodRes, catRes, unitRes, supRes, ccRes, persRes, entRes, exitRes, statRes] = await Promise.all([
        apiClient.get<User>('/auth/me'),
        apiClient.get<Product[]>('/products'),
        apiClient.get<Category[]>('/categories'),
        apiClient.get<UnitOfMeasure[]>('/units'),
        apiClient.get<Supplier[]>('/suppliers'),
        apiClient.get<CostCenter[]>('/cost-centers'),
        apiClient.get<Personnel[]>('/personnel'),
        apiClient.get<Entry[]>('/entries'),
        apiClient.get<Exit[]>('/exits'),
        apiClient.get<DashboardStats>('/dashboard/stats')
      ]);

      setCurrentUser(uRes.data);
      setProducts(prodRes.data);
      setCategories(catRes.data);
      setUnits(unitRes.data);
      setSuppliers(supRes.data);
      setCostCenters(ccRes.data);
      setPersonnel(persRes.data);
      setEntries(entRes.data);
      setExits(exitRes.data);
      setStats(statRes.data);
      setIsLoggedIn(true);
    } catch (err: any) {
      if (err.response?.status === 401) {
        setIsLoggedIn(false);
      } else {
        showToast('Error al sincronizar datos con el servidor', 'error');
      }
    }
  }, []);

  useEffect(() => {
    const token = typeof window !== 'undefined' ? localStorage.getItem('minera_token') : null;
    if (token) {
      loadAllData();
    } else {
      setIsLoggedIn(false);
    }
  }, [loadAllData]);

  // Auth Handlers
  const handleLogin = async (username: string, pass: string) => {
    try {
      const form = new URLSearchParams();
      form.append('username', username);
      form.append('password', pass);
      const res = await apiClient.post<{ access_token: string }>('/auth/login', form, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
      });
      if (typeof window !== 'undefined') {
        localStorage.setItem('minera_token', res.data.access_token);
      }
      setIsLoggedIn(true);
      await loadAllData();
      showToast('Sesión iniciada correctamente', 'success');
    } catch (err: any) {
      throw new Error(err.response?.data?.detail || 'Credenciales inválidas');
    }
  };

  const handleLogout = () => {
    if (typeof window !== 'undefined') {
      localStorage.removeItem('minera_token');
    }
    setIsLoggedIn(false);
    setCurrentUser(null);
  };

  // Entity Handlers
  const handleCreateProduct = async (data: any) => {
    try {
      await apiClient.post('/products', data);
      showToast('Material creado exitosamente en el catálogo', 'success');
      const [prodRes, statRes] = await Promise.all([
        apiClient.get<Product[]>('/products'),
        apiClient.get<DashboardStats>('/dashboard/stats')
      ]);
      setProducts(prodRes.data);
      setStats(statRes.data);
    } catch (err: any) {
      showToast(err.message, 'error');
      throw err;
    }
  };

  const handleCreateEntry = async (data: any) => {
    try {
      const res = await apiClient.post<Entry>('/entries', data);
      showToast(`Vale de Entrada ${res.data.numero_entrada} generado con éxito`, 'success');
      const [entRes, prodRes, statRes] = await Promise.all([
        apiClient.get<Entry[]>('/entries'),
        apiClient.get<Product[]>('/products'),
        apiClient.get<DashboardStats>('/dashboard/stats')
      ]);
      setEntries(entRes.data);
      setProducts(prodRes.data);
      setStats(statRes.data);
    } catch (err: any) {
      showToast(err.message, 'error');
      throw err;
    }
  };

  const handleVoidEntry = async (id: number) => {
    const reason = prompt('Ingrese el motivo obligatorio para anular el vale de entrada:');
    if (!reason || !reason.trim()) return;

    try {
      await apiClient.post(`/entries/${id}/void`, { motivo_anulacion: reason.trim() });
      showToast('Vale de entrada anulado y stock revertido', 'info');
      const [entRes, prodRes, statRes] = await Promise.all([
        apiClient.get<Entry[]>('/entries'),
        apiClient.get<Product[]>('/products'),
        apiClient.get<DashboardStats>('/dashboard/stats')
      ]);
      setEntries(entRes.data);
      setProducts(prodRes.data);
      setStats(statRes.data);
    } catch (err: any) {
      showToast(err.message, 'error');
    }
  };

  const handleCreateExit = async (data: any) => {
    try {
      const res = await apiClient.post<Exit>('/exits', data);
      showToast(`Vale de Salida ${res.data.numero_salida} generado con éxito`, 'success');
      const [exitRes, prodRes, statRes] = await Promise.all([
        apiClient.get<Exit[]>('/exits'),
        apiClient.get<Product[]>('/products'),
        apiClient.get<DashboardStats>('/dashboard/stats')
      ]);
      setExits(exitRes.data);
      setProducts(prodRes.data);
      setStats(statRes.data);
    } catch (err: any) {
      showToast(err.message, 'error');
      throw err;
    }
  };

  const handleVoidExit = async (id: number) => {
    const reason = prompt('Ingrese el motivo obligatorio para anular el vale de salida:');
    if (!reason || !reason.trim()) return;

    try {
      await apiClient.post(`/exits/${id}/void`, { motivo_anulacion: reason.trim() });
      showToast('Vale de salida anulado y stock restituido', 'info');
      const [exitRes, prodRes, statRes] = await Promise.all([
        apiClient.get<Exit[]>('/exits'),
        apiClient.get<Product[]>('/products'),
        apiClient.get<DashboardStats>('/dashboard/stats')
      ]);
      setExits(exitRes.data);
      setProducts(prodRes.data);
      setStats(statRes.data);
    } catch (err: any) {
      showToast(err.message, 'error');
    }
  };

  const handleSaveCostCenter = async (data: { id?: number; nombre: string; descripcion?: string }) => {
    try {
      if (data.id) {
        await apiClient.put(`/cost-centers/${data.id}`, { nombre: data.nombre, descripcion: data.descripcion });
        showToast(`Centro de costo '${data.nombre}' actualizado exitosamente`, 'success');
      } else {
        await apiClient.post('/cost-centers', { nombre: data.nombre, descripcion: data.descripcion });
        showToast(`Centro de costo '${data.nombre}' registrado exitosamente`, 'success');
      }
      const ccRes = await apiClient.get<CostCenter[]>('/cost-centers');
      setCostCenters(ccRes.data);
    } catch (err: any) {
      showToast(err.response?.data?.detail || err.message, 'error');
      throw err;
    }
  };

  const handleDeleteCostCenter = async (id: number) => {
    const cc = costCenters.find((c) => c.id === id);
    if (!confirm(`¿Estás seguro de desactivar el centro de costo "${cc?.nombre || ''}"?`)) return;

    try {
      await apiClient.delete(`/cost-centers/${id}`);
      showToast('Centro de costo desactivado con éxito', 'info');
      const ccRes = await apiClient.get<CostCenter[]>('/cost-centers');
      setCostCenters(ccRes.data);
    } catch (err: any) {
      showToast(err.response?.data?.detail || err.message, 'error');
    }
  };

  const handleCreateSupplier = async (data: any) => {
    try {
      await apiClient.post('/suppliers', data);
      showToast('Proveedor registrado exitosamente', 'success');
      const supRes = await apiClient.get<Supplier[]>('/suppliers');
      setSuppliers(supRes.data);
    } catch (err: any) {
      showToast(err.message, 'error');
      throw err;
    }
  };

  const handleCreatePersonnel = async (data: any) => {
    try {
      await apiClient.post('/personnel', data);
      showToast('Personal registrado exitosamente', 'success');
      const persRes = await apiClient.get<Personnel[]>('/personnel');
      setPersonnel(persRes.data);
    } catch (err: any) {
      showToast(err.message, 'error');
      throw err;
    }
  };

  return (
    <div className="flex h-screen overflow-hidden bg-slate-950">
      {/* Sidebar */}
      <Sidebar
        currentView={currentView}
        onNavigate={setCurrentView}
        isOpen={mobileSidebarOpen}
        onCloseMobile={() => setMobileSidebarOpen(false)}
        onLogout={handleLogout}
        userFullName={currentUser?.nombre_completo}
        userRole={currentUser?.rol === 'admin' ? 'Administrador General' : 'Operador de Almacén'}
      />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <Header
          currentView={currentView}
          onOpenMobileSidebar={() => setMobileSidebarOpen(true)}
          onOpenEntryModal={() => setShowEntryModal(true)}
          onOpenExitModal={() => setShowExitModal(true)}
        />

        {/* Dynamic Views */}
        <main className="flex-1 overflow-y-auto p-3 sm:p-6 space-y-4 sm:space-y-6">
          {currentView === 'dashboard' && (
            <DashboardView
              stats={stats}
              exits={exits}
              onNavigate={setCurrentView}
              onOpenProductModal={() => setShowProductModal(true)}
              onOpenEntryModal={() => setShowEntryModal(true)}
              onOpenExitModal={() => setShowExitModal(true)}
              onPrintReport={handleOpenPrintReport}
            />
          )}
          {currentView === 'inventory' && (
            <InventoryView
              products={products}
              categories={categories}
              onOpenCreateModal={() => setShowProductModal(true)}
              onPrintReport={handleOpenPrintReport}
            />
          )}
          {currentView === 'entries' && (
            <EntriesView
              entries={entries}
              suppliers={suppliers}
              onOpenCreateModal={() => setShowEntryModal(true)}
              onVoidEntry={handleVoidEntry}
              onPrintReport={handleOpenPrintReport}
            />
          )}
          {currentView === 'exits' && (
            <ExitsView
              exits={exits}
              costCenters={costCenters}
              onOpenCreateModal={() => setShowExitModal(true)}
              onVoidExit={handleVoidExit}
              onPrintReport={handleOpenPrintReport}
            />
          )}
          {currentView === 'cost-centers' && (
            <CostCentersView
              costCenters={costCenters}
              personnel={personnel}
              exits={exits}
              onOpenCreateModal={() => {
                setCostCenterToEdit(null);
                setShowCostCenterModal(true);
              }}
              onOpenEditModal={(cc) => {
                setCostCenterToEdit(cc);
                setShowCostCenterModal(true);
              }}
              onDeleteCostCenter={handleDeleteCostCenter}
            />
          )}
          {currentView === 'suppliers' && (
            <SuppliersView
              suppliers={suppliers}
              onOpenCreateModal={() => setShowSupplierModal(true)}
            />
          )}
          {currentView === 'personnel' && (
            <PersonnelView
              personnel={personnel}
              onOpenCreateModal={() => setShowPersonnelModal(true)}
            />
          )}
        </main>
      </div>

      {/* Modals */}
      <LoginModal isOpen={!isLoggedIn} onLogin={handleLogin} />
      <ProductModal
        isOpen={showProductModal}
        onClose={() => setShowProductModal(false)}
        categories={categories}
        units={units}
        onCreateProduct={handleCreateProduct}
      />
      <EntryModal
        isOpen={showEntryModal}
        onClose={() => setShowEntryModal(false)}
        products={products}
        suppliers={suppliers}
        costCenters={costCenters}
        personnel={personnel}
        onCreateEntry={handleCreateEntry}
      />
      <ExitModal
        isOpen={showExitModal}
        onClose={() => setShowExitModal(false)}
        products={products}
        costCenters={costCenters}
        personnel={personnel}
        onCreateExit={handleCreateExit}
      />
      <CostCenterModal
        isOpen={showCostCenterModal}
        onClose={() => {
          setShowCostCenterModal(false);
          setCostCenterToEdit(null);
        }}
        costCenterToEdit={costCenterToEdit}
        onSave={handleSaveCostCenter}
      />
      <SupplierModal
        isOpen={showSupplierModal}
        onClose={() => setShowSupplierModal(false)}
        onCreateSupplier={handleCreateSupplier}
      />
      <PersonnelModal
        isOpen={showPersonnelModal}
        onClose={() => setShowPersonnelModal(false)}
        costCenters={costCenters}
        onCreatePersonnel={handleCreatePersonnel}
      />
      <PrintReportModal
        isOpen={!!printReportType}
        onClose={() => setPrintReportType(null)}
        reportType={printReportType}
        products={products}
        entries={entries}
        exits={exits}
        stats={stats}
        categories={categories}
        costCenters={costCenters}
        suppliers={suppliers}
        initialCategory={printReportOptions.categoryId}
        initialLowStock={printReportOptions.onlyLowStock}
        initialStartDate={printReportOptions.startDate}
        initialEndDate={printReportOptions.endDate}
        initialCostCenterId={printReportOptions.costCenterId}
        initialEntryType={printReportOptions.entryType}
        userFullName={currentUser?.nombre_completo}
      />

      {/* Toast Notification */}
      {toast && (
        <div className="fixed bottom-4 right-4 z-50 animate-bounce">
          <div className={`p-3 rounded-lg border text-xs font-semibold shadow-2xl ${
            toast.type === 'success' ? 'bg-emerald-950 border-emerald-600 text-emerald-200' :
            toast.type === 'error' ? 'bg-red-950 border-red-600 text-red-200' :
            'bg-sky-950 border-sky-600 text-sky-200'
          }`}>
            {toast.msg}
          </div>
        </div>
      )}
    </div>
  );
}
