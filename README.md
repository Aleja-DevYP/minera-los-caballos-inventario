# Sistema de Gestión de Inventario — Minera Los Caballos

Sistema web multiusuario para el control de inventario, costeo PMP (Precio Medio Ponderado), registro de vales de almacén y analítica en tiempo real para operaciones mineras.

## 🚀 Arquitectura
- **Backend:** FastAPI (Python 3.12)
- **Base de Datos:** PostgreSQL (en Render) / SQLite (entorno local)
- **Frontend:** SPA interactiva responsiva (Tailwind CSS / UI Moderna)
- **Despliegue:** Render Cloud

## 📋 Plan de Desarrollo por Fases
- [x] **Fase 0:** Inicialización del Repositorio en GitHub y estructura base.
- [x] **Fase 1:** Modelado de datos, configuración de base de datos y autenticación.
- [x] **Fase 2:** Módulo Catálogo de Productos, vales de almacén y motor de costeo PMP.
- [ ] **Fase 3:** Carga y Migración de los 278+ productos desde el Excel.
- [ ] **Fase 4:** Kardex, Dashboard de métricas y exportación de reportes.
- [ ] **Fase 5:** Frontend web y pruebas de interfaz de usuario.
- [ ] **Fase 6:** Configuración final y despliegue en producción en Render.

## 💡 Convenciones del código
- **Idioma de los identificadores:** inglés (ej. `current_stock`, `MovementItem`).
  Se conserva para mantener el contrato de la API y la base de datos estable.
- **Comentarios y docstrings:** en español, explicando el *porqué* de cada
  decisión para facilitar el mantenimiento futuro.
- **Motor contable:** el PMP (services/inventory.py) recalcula stock, costo
  promedio y valorización desde los movimientos activos. Los campos de stock
  de `products` son derivados y no deben editarse manualmente.

## 🚀 Ejecución local (desarrollo)
```bash
# Dependencias
pip install -r backend/requirements.txt

# Inicializar BD (crea tablas, admin y centros de costo)
python backend/scripts/init_db.py

# Probar el motor PMP (crea/limpia datos de prueba)
python backend/scripts/test_db_operations.py

# Levantar la API (Swagger en http://localhost:8000/docs)
uvicorn backend.app.main:app --reload
```

> Usuario administrador por defecto: `admin` / `admin123` (solo desarrollo).

---
**Desarrollado por:** Ing. Carlos Zorrilla