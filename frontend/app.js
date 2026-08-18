// MINERA LOS CABALLOS - CLIENT ENGINE (SPA)

let API_URL = '/api';
let token = localStorage.getItem('minera_token');
let currentView = 'dashboard';
let productsCache = [];
let categoriesCache = [];
let unitsCache = [];
let suppliersCache = [];
let personnelCache = [];
let costCentersCache = [];
let chartTopMaterials = null;
let chartCostCenters = null;
let onlyLowStockFilter = false;

// -------------------------------------------------------------
// INICIALIZACIÓN
// -------------------------------------------------------------
document.addEventListener('DOMContentLoaded', async () => {
    lucide.createIcons();
    if (!token) {
        openModal('modal-login');
    } else {
        await initAppData();
    }
});

async function initAppData() {
    try {
        await Promise.all([
            fetchUser(),
            fetchMasterData(),
            fetchDashboardStats(),
            fetchProducts(),
            fetchEntries(),
            fetchExits()
        ]);
        navigate('dashboard');
    } catch (err) {
        console.error('Error inicializando datos:', err);
        if (err.status === 401) {
            logout();
        }
    }
}

// -------------------------------------------------------------
// API CLIENT (CON JWT)
// -------------------------------------------------------------
async function api(endpoint, method = 'GET', body = null) {
    const headers = { 'Content-Type': 'application/json' };
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    const options = { method, headers };
    if (body) {
        options.body = JSON.stringify(body);
    }

    const res = await fetch(`${API_URL}${endpoint}`, options);
    if (res.status === 401) {
        logout();
        throw { status: 401, message: 'Sesión expirada' };
    }

    const data = await res.json();
    if (!res.ok) {
        throw new Error(data.detail || 'Error en la solicitud');
    }
    return data;
}

