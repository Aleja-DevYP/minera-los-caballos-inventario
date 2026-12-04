# Minera Los Caballos — Sistema de Inventario

Sistema web multiusuario para el control de inventario, costeo **PMP** (Precio Medio Ponderado), registro de vales de almacén y analítica operativa para una operación minera.

Interfaz oscura, densa en datos y pensada para usarse rápido en faena: catálogo, entradas, salidas, kardex, centros de costo y reportes imprimibles.

> **Demo:** el proyecto corre en local en menos de cinco minutos y arranca con datos de
> demostración. Mira [Cómo correrlo en local](#cómo-correrlo-en-local).

![Dashboard de inventario, con KPIs de stock y valorización](docs/dashboard.png)

![Inventario valorizado con costeo por Precio Medio Ponderado](docs/inventario.png)

---

## Qué incluye

| Módulo | Qué hace |
| --- | --- |
| **Dashboard** | KPIs de stock y valorización, consumo por frente de trabajo, acciones rápidas y alertas de stock mínimo. |
| **Catálogo** | Productos con código, categoría, unidad, stock mínimo y costo promedio calculado. |
| **Entradas** | Registro de compras con proveedor, factura, centro de costo y detalle por producto. |
| **Salidas / vales** | Entrega de material a personal autorizado con vale imprimible y firma. |
| **Kardex** | Historial de movimientos por producto con saldo y costo resultante. |
| **Reportes** | Inventario valorizado, consumo por centro de costo y reporte imprimible. |
| **Administración** | Usuarios, personal autorizado, proveedores, unidades y centros de costo. |

### El motor de costeo

El costo no se edita a mano: se **recalcula desde los movimientos activos**. Cada entrada actualiza el costo promedio ponderado y cada salida lo consume. Los campos de stock en `products` son derivados y se reconstruyen desde `movements`, así que el sistema puede recalcularse completo sin perder consistencia.

```
PMP = (stock_actual × costo_actual + cantidad_entrada × costo_entrada)
      ─────────────────────────────────────────────────────────────────
                     stock_actual + cantidad_entrada
```

---

## Arquitectura

```
┌─────────────────────────┐        HTTPS / JWT        ┌──────────────────────────┐
│  Next.js 14 + TypeScript│  ───────────────────────▶ │  FastAPI (Python 3.11)   │
│  Tailwind · Chart.js    │                           │  SQLAlchemy 2 · Pydantic │
└─────────────────────────┘                           └────────────┬─────────────┘
                                                                   │
                                                        ┌──────────▼───────────┐
                                                        │  PostgreSQL          │
                                                        │  (Supabase / Render) │
                                                        └──────────────────────┘
```

- **Frontend actual:** `frontend-next/` — Next.js 14, TypeScript, Tailwind, Chart.js, lucide-react.
- **Primera versión:** `frontend/` — SPA en HTML/CSS/JS servida por FastAPI en `/`.
- **Backend:** `backend/` — API REST con routers por dominio, JWT y bcrypt.
- **Base de datos:** PostgreSQL en producción, SQLite en local (sin configuración).

---

## Cómo correrlo en local

Requiere Python 3.11+ y Node 20+.

```bash
# 1. Backend (SQLite por defecto, no necesitas base de datos)
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -r backend/requirements.txt
python backend/scripts/init_db.py
uvicorn backend.app.main:app --reload --port 8000
```

```bash
# 2. Frontend
cd frontend-next
npm install
npm run dev
```

Abre `http://localhost:3000`. La API queda en `http://localhost:8000` y su documentación en `http://localhost:8000/docs`.

El usuario inicial de desarrollo es `admin` / `admin123`. Define `ADMIN_PASSWORD` antes de desplegar.

### Variables de entorno

| Variable | Por defecto | Descripción |
| --- | --- | --- |
| `DATABASE_URL` | `sqlite:///./inventario.db` | Cadena de conexión. En producción, PostgreSQL. |
| `SECRET_KEY` | `dev-only-change-me` | Firma de los JWT. **Obligatoria en producción.** |
| `ENVIRONMENT` | `development` | `development` o `production`. |
| `ADMIN_PASSWORD` | `admin123` | Clave del admin al inicializar. Cámbiala. |

Copia `.env.example` a `.env` y ajusta los valores. Nunca subas `.env` al repositorio.

---

## Estructura

```
backend/
  app/
    routers/        # auth, products, entries, exits, dashboard, ...
    services/       # inventory.py → motor de costeo PMP
    models.py       # tablas SQLAlchemy
    schemas.py      # contratos Pydantic
    auth.py         # JWT + bcrypt
  scripts/          # init_db, migración desde Excel, pruebas
frontend-next/      # app Next.js (producción)
frontend/           # primera SPA servida por FastAPI
```

---

## Decisiones técnicas

- **Router por dominio** en lugar de un archivo gigante: cada recurso tiene su propio contrato y sus pruebas.
- **Consultas con `joinedload`** para eliminar N+1 en productos, entradas y salidas.
- **Costo derivado, no almacenado a mano**: el kardex siempre puede reconstruirse.
- **JWT de 7 días** porque el personal de faena no puede iniciar sesión a cada rato.
- **Reportes imprimibles** con CSS de impresión, sin depender de un servicio externo.

---

## Autor

**Carlos Zorrilla** — [GitHub](https://github.com/Aleja-DevYP) · [Portafolio](https://aleja-devyp.github.io)

Proyecto desarrollado para la operación de Minera Los Caballos. Los datos del repositorio son de demostración.
