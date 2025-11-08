# Plan de Desarrollo: SyncFlow

## 🎯 Objetivo
Web app que actúa como "Version Browser & Loader" entre Flow Production Tracking y SyncSketch, permitiendo buscar, filtrar y gestionar versiones de Flow en reviews de SyncSketch en tiempo real, con sistema extensible de Quick Actions.

---

## 📐 Arquitectura

### Stack Tecnológico
- **Backend:** FastAPI (Python 3.10+, async)
- **Frontend:** React + TypeScript (Vite)
- **Flow Integration:** shotgun-api3 (Python API oficial)
- **SyncSketch Integration:** syncsketch-python (API oficial)
- **Configuración:** .env + quick_actions.yaml
- **Sin persistencia:** Todo en tiempo real consultando APIs
- **Deploy:** Single-user (instancia personal)

### Estructura del Proyecto
```
syncflow/
├── .env                      # Credenciales Flow + SyncSketch
├── .env.example              # Template para usuarios
├── quick_actions.yaml        # Definiciones de quick actions
├── quick_actions.example.yaml
├── backend/
│   ├── api/
│   │   ├── routers/
│   │   │   ├── syncsketch.py # Review operations
│   │   │   ├── flow.py       # Version queries
│   │   │   ├── quick_actions.py # Quick actions endpoints
│   │   │   └── health.py     # Health checks
│   │   └── main.py           # FastAPI app
│   ├── services/
│   │   ├── flow_service.py        # Lógica Flow
│   │   ├── syncsketch_service.py  # Lógica SyncSketch
│   │   ├── version_parser.py     # Parse naming convention
│   │   └── quick_actions_service.py # Load & execute quick actions
│   ├── models/
│   │   └── schemas.py        # Pydantic models
│   └── config.py             # Load .env
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ReviewPanel/      # Current review items
│   │   │   ├── BrowserPanel/     # Flow version browser
│   │   │   ├── QuickActionsPanel/ # Quick actions buttons
│   │   │   └── QuickResultsModal/ # Temporal results overlay
│   │   ├── services/         # API clients
│   │   ├── hooks/            # Custom hooks
│   │   └── types/            # TypeScript types
│   └── vite.config.ts
├── requirements.txt
└── README.md
```

---

## ⚙️ Configuración

### `.env` - Credenciales
```bash
# Flow Production Tracking
FLOW_URL=https://your-studio.shotgunstudio.com
FLOW_SCRIPT_NAME=syncflow_api
FLOW_API_KEY=your_flow_api_key

# SyncSketch
SYNCSKETCH_USERNAME=your_syncsketch_username
SYNCSKETCH_API_KEY=your_syncsketch_api_key

# App Config
FRONTEND_URL=http://localhost:5173
BACKEND_PORT=8000
```

### `quick_actions.yaml` - Sistema de Quick Actions
```yaml
quick_actions:
  - name: "All versions of this shot"
    description: "Get all versions of the selected shot, any department"
    icon: "shot"  # Para UI
    filters:
      - field: "entity"  # Shot
        operator: "is"
        value: "{shot}"  # Placeholder del item seleccionado

  - name: "Other departments (same shot)"
    description: "Get latest version of this shot from other departments"
    icon: "departments"
    filters:
      - field: "entity"
        operator: "is"
        value: "{shot}"
      - field: "sg_task"
        operator: "is_not"
        value: "{task}"
    sort:
      - field: "created_at"
        direction: "desc"
    limit: 1  # Por cada task

  - name: "Adjacent shots (approved)"
    description: "Get approved versions of ±2 shots"
    icon: "continuity"
    filters:
      - field: "entity.Shot.code"
        operator: "in"
        value: "{adjacent_shots:2}"  # Helper function
      - field: "sg_status_list"
        operator: "is"
        value: "apr"  # Approved

  - name: "Latest approved (this sequence)"
    description: "All latest approved versions in the sequence"
    icon: "sequence"
    filters:
      - field: "entity.Shot.sg_sequence"
        operator: "is"
        value: "{sequence}"
      - field: "sg_status_list"
        operator: "is"
        value: "apr"
```

**Placeholders disponibles:**
- `{shot}` → Shot entity del item seleccionado
- `{task}` → Task entity del item seleccionado
- `{sequence}` → Secuencia del shot
- `{version_number}` → Número de versión (v001, v003...)
- `{adjacent_shots:N}` → Helper que genera lista de shots ±N

---

## 🔧 Componentes Backend

### 1. **Config Service** (`config.py`)
- Cargar `.env` con `python-dotenv`
- Validar que todas las credenciales estén presentes
- Exponer como singleton para servicios

### 2. **Flow Service** (`flow_service.py`)
- **Conexión:** shotgun-api3 con script name + API key del .env
- **Funciones principales:**
  - `get_projects()` → Lista proyectos para dropdown
  - `get_versions_by_filters(project, filters_dict)` → Query genérica
  - `get_shot_by_code(project, shot_code)` → Resolver shot entity
  - `get_adjacent_shots(project, shot_code, range=2)` → Helper para continuidad
  - `parse_version_name(name)` → Extraer shot/task/version del nombre
