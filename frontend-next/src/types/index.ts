export interface User {
  id: number;
  username: string;
  nombre_completo: string;
  rol: string;
  email?: string;
  activo: boolean;
}

export interface Category {
  id: number;
  nombre: string;
  descripcion?: string;
}

export interface UnitOfMeasure {
  id: number;
  nombre: string;
  abreviatura: string;
}

export interface CostCenter {
  id: number;
  codigo: string;
  nombre: string;
  descripcion?: string;
  activo: boolean;
}

export interface Supplier {
  id: number;
  razon_social: string;
  documento_fiscal?: string;
  telefono?: string;
  correo?: string;
  persona_contacto?: string;
  direccion?: string;
  activo: boolean;
}

export interface Personnel {
  id: number;
  nombre_completo: string;
  cedula: string;
  cargo: string;
  id_centro_costo?: number;
  nombre_centro_costo?: string;
  activo: boolean;
}

export interface InventoryItem {
  id_producto: number;
  stock_actual: number;
  stock_minimo: number;
  costo_unitario_promedio: number;
  costo_total: number;
}

export interface Product {
  id: number;
  nombre: string;
  descripcion?: string;
  id_categoria: number;
  nombre_categoria?: string;
  id_unidad_medida: number;
  unidad_medida_nombre?: string;
  unidad_medida_abreviatura?: string;
  inventario?: InventoryItem;
}

export interface EntryDetail {
  id?: number;
  id_producto: number;
  nombre_producto?: string;
  unidad_medida?: string;
  cantidad: number;
  costo_total: number;
  costo_unitario?: number;
}

export interface Entry {
  id: number;
  numero_entrada: string;
  fecha: string;
  tipo_entrada: 'compra' | 'ajuste' | 'carga_directa';
  id_proveedor?: number;
  nombre_proveedor?: string;
  numero_nota_entrega?: string;
  id_centro_costo_destino?: number;
  nombre_centro_costo_destino?: string;
  id_personal_recibe?: number;
  nombre_personal_recibe?: string;
  observaciones?: string;
  estado: 'activo' | 'anulado';
  registrado_por?: string;
  detalles: EntryDetail[];
}

export interface ExitDetail {
  id?: number;
  id_producto: number;
  nombre_producto?: string;
  unidad_medida?: string;
  cantidad: number;
  costo_unitario?: number;
  costo_total?: number;
}

export interface Exit {
  id: number;
  numero_salida: string;
  fecha: string;
  id_centro_costo: number;
  nombre_centro_costo: string;
  id_personal_autorizado: number;
  nombre_personal_autorizado: string;
  cargo_personal_autorizado?: string;
  observaciones?: string;
  estado: 'activo' | 'anulado';
  registrado_por?: string;
  detalles: ExitDetail[];
}

export interface DashboardStats {
  total_productos: number;
  productos_con_stock: number;
  total_categorias: number;
  total_proveedores: number;
  total_personal_autorizado: number;
  total_centros_costo: number;
  valor_total_inventario_usd: number;
  alertas_stock_minimo: number;
  total_quiebres_stock: number;
  entradas_mes_cantidad: number;
  entradas_mes_valor: number;
  salidas_mes_cantidad: number;
  salidas_mes_valor: number;
  top_materiales_valor?: Array<{
    nombre: string;
    stock: number;
    umb: string;
    pmp: number;
    valor_total: number;
  }>;
}