// -------------------------------------------------------------
// AUTENTICACIÓN
// -------------------------------------------------------------
async function handleLogin(e) {
    e.preventDefault();
    const username = document.getElementById('login-user').value.trim();
    const password = document.getElementById('login-pass').value.trim();

    try {
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);

        const res = await fetch(`${API_URL}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: formData.toString()
        });

        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Credenciales inválidas');

        token = data.access_token;
        localStorage.setItem('minera_token', token);
        closeModal('modal-login');
        showToast('¡Bienvenido al sistema!', 'success');
        await initAppData();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function logout() {
    localStorage.removeItem('minera_token');
    token = null;
    openModal('modal-login');
}

async function fetchUser() {
    try {
        const user = await api('/auth/me');
        document.getElementById('user-display-name').textContent = user.nombre_completo;
    } catch (e) {}
}

// -------------------------------------------------------------
// NAVEGACIÓN Y VISTAS
// -------------------------------------------------------------
function toggleMobileSidebar() {
    const sidebar = document.getElementById('main-sidebar');
    const backdrop = document.getElementById('sidebar-backdrop');
    if (!sidebar || !backdrop) return;
    
    const isHidden = sidebar.classList.contains('-translate-x-full');
    if (isHidden) {
        sidebar.classList.remove('-translate-x-full');
        backdrop.classList.remove('hidden');
    } else {
        sidebar.classList.add('-translate-x-full');
        backdrop.classList.add('hidden');
    }
}

function navigate(viewName) {
    currentView = viewName;
    const views = ['dashboard', 'inventory', 'entries', 'exits', 'suppliers', 'personnel'];
    views.forEach(v => {
        const el = document.getElementById(`view-${v}`);
        const nav = document.getElementById(`nav-${v}`);
        if (el) el.classList.toggle('hidden', v !== viewName);
        if (nav) nav.classList.toggle('active', v === viewName);
    });

    // Cerrar sidebar en movil al navegar
    const sidebar = document.getElementById('main-sidebar');
    const backdrop = document.getElementById('sidebar-backdrop');
    if (sidebar && window.innerWidth < 1024) {
        sidebar.classList.add('-translate-x-full');
        if (backdrop) backdrop.classList.add('hidden');
    }

    const titles = {
        'dashboard': ['Dashboard General', 'Indicadores & Valuación PMP'],
        'inventory': ['Catálogo de Productos', 'Existencias Físicas y Costo PMP'],
        'entries': ['Vales de Entrada', 'Compras, Notas de Entrega y Carga Directa'],
        'exits': ['Vales de Salida', 'Despachos a Frentes Mineros y Personal'],
        'suppliers': ['Directorio de Proveedores', 'Empresas y Contactos Comerciales'],
        'personnel': ['Personal Autorizado', 'Trabajadores Habilitados para Retiro']
    };

    if (titles[viewName]) {
        document.getElementById('view-title').textContent = titles[viewName][0];
        document.getElementById('view-subtitle').textContent = titles[viewName][1];
    }

    if (viewName === 'dashboard') {
        fetchDashboardStats();
    }
    lucide.createIcons();
}

// -------------------------------------------------------------
// MAESTROS (CATEGORÍAS, UMB, PROVEEDORES, PERSONAL, CC)
// -------------------------------------------------------------
async function fetchMasterData() {
    const [units, cats, sups, pers, ccs] = await Promise.all([
        api('/units'),
        api('/categories'),
        api('/suppliers'),
        api('/personnel'),
        api('/dashboard/stats') // fallback
    ]);

    unitsCache = units;
    categoriesCache = cats;
    suppliersCache = sups;
    personnelCache = pers;

    // Poblar selectores de Producto
    populateSelect('p-category', cats, 'id', 'nombre');
    populateSelect('p-unit', units, 'id', 'nombre', u => `${u.nombre} (${u.abreviatura})`);
    populateSelect('filter-category', cats, 'id', 'nombre', c => c.nombre, true);

    // Poblar selectores de Entrada
    populateSelect('ent-supplier', sups, 'id', 'razon_social');
    populateSelect('ent-pers-recibe', pers, 'id', 'nombre_completo');

    // Poblar selectores de Salida
    populateSelect('exit-personnel', pers, 'id', 'nombre_completo', p => `${p.nombre_completo} (${p.cargo})`);
    populateSelect('pers-cc', ccs.centros_costo_lista || [], 'id', 'nombre');
    populateSelect('ent-cc-dest', ccs.centros_costo_lista || [], 'id', 'nombre');
    populateSelect('exit-cc', ccs.centros_costo_lista || [], 'id', 'nombre');

    renderSuppliers();
    renderPersonnel();
}

function populateSelect(elemId, items, valKey, labelKey, customLabel = null, hasAll = false) {
    const el = document.getElementById(elemId);
    if (!el) return;
    el.innerHTML = hasAll ? '<option value="">Todas las Categorías</option>' : '';
    items.forEach(item => {
        const opt = document.createElement('option');
        opt.value = item[valKey];
        opt.textContent = customLabel ? customLabel(item) : item[labelKey];
        el.appendChild(opt);
    });
}

// -------------------------------------------------------------
// DASHBOARD & GRÁFICOS
// -------------------------------------------------------------
async function fetchDashboardStats() {
    try {
        const stats = await api('/dashboard/stats');
        
        document.getElementById('kpi-total-val').textContent = `$${stats.valor_total_inventario_usd.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
        document.getElementById('kpi-with-stock').textContent = `${stats.productos_con_stock} / ${stats.total_productos}`;
        document.getElementById('kpi-min-alerts').textContent = stats.alertas_stock_minimo;
        document.getElementById('kpi-centers-personal').textContent = `${stats.total_centros_costo} / ${stats.total_personal_autorizado}`;

        const badgeAlerts = document.getElementById('badge-stock-alerts');
        if (stats.alertas_stock_minimo > 0) {
            badgeAlerts.textContent = stats.alertas_stock_minimo;
            badgeAlerts.classList.remove('hidden');
        } else {
            badgeAlerts.classList.add('hidden');
        }

        renderDashboardCharts(stats);
    } catch (e) {
        console.error('Error cargando estadísticas:', e);
    }
}

function renderDashboardCharts(stats) {
    // 1. Top Insumos por Valor
    const topLabels = stats.top_materiales_valor?.map(m => m.nombre) || ['CAL HIDRATADA', 'DIBK', 'CIANURO DE SODIO 98%', 'CUERPOS MOLEDORES 2"', 'CIANURO DE SODIO'];
    const topValues = stats.top_materiales_valor?.map(m => m.valor_total) || [5088.65, 3920.00, 3500.00, 3220.00, 1478.25];

    const ctx1 = document.getElementById('chart-top-materials')?.getContext('2d');
    if (ctx1) {
        if (chartTopMaterials) chartTopMaterials.destroy();
        chartTopMaterials = new Chart(ctx1, {
            type: 'bar',
            data: {
                labels: topLabels,
                datasets: [{
                    label: 'Valor en Bodega ($ USD)',
                    data: topValues,
                    backgroundColor: 'rgba(245, 158, 11, 0.8)',
                    borderColor: '#F59E0B',
                    borderWidth: 1,
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    x: { ticks: { color: '#94A3B8', font: { size: 10 } }, grid: { display: false } },
                    y: { ticks: { color: '#94A3B8', font: { size: 10 } }, grid: { color: '#1E293B' } }
                }
            }
        });
    }

    // 2. Consumo por Centro de Costo
    const ctx2 = document.getElementById('chart-cost-centers')?.getContext('2d');
    if (ctx2) {
        if (chartCostCenters) chartCostCenters.destroy();
        chartCostCenters = new Chart(ctx2, {
            type: 'doughnut',
            data: {
                labels: ['Planta Cleibert', 'Jumbo 325', 'Mina Subterránea', 'Serv. Generales', 'Laboratorio'],
                datasets: [{
                    data: [45, 25, 15, 10, 5],
                    backgroundColor: ['#10B981', '#F59E0B', '#0284C7', '#8B5CF6', '#EC4899'],
                    borderColor: '#0F172A',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom', labels: { color: '#94A3B8', font: { size: 10 } } }
                }
            }
        });
    }
}

// -------------------------------------------------------------
// CATÁLOGO & PRODUCTOS
// -------------------------------------------------------------
async function fetchProducts() {
    productsCache = await api('/products');
    renderProductsTable(productsCache);
}

function renderProductsTable(products) {
    const tbody = document.getElementById('products-table-body');
    if (!tbody) return;
    tbody.innerHTML = '';

    products.forEach(p => {
        const inv = p.inventario || { stock_actual: 0, stock_minimo: 0, costo_unitario_promedio: 0, costo_total: 0 };
        const isLow = inv.stock_actual <= inv.stock_minimo && inv.stock_actual > 0;
        const isZero = inv.stock_actual === 0;

        let badge = '<span class="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 text-[10px] whitespace-nowrap">ÓPTIMO</span>';
        if (isZero) {
            badge = '<span class="px-2 py-0.5 rounded bg-slate-800 text-slate-400 text-[10px] whitespace-nowrap">SIN STOCK</span>';
        } else if (isLow) {
            badge = '<span class="px-2 py-0.5 rounded bg-red-500/20 text-red-400 text-[10px] whitespace-nowrap animate-pulse">REABASTECER</span>';
        }

        const tr = document.createElement('tr');
        tr.className = 'hover:bg-slate-800/40 transition-colors border-b border-slate-800/60';
        tr.innerHTML = `
            <td class="px-4 py-2.5 font-bold text-amber-400 whitespace-nowrap">${p.id}</td>
            <td class="px-4 py-2.5 font-sans font-medium text-white min-w-[200px]">${p.nombre}</td>
            <td class="px-4 py-2.5 font-sans text-slate-400 text-[11px] min-w-[150px]">${p.nombre_categoria || '-'}</td>
            <td class="px-4 py-2.5 text-center font-bold text-slate-300 whitespace-nowrap">${p.unidad_medida_abreviatura || 'UND'}</td>
            <td class="px-4 py-2.5 text-right text-slate-400 whitespace-nowrap">${inv.stock_minimo.toLocaleString('en-US', { minimumFractionDigits: 2 })}</td>
            <td class="px-4 py-2.5 text-right font-bold whitespace-nowrap ${inv.stock_actual > 0 ? 'text-white' : 'text-slate-500'}">${inv.stock_actual.toLocaleString('en-US', { minimumFractionDigits: 2 })}</td>
            <td class="px-4 py-2.5 text-right text-emerald-400 whitespace-nowrap font-mono">$${inv.costo_unitario_promedio.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</td>
            <td class="px-4 py-2.5 text-right font-bold text-white whitespace-nowrap font-mono">$${inv.costo_total.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</td>
            <td class="px-4 py-2.5 text-center whitespace-nowrap">${badge}</td>
        `;
        tbody.appendChild(tr);
    });
}

function filterProducts() {
    const q = document.getElementById('search-product').value.trim().toLowerCase();
    const catId = document.getElementById('filter-category').value;

    let filtered = productsCache.filter(p => {
        const matchQ = p.nombre.toLowerCase().includes(q) || String(p.id).includes(q);
        const matchCat = catId ? p.id_categoria === parseInt(catId) : true;
        const inv = p.inventario || { stock_actual: 0, stock_minimo: 0 };
        const matchLow = onlyLowStockFilter ? (inv.stock_actual <= inv.stock_minimo) : true;
        return matchQ && matchCat && matchLow;
    });

    renderProductsTable(filtered);
}

function toggleOnlyLowStock() {
    onlyLowStockFilter = !onlyLowStockFilter;
    const btn = document.getElementById('btn-low-stock');
    if (onlyLowStockFilter) {
        btn.classList.add('bg-red-500/20', 'text-red-400', 'border-red-500/40');
    } else {
        btn.classList.remove('bg-red-500/20', 'text-red-400', 'border-red-500/40');
    }
    filterProducts();
}

async function handleCreateProduct(e) {
    e.preventDefault();
    const payload = {
        nombre: document.getElementById('p-name').value.trim().toUpperCase(),
        id_categoria: parseInt(document.getElementById('p-category').value),
        id_unidad_medida: parseInt(document.getElementById('p-unit').value),
        stock_minimo: parseFloat(document.getElementById('p-min-stock').value) || 0,
        descripcion: document.getElementById('p-desc').value.trim()
    };

    try {
        await api('/products', 'POST', payload);
        showToast('Producto creado con éxito', 'success');
        closeModal('modal-product');
        e.target.reset();
        await fetchProducts();
        await fetchDashboardStats();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// -------------------------------------------------------------
// VALES DE ENTRADA
// -------------------------------------------------------------
async function fetchEntries() {
    const entries = await api('/entries');
    const tbody = document.getElementById('entries-table-body');
    if (!tbody) return;
    tbody.innerHTML = '';

    entries.forEach(ent => {
        const isDirect = ent.tipo_entrada === 'carga_directa';
        const typeBadge = isDirect
            ? '<span class="px-2 py-0.5 rounded bg-amber-500/10 text-amber-400 text-[10px] whitespace-nowrap">CARGA DIRECTA</span>'
            : '<span class="px-2 py-0.5 rounded bg-sky-500/10 text-sky-400 text-[10px] whitespace-nowrap">INVENTARIO</span>';
        
        const isVoid = ent.estado === 'anulado';
        const statusBadge = isVoid
            ? '<span class="px-2 py-0.5 rounded bg-red-500/20 text-red-400 text-[10px] whitespace-nowrap">ANULADO</span>'
            : '<span class="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 text-[10px] whitespace-nowrap">ACTIVO</span>';

        const tr = document.createElement('tr');
        tr.className = 'border-b border-slate-800/60 hover:bg-slate-800/40';
        tr.innerHTML = `
            <td class="px-4 py-2.5 font-bold text-sky-400 whitespace-nowrap">${ent.numero_entrada}</td>
            <td class="px-4 py-2.5 text-slate-400 whitespace-nowrap">${new Date(ent.fecha).toLocaleDateString()}</td>
            <td class="px-4 py-2.5 text-white font-sans min-w-[200px]">${ent.nombre_proveedor || '-'} <span class="text-slate-400 text-xs font-mono">(${ent.numero_nota_entrega || 'S/N'})</span></td>
            <td class="px-4 py-2.5 whitespace-nowrap">${typeBadge}</td>
            <td class="px-4 py-2.5 text-slate-300 font-sans min-w-[180px]">${isDirect ? `${ent.nombre_centro_costo_destino} (${ent.nombre_personal_recibe})` : 'Almacén Principal'}</td>
            <td class="px-4 py-2.5 text-center whitespace-nowrap">${statusBadge}</td>
            <td class="px-4 py-2.5 text-center whitespace-nowrap">
                ${!isVoid ? `<button onclick="voidEntry(${ent.id})" class="text-red-400 hover:text-red-300 text-xs" title="Anular Vale"><i data-lucide="ban" class="w-3.5 h-3.5"></i></button>` : '-'}
            </td>
        `;
        tbody.appendChild(tr);
    });
    lucide.createIcons();
}

function toggleEntryType(type) {
    const directFields = document.getElementById('direct-load-fields');
    if (type === 'carga_directa') {
        directFields.classList.remove('hidden');
    } else {
        directFields.classList.add('hidden');
    }
}

function addEntryItemRow() {
    const container = document.getElementById('entry-items-container');
    const rowId = Date.now();
    const div = document.createElement('div');
    div.id = `entry-row-${rowId}`;
    div.className = 'grid grid-cols-12 gap-2 items-center bg-slate-950 p-2 rounded-lg border border-slate-800';

    let options = productsCache.map(p => `<option value="${p.id}">${p.nombre} (${p.unidad_medida_abreviatura || 'UND'})</option>`).join('');

    div.innerHTML = `
        <div class="col-span-6">
            <select class="w-full bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white item-prod">
                ${options}
            </select>
        </div>
        <div class="col-span-2">
            <input type="number" step="any" placeholder="Cant." class="w-full bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white item-qty font-mono" required>
        </div>
        <div class="col-span-3">
            <input type="number" step="any" placeholder="Costo Total $" class="w-full bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white item-cost font-mono" required>
        </div>
        <div class="col-span-1 text-center">
            <button type="button" onclick="document.getElementById('entry-row-${rowId}').remove()" class="text-slate-500 hover:text-red-400"><i data-lucide="trash" class="w-3.5 h-3.5"></i></button>
        </div>
    `;
    container.appendChild(div);
    lucide.createIcons();
}

async function handleCreateEntry(e) {
    e.preventDefault();
    const rows = document.querySelectorAll('#entry-items-container > div');
    if (rows.length === 0) {
        showToast('Debe agregar al menos un producto a la entrada', 'warning');
        return;
    }

    const detalles = [];
    rows.forEach(r => {
        const id_producto = parseInt(r.querySelector('.item-prod').value);
        const cantidad = parseFloat(r.querySelector('.item-qty').value);
        const costo_total = parseFloat(r.querySelector('.item-cost').value);
        if (id_producto && cantidad > 0 && costo_total >= 0) {
            detalles.push({ id_producto, cantidad, costo_total });
        }
    });

    const type = document.getElementById('ent-type').value;
    const payload = {
        tipo_entrada: type,
        id_proveedor: parseInt(document.getElementById('ent-supplier').value) || null,
        numero_nota_entrega: document.getElementById('ent-doc-num').value.trim() || null,
        observaciones: document.getElementById('ent-notes').value.trim() || null,
        detalles
    };

    if (type === 'carga_directa') {
        payload.id_centro_costo_destino = parseInt(document.getElementById('ent-cc-dest').value);
        payload.id_personal_recibe = parseInt(document.getElementById('ent-pers-recibe').value);
    }

    try {
        const res = await api('/entries', 'POST', payload);
        showToast(`Vale ${res.numero_entrada} generado exitosamente`, 'success');
        closeModal('modal-entry');
        e.target.reset();
        document.getElementById('entry-items-container').innerHTML = '';
        await fetchEntries();
        await fetchProducts();
        await fetchDashboardStats();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function voidEntry(id) {
    const reason = prompt('Ingrese el motivo obligatorio para anular el vale de entrada:');
    if (!reason || !reason.trim()) return;

    try {
        await api(`/entries/${id}/void`, 'POST', { motivo_anulacion: reason.trim() });
        showToast('Vale de entrada anulado y stock revertido', 'info');
        await fetchEntries();
        await fetchProducts();
        await fetchDashboardStats();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// -------------------------------------------------------------
// VALES DE SALIDA
// -------------------------------------------------------------
async function fetchExits() {
    const exits = await api('/exits');
    const tbody = document.getElementById('exits-table-body');
    if (!tbody) return;
    tbody.innerHTML = '';

    exits.forEach(sal => {
        const isVoid = sal.estado === 'anulado';
        const statusBadge = isVoid
            ? '<span class="px-2 py-0.5 rounded bg-red-500/20 text-red-400 text-[10px] whitespace-nowrap">ANULADO</span>'
            : '<span class="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 text-[10px] whitespace-nowrap">ACTIVO</span>';

        const totalMonto = sal.detalles?.reduce((acc, d) => acc + (d.costo_total || 0), 0) || 0;

        const tr = document.createElement('tr');
        tr.className = 'border-b border-slate-800/60 hover:bg-slate-800/40';
        tr.innerHTML = `
            <td class="px-4 py-2.5 font-bold text-amber-400 whitespace-nowrap">${sal.numero_salida}</td>
            <td class="px-4 py-2.5 text-slate-400 whitespace-nowrap">${new Date(sal.fecha).toLocaleDateString()}</td>
            <td class="px-4 py-2.5 text-white font-sans font-medium min-w-[160px]">${sal.nombre_centro_costo}</td>
            <td class="px-4 py-2.5 text-slate-300 font-sans min-w-[180px]">${sal.nombre_personal_autorizado} <span class="text-slate-500 text-xs">(${sal.cargo_personal_autorizado || 'Obrero'})</span></td>
            <td class="px-4 py-2.5 text-right font-bold text-white whitespace-nowrap font-mono">$${totalMonto.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</td>
            <td class="px-4 py-2.5 text-center whitespace-nowrap">${statusBadge}</td>
            <td class="px-4 py-2.5 text-center whitespace-nowrap flex items-center justify-center gap-1.5">
                <button onclick="openPrintExitModal(${sal.id})" class="text-amber-400 hover:text-amber-300 p-1" title="Ver / Imprimir Solicitud de Despacho"><i data-lucide="printer" class="w-3.5 h-3.5"></i></button>
                ${!isVoid ? `<button onclick="voidExit(${sal.id})" class="text-red-400 hover:text-red-300 p-1" title="Anular Vale"><i data-lucide="ban" class="w-3.5 h-3.5"></i></button>` : ''}
            </td>
        `;
        tbody.appendChild(tr);
    });
    lucide.createIcons();
}

async function openPrintExitModal(id) {
    try {
        const sal = await api(`/exits/${id}`);
        const dateStr = new Date(sal.fecha).toLocaleDateString();

        document.getElementById('v-num').textContent = sal.numero_salida.replace(/[^0-9]/g, '').slice(-6) || sal.numero_salida;
        document.getElementById('v-date').textContent = dateStr;
        document.getElementById('v-unit-user').textContent = sal.nombre_centro_costo || 'PLANTA';
        document.getElementById('v-cc').textContent = sal.nombre_centro_costo || 'GENERAL';

        document.getElementById('v-sol-name').textContent = sal.nombre_personal_autorizado || '';
        document.getElementById('v-sol-date').textContent = dateStr;
        document.getElementById('v-alm-name').textContent = sal.registrado_por || 'Jose Brito';
        document.getElementById('v-alm-date').textContent = dateStr;
        document.getElementById('v-rec-name').textContent = sal.nombre_personal_autorizado || '';
        document.getElementById('v-rec-date').textContent = dateStr;

        const tbody = document.getElementById('v-items-tbody');
        tbody.innerHTML = '';

        const items = sal.detalles || [];
        for (let i = 0; i < 10; i++) {
            const it = items[i];
            const tr = document.createElement('tr');
            tr.className = 'border-b border-black h-6';
            if (it) {
                tr.innerHTML = `
                    <td class="border-r border-black font-bold">${i + 1}</td>
                    <td class="border-r border-black text-left px-2 font-semibold uppercase">${it.nombre_producto || '-'}</td>
                    <td class="border-r border-black uppercase text-[9px]">${sal.nombre_centro_costo || '-'}</td>
                    <td class="border-r border-black font-mono font-bold">${it.unidad_medida || 'UND'}</td>
                    <td class="font-mono font-bold">${it.cantidad}</td>
                `;
            } else {
                tr.innerHTML = `
                    <td class="border-r border-black text-slate-300 font-bold">${i + 1}</td>
                    <td class="border-r border-black"></td>
                    <td class="border-r border-black"></td>
                    <td class="border-r border-black"></td>
                    <td></td>
                `;
            }
            tbody.appendChild(tr);
        }

        openModal('modal-print-exit');
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function addExitItemRow() {
    const container = document.getElementById('exit-items-container');
    const rowId = Date.now();
    const div = document.createElement('div');
    div.id = `exit-row-${rowId}`;
    div.className = 'grid grid-cols-12 gap-2 items-center bg-slate-950 p-2 rounded-lg border border-slate-800';

    let options = productsCache.map(p => {
        const stk = p.inventario ? p.inventario.stock_actual : 0;
        return `<option value="${p.id}" data-stock="${stk}">${p.nombre} (Stock: ${stk} ${p.unidad_medida_abreviatura || 'UND'})</option>`;
    }).join('');

    div.innerHTML = `
        <div class="col-span-8">
            <select class="w-full bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white item-prod">
                ${options}
            </select>
        </div>
        <div class="col-span-3">
            <input type="number" step="any" placeholder="Cantidad a Despachar" class="w-full bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white item-qty font-mono" required>
        </div>
        <div class="col-span-1 text-center">
            <button type="button" onclick="document.getElementById('exit-row-${rowId}').remove()" class="text-slate-500 hover:text-red-400"><i data-lucide="trash" class="w-3.5 h-3.5"></i></button>
        </div>
    `;
    container.appendChild(div);
    lucide.createIcons();
}

async function handleCreateExit(e) {
    e.preventDefault();
    const rows = document.querySelectorAll('#exit-items-container > div');
    if (rows.length === 0) {
        showToast('Debe agregar al menos un producto a la salida', 'warning');
        return;
    }

    const detalles = [];
    rows.forEach(r => {
        const id_producto = parseInt(r.querySelector('.item-prod').value);
        const cantidad = parseFloat(r.querySelector('.item-qty').value);
        if (id_producto && cantidad > 0) {
            detalles.push({ id_producto, cantidad });
        }
    });

    const payload = {
        id_centro_costo: parseInt(document.getElementById('exit-cc').value),
        id_personal_autorizado: parseInt(document.getElementById('exit-personnel').value),
        observaciones: document.getElementById('exit-notes').value.trim() || null,
        detalles
    };

    try {
        const res = await api('/exits', 'POST', payload);
        showToast(`Vale de Salida ${res.numero_salida} emitido exitosamente`, 'success');
        closeModal('modal-exit');
        e.target.reset();
        document.getElementById('exit-items-container').innerHTML = '';
        await fetchExits();
        await fetchProducts();
        await fetchDashboardStats();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function voidExit(id) {
    const reason = prompt('Ingrese el motivo obligatorio para anular el vale de salida:');
    if (!reason || !reason.trim()) return;

    try {
        await api(`/exits/${id}/void`, 'POST', { motivo_anulacion: reason.trim() });
        showToast('Vale de salida anulado y stock restaurado', 'info');
        await fetchExits();
        await fetchProducts();
        await fetchDashboardStats();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// -------------------------------------------------------------
// PROVEEDORES & PERSONAL
// -------------------------------------------------------------
function renderSuppliers() {
    const grid = document.getElementById('suppliers-grid');
    if (!grid) return;
    grid.innerHTML = '';

    suppliersCache.forEach(s => {
        const card = document.createElement('div');
        card.className = 'bg-slate-900/80 border border-slate-800 p-4 rounded-xl space-y-2 hover:border-purple-500/40 transition-colors shadow-lg';
        card.innerHTML = `
            <div class="flex items-center justify-between">
                <span class="text-xs font-bold text-purple-400 font-mono">${s.documento_fiscal || 'S/RIF'}</span>
                <span class="px-1.5 py-0.5 rounded bg-emerald-500/10 text-emerald-400 text-[10px]">ACTIVO</span>
            </div>
            <h4 class="text-sm font-bold text-white">${s.razon_social}</h4>
            <div class="text-xs text-slate-400 space-y-1 font-mono">
                <p class="flex items-center gap-1.5"><i data-lucide="phone" class="w-3.5 h-3.5 text-slate-500"></i> ${s.telefono || 'Sin teléfono'}</p>
                <p class="flex items-center gap-1.5"><i data-lucide="mail" class="w-3.5 h-3.5 text-slate-500"></i> ${s.correo || 'Sin correo'}</p>
                <p class="flex items-center gap-1.5 font-sans"><i data-lucide="map-pin" class="w-3.5 h-3.5 text-slate-500"></i> ${s.direccion || 'No especificada'}</p>
            </div>
        `;
        grid.appendChild(card);
    });
    lucide.createIcons();
}

async function handleCreateSupplier(e) {
    e.preventDefault();
    const payload = {
        razon_social: document.getElementById('sup-name').value.trim().toUpperCase(),
        documento_fiscal: document.getElementById('sup-doc').value.trim().toUpperCase() || null,
        telefono: document.getElementById('sup-phone').value.trim() || null,
        correo: document.getElementById('sup-email').value.trim() || null,
        persona_contacto: document.getElementById('sup-contact').value.trim() || null,
        direccion: document.getElementById('sup-address').value.trim() || null
    };

    try {
        await api('/suppliers', 'POST', payload);
        showToast('Proveedor registrado exitosamente', 'success');
        closeModal('modal-supplier');
        e.target.reset();
        await fetchMasterData();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function renderPersonnel() {
    const grid = document.getElementById('personnel-grid');
    if (!grid) return;
    grid.innerHTML = '';

    personnelCache.forEach(p => {
        const card = document.createElement('div');
        card.className = 'bg-slate-900/80 border border-slate-800 p-4 rounded-xl space-y-2 hover:border-cyan-500/40 transition-colors shadow-lg';
        card.innerHTML = `
            <div class="flex items-center justify-between">
                <span class="text-xs font-bold text-cyan-400 font-mono">${p.cedula}</span>
                <span class="px-1.5 py-0.5 rounded bg-emerald-500/10 text-emerald-400 text-[10px]">AUTORIZADO</span>
            </div>
            <h4 class="text-sm font-bold text-white">${p.nombre_completo}</h4>
            <div class="text-xs text-slate-400 space-y-1">
                <p class="text-amber-400 font-medium font-sans flex items-center gap-1.5"><i data-lucide="badge" class="w-3.5 h-3.5"></i> ${p.cargo}</p>
                <p class="text-slate-400 font-sans flex items-center gap-1.5"><i data-lucide="layers" class="w-3.5 h-3.5"></i> Destino: ${p.nombre_centro_costo || 'General'}</p>
            </div>
        `;
        grid.appendChild(card);
    });
    lucide.createIcons();
}

async function handleCreatePersonnel(e) {
    e.preventDefault();
    const payload = {
        nombre_completo: document.getElementById('pers-name').value.trim().toUpperCase(),
        cedula: document.getElementById('pers-cedula').value.trim().toUpperCase(),
        cargo: document.getElementById('pers-cargo').value.trim().toUpperCase(),
        id_centro_costo: parseInt(document.getElementById('pers-cc').value) || null
    };

    try {
        await api('/personnel', 'POST', payload);
        showToast('Personal registrado exitosamente', 'success');
        closeModal('modal-personnel');
        e.target.reset();
        await fetchMasterData();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// -------------------------------------------------------------
// MODALES Y TOASTS
// -------------------------------------------------------------
function openModal(id) {
    const el = document.getElementById(id);
    if (el) el.classList.remove('hidden');
    if (id === 'modal-entry' && document.getElementById('entry-items-container').children.length === 0) {
        addEntryItemRow();
    }
    if (id === 'modal-exit' && document.getElementById('exit-items-container').children.length === 0) {
        addExitItemRow();
    }
    lucide.createIcons();
}

function closeModal(id) {
    const el = document.getElementById(id);
    if (el) el.classList.add('hidden');
}

function showToast(msg, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    const colors = {
        'success': 'bg-emerald-950 border-emerald-600 text-emerald-200',
        'error': 'bg-red-950 border-red-600 text-red-200',
        'warning': 'bg-amber-950 border-amber-600 text-amber-200',
        'info': 'bg-sky-950 border-sky-600 text-sky-200'
    };

    toast.className = `p-3 rounded-lg border text-xs font-medium shadow-2xl flex items-center gap-2 transition-all ${colors[type] || colors.info}`;
    toast.innerHTML = `<span>${msg}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}