- **Campos a retornar:** id, code, sg_status_list, sg_task, entity (Shot), sg_uploaded_movie (URL), image (thumbnail), created_at

### 3. **SyncSketch Service** (`syncsketch_service.py`)
- **Conexión:** syncsketch-python con email + API key del .env
- **Funciones principales:**
  - `get_review_by_url(url)` → Parsear URL y obtener review
  - `get_current_items(review_id)` → Listar versiones actuales
  - `add_version_by_url(review_id, flow_url, metadata)` → Añadir desde Flow
  - `delete_item(review_id, item_id)` → Eliminar versión
  - `reorder_items(review_id, item_ids_order)` → Batch delete+add en orden

### 4. **Quick Actions Service** (`quick_actions_service.py`)
- **Cargar YAML:** Parsear `quick_actions.yaml` al iniciar backend
- **Resolver placeholders:** Función que toma item seleccionado + quick action config → genera filtros SG concretos
  - `{shot}` → extraer entity del item
  - `{adjacent_shots:2}` → llamar a `get_adjacent_shots()`
- **Ejecutar query:** Llamar a `flow_service.get_versions_by_filters()` con filtros resueltos
- **Retornar resultados:** Lista de versiones formateadas

### 5. **API Endpoints** (FastAPI Routers)

#### `GET /api/config/status`
- Retorna: `{flow_connected: bool, syncsketch_connected: bool}`
- Health check de credenciales

#### `POST /api/syncsketch/connect`
- Body: `{url: string}`
- Retorna: `{review_id, review_name, project_info, current_items[]}`

#### `GET /api/flow/projects`
- Retorna: `{projects: [{id, name, code}]}`

#### `POST /api/flow/search`
- Body: `{project_id, filters: {shot?, task?, status?, sequence?, ...}}`
- Filters = campos SG reales
- Retorna: `{versions: [{id, name, thumbnail, url, shot, task, status}]}`

#### `GET /api/quick-actions/list`
- Retorna: `{quick_actions: [{name, description, icon}]}`
- Lista de quick actions disponibles del YAML

#### `POST /api/quick-actions/execute`
- Body: `{action_name: string, selected_item: {version_id, metadata}}`
- Resuelve placeholders + ejecuta query
- Retorna: `{versions: [...]}` (mismo formato que search)

#### `POST /api/syncsketch/add-version`
- Body: `{review_id, version_id (Flow), video_url, metadata}`
- Retorna: `{item_id, success}`

#### `DELETE /api/syncsketch/remove-version/{item_id}`
- Elimina versión de review

#### `PUT /api/syncsketch/reorder`
- Body: `{review_id, item_ids_order: [...]}`
- Retorna: `{success}`

---

## 🎨 Componentes Frontend

### 1. **Pantalla Inicial**
- Input para URL de SyncSketch review
- Dropdown de selección de proyecto Flow
- Indicador de status de conexión (credenciales del .env)
- Botón "Connect" → Llama `/api/syncsketch/connect`

### 2. **Dashboard Principal** (4 elementos)

#### Panel Izquierdo: "Current Review"
- Lista de versiones actuales en SyncSketch review
- Muestra: thumbnail, nombre, orden
- **Selección:** Click para seleccionar item (activa quick actions)
- Botones por item: eliminar (X), drag-to-reorder
- Botón "Refresh" para actualizar lista

#### Panel Central: "Flow Version Browser"
- **Filtros superiores (campos SG reales):**
  - Dropdown: Pipeline Step / Task Name
  - Input: Shot code (autocomplete)
  - Input: Sequence code
  - Dropdown: Status (sg_status_list)
  - Fecha range picker (created_at)
  - Botón "Search"
- **Grid de versiones:**
  - Thumbnails
  - Nombre, shot, task, status
  - Botón "+" para añadir a review
- Paginación

#### Panel Derecho: "Quick Actions"
- **Requiere item seleccionado** en Current Review
- Lista de botones (nombre + icono) según `quick_actions.yaml`
- Click → `POST /quick-actions/execute` → Abre modal

#### Modal Temporal: "Quick Action Results"
- Overlay/popup con resultados de quick action
- Grid de versiones (mismo UI que browser)
- Botones "Add to Review" o "Add All"
- Botón "Close" (no afecta filtros del browser principal)

### 3. **Estado Global** (React Context/Zustand)
- `currentReview`: Datos de review SyncSketch activa
- `flowProject`: Proyecto seleccionado
- `currentItems`: Versiones en review
- `selectedItem`: Item seleccionado para quick actions
- `quickActions`: Lista de quick actions disponibles (del backend)

---

## 🔄 Flujo de Datos Típico

### Escenario 1: Búsqueda Manual
1. Usuario selecciona proyecto + filtros SG → POST `/flow/search`
2. Backend query a Flow con filtros
3. Frontend muestra resultados en browser central
4. Usuario añade versión → POST `/add-version`

### Escenario 2: Quick Action
1. Usuario selecciona `SH010_FX_v003` en Current Review
2. Quick Actions panel se activa (botones disponibles)
3. Usuario click "Other departments (same shot)"
4. Frontend → POST `/quick-actions/execute` con metadata del item
5. Backend:
   - Resuelve `{shot}` → SH010 entity
   - Resuelve `{task}` → FX task
   - Genera filtros: `entity=SH010 AND task!=FX`
   - Query a Flow
6. Frontend abre modal con resultados (SH010_Lighting, SH010_Comp...)
7. Usuario click "Add All" → Batch POST `/add-version`

---

## 🚀 Fases de Implementación

### **Fase 1: Setup & Config**
- Setup FastAPI + React con Vite
- Sistema de .env (template + validación)
- Conexión a Flow con credenciales del .env
- Conexión a SyncSketch con credenciales del .env
- Health check endpoint

### **Fase 2: Core Backend Services**
- Flow service: queries con filtros genéricos
- SyncSketch service: get review, get/add/delete items
- Version name parser
- Endpoints básicos (connect, projects, search, add-version)

### **Fase 3: Frontend Base**
- Pantalla de conexión (URL + proyecto)
- Dashboard con 3 paneles (estructura básica)
- Current Review: lista + selección
- Browser: filtros SG + grid + añadir
- Integración con backend

### **Fase 4: Sistema de Quick Actions**
- Backend: quick_actions_service.py
  - Parser de YAML
  - Resolver placeholders (shot, task, sequence)
  - Helper `adjacent_shots`
- Endpoints: `/quick-actions/list` y `/execute`
- Frontend:
  - Quick Actions panel (botones dinámicos del YAML)
  - Modal de resultados temporales
  - Lógica de item seleccionado

### **Fase 5: Gestión Avanzada de Review**
- Eliminar versiones
- Reordenar (drag-and-drop UI + backend)
- Batch operations (add all, remove all)
- Refresh automático/polling

### **Fase 6: Polish & UX**
- Loading states, error handling
- Thumbnails caching
- Autocomplete en búsquedas
- Tooltips y documentación inline
- README con setup instructions
- Responsive design

---

## ⚠️ Consideraciones Técnicas

1. **Seguridad .env:** Añadir `.env` al `.gitignore`, proporcionar `.env.example`
2. **CORS:** FastAPI middleware para frontend local
3. **Rate Limiting:** Throttling en frontend para queries pesadas
4. **YAML Validation:** Validar estructura de quick_actions.yaml al iniciar backend
5. **Error Handling:**
   - Credenciales inválidas → mensaje claro al iniciar
   - Flow URL no accesible → error específico
   - Quick action con placeholder inválido → fallback
6. **Extensibilidad:** Documentar cómo crear nuevas quick actions en README

---

## 📄 Estructura de quick_actions.yaml

**Campos soportados:**
- `name`: Nombre mostrado en UI
- `description`: Tooltip/ayuda
- `icon`: Identificador de icono (opcional)
- `filters`: Array de filtros SG
  - `field`: Campo de SG (entity, sg_task, sg_status_list...)
  - `operator`: is, is_not, in, contains, greater_than...
  - `value`: Valor literal o placeholder `{}`
- `sort`: Array de ordenación (field + direction)
- `limit`: Limitar resultados

**Placeholders soportados:**
- `{shot}` - Entity del shot
- `{task}` - Task entity
- `{sequence}` - Secuencia del shot
- `{version_number}` - Número de versión
- `{adjacent_shots:N}` - Helper para shots ±N

---

## 📝 Notas de Implementación

### Naming Convention de Versiones
Las versiones en Flow siguen un formato estándar que permite parsear shot, task y número de versión del nombre. El parser debe ser flexible para soportar variaciones como:
- `SH010_FX_v003`
- `sq010_sh020_comp_v005`
- `010_lighting_v001`

### Sistema de Quick Actions
El sistema de quick actions es completamente extensible. Los usuarios pueden añadir sus propias queries editando el archivo `quick_actions.yaml` sin necesidad de modificar código. Los placeholders se resuelven en tiempo de ejecución basándose en el item seleccionado.

### Performance
- No hay base de datos, todas las consultas son en tiempo real
- Considerar implementar cache simple en memoria para queries repetitivas
- Los thumbnails deben cargarse de forma lazy en el frontend
- Implementar debouncing en los inputs de búsqueda

### Extensibilidad Futura
El sistema está diseñado para ser extensible:
- Nuevos placeholders pueden añadirse al quick_actions_service
- Nuevos operadores de filtro pueden implementarse
- El sistema de quick actions podría evolucionar a scripts Python para casos más complejos
