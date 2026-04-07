```markdown
# WILLBERG TRANSPORT – Fleet Management System (FMS)
## Technical Markdown (PyQt6 + SQLite) – MVP + Enterprise-Ready Foundation

> This document describes how to build the WILLBERG TRANSPORT Fleet Management System MVP as a **desktop application** using **PyQt6** for UI and **SQLite** for storage, with an architecture that can later migrate to PostgreSQL + APIs without rewriting everything.

---

## 1) Overview

### What the system tracks (MVP)
- Vehicles (fleet register, status, odometer)
- Tyres (individual tyre lifecycle + fitment history)
- Fuel (transactions, consumption, anomaly flags)
- Maintenance (service schedules, work orders, downtime)
- Compliance (insurance/permits/driver documents, expiry alerts)
- Dashboard (KPIs, trends, alerts)
- Map (MVP: view GPS points if available; optional external integration)

### MVP success criteria
- Fleet health dashboard works end-to-end
- Notifications for insurance/service/tyre thresholds work
- Tyre lifecycle is auditable (fitment history)
- Fuel consumption + anomaly queue works
- Reports export to CSV/PDF (CSV MVP, PDF optional)

---

## 2) Tech Stack

### UI
- **PyQt6** (Qt Widgets)
- Charts: **pyqtgraph** (recommended) or QtCharts (optional)

### Storage
- **SQLite** (file-based)
- Use **WAL mode** for concurrency: `PRAGMA journal_mode=WAL;`
- Use foreign keys: `PRAGMA foreign_keys=ON;`

### Optional add-ons
- Mapping:
  - MVP: open web map in embedded `QWebEngineView` (Leaflet/Mapbox/Google Maps)
  - or show static map tiles (more complex)
- Background tasks:
  - `QTimer` for periodic expiry checks
  - `QThreadPool` for non-blocking DB/report work

---

## 3) Architecture

### Recommended structure (clean + scalable)
- **UI layer**: widgets, dialogs, pages (PyQt6)
- **Service layer**: business logic (alerts, calculations, reporting)
- **Repository layer**: database access (SQL only, no UI)
- **Models**: typed dataclasses (optional but clean)
- **Scheduler**: runs expiry/service checks and emits UI signals

**Key principle**: UI never writes SQL directly.

---

## 4) Project Structure

```

willberg_fms/
app.py
requirements.txt
README.md
assets/
icons/
qss/
data/
willberg_fms.db
fms/
core/
db.py
migrations.py
settings.py
audit.py
scheduler.py
utils.py
models/
vehicle.py
tyre.py
fuel.py
maintenance.py
compliance.py
user.py
repos/
vehicle_repo.py
tyre_repo.py
fuel_repo.py
maintenance_repo.py
compliance_repo.py
user_repo.py
report_repo.py
services/
dashboard_service.py
notifications_service.py
fuel_service.py
tyre_service.py
maintenance_service.py
compliance_service.py
export_service.py
telemetry_service.py
ui/
main_window.py
navigation.py
pages/
dashboard_page.py
vehicles_page.py
vehicle_detail_page.py
tyres_page.py
tyre_detail_page.py
fuel_page.py
maintenance_page.py
compliance_page.py
map_page.py
reports_page.py
settings_page.py
dialogs/
vehicle_form.py
tyre_form.py
fuel_form.py
work_order_form.py
document_form.py
login_dialog.py

````

---

## 5) Database Schema (SQLite)

> Use migrations (create tables if not exist). Keep schema normalized for auditability.

### 5.1 Core tables

#### depots
- id (PK)
- name
- location_text

#### users
- id (PK)
- username (unique)
- password_hash
- full_name
- role (admin, fleet_manager, maintenance, fuel_controller, compliance, executive)
- depot_id (FK nullable)
- is_active
- created_at

#### vehicles
- id (PK)
- plate_number (unique)
- vin (unique nullable)
- make, model, year
- depot_id (FK)
- status (active, in_service, out_of_service, retired)
- odometer_km (current best-known)
- odometer_updated_at
- notes
- created_at

#### drivers (optional MVP, but recommended)
- id (PK)
- full_name
- phone
- license_number
- license_expiry_date
- depot_id (FK)
- is_active
- created_at

### 5.2 Tyres

#### tyres
- id (PK)
- tyre_code (unique)  (QR/barcode)
- brand
- size
- serial_number
- purchase_date
- purchase_cost
- vendor
- expected_life_km
- status (in_store, fitted, removed, scrapped, retread)
- notes
- created_at

#### tyre_fitments
- id (PK)
- tyre_id (FK tyres)
- vehicle_id (FK vehicles)
- axle_position (e.g., FL, FR, RL1, RR1, RL2, RR2)
- fitted_at
- fitted_odometer_km
- removed_at (nullable)
- removed_odometer_km (nullable)
- removal_reason (wear, puncture, swap, retread, scrap)
- created_by_user_id (FK users)

#### tyre_inspections
- id (PK)
- tyre_id (FK)
- inspection_date
- tread_depth_mm
- pressure_psi (nullable)
- condition (ok, warning, critical)
- notes
- created_by_user_id (FK users)

### 5.3 Fuel

#### fuel_transactions
- id (PK)
- vehicle_id (FK)
- driver_id (FK nullable)
- transaction_datetime
- liters
- amount
- vendor
- location_text
- odometer_km
- receipt_path (nullable)
- created_by_user_id (FK users)

#### fuel_anomalies
- id (PK)
- fuel_transaction_id (FK)
- anomaly_type (spike, geo_outside, frequent_small, missing_odometer, other)
- severity (low, medium, high)
- status (open, reviewed, dismissed)
- notes
- created_at
- reviewed_by_user_id (FK nullable)

### 5.4 Maintenance

#### service_plans
- id (PK)
- vehicle_id (FK)
- plan_name (e.g., “10,000km service”)
- interval_km (nullable)
- interval_days (nullable)
- last_service_date (nullable)
- last_service_odometer_km (nullable)
- next_due_date (nullable)
- next_due_odometer_km (nullable)
- is_active
- created_at

#### work_orders
- id (PK)
- vehicle_id (FK)
- opened_at
- closed_at (nullable)
- status (open, in_progress, waiting_parts, done, cancelled)
- category (preventive, corrective)
- description
- odometer_km
- downtime_start (nullable)
- downtime_end (nullable)
- created_by_user_id (FK users)
- assigned_to_user_id (FK users nullable)

#### work_order_parts
- id (PK)
- work_order_id (FK)
- part_name
- quantity
- unit_cost

#### work_order_labor
- id (PK)
- work_order_id (FK)
- labor_desc
- hours
- hourly_rate

### 5.5 Compliance & Documents

#### documents
- id (PK)
- owner_type (vehicle, driver, company)
- owner_id (int)  (vehicle_id or driver_id; for company use 0)
- doc_type (insurance, roadworthy, permit, license, other)
- reference_number
- issue_date
- expiry_date
- file_path (nullable)
- status (valid, expiring, expired)
- notes
- created_at
- created_by_user_id (FK users)

### 5.6 Notifications

#### notification_rules
- id (PK)
- rule_type (document_expiry, service_due, tyre_threshold)
- days_before (int) (e.g., 60, 30, 14, 7, 1)
- severity (info, warning, critical)
- is_active

#### notifications
- id (PK)
- entity_type (document, service_plan, tyre)
- entity_id
- title
- message
- severity (info, warning, critical)
- status (new, acknowledged, resolved)
- created_at
- due_at (nullable)
- acknowledged_at (nullable)
- acknowledged_by_user_id (FK users nullable)

### 5.7 Telemetry (Map / Location)

#### telemetry_points
- id (PK)
- vehicle_id (FK)
- recorded_at
- latitude
- longitude
- speed_kph (nullable)
- heading (nullable)
- source (gps_device, mobile_app, import)
- raw_json (nullable)

### 5.8 Auditing (enterprise foundation)

#### audit_log
- id (PK)
- user_id (FK users)
- action (create/update/delete/login/export)
- entity_type
- entity_id
- details_json
- created_at

---

## 6) Core UI Screens (PyQt6)

### 6.1 Main Window
- Left navigation (QListWidget / custom sidebar)
- Central stacked pages (QStackedWidget)
- Top bar: depot filter, search, notifications bell, user menu

Pages:
1. Dashboard
2. Vehicles
3. Tyres
4. Fuel
5. Maintenance
6. Compliance
7. Map
8. Reports
9. Settings (admin)

### 6.2 Dashboard Page (advanced MVP)
Widgets:
- KPI cards:
  - Fleet availability
  - Fuel spend MTD
  - Overdue services
  - Expiring insurance (30 days)
  - Critical tyre alerts
- Charts:
  - Fuel cost trend (last 30/90 days)
  - Work orders trend
  - Top vehicles by fuel consumption
- Alerts panel:
  - sortable list of notifications (new/critical first)

### 6.3 Vehicles
- Table (QTableView + model):
  - plate, status, depot, last odometer, service due, insurance expiry
- Actions:
  - add/edit vehicle
  - view details
  - attach documents
  - log odometer

### 6.4 Tyres
- Table:
  - tyre_code, status, current vehicle, position, life used %, tread last
- Tyre detail:
  - fitment history timeline
  - inspections log
  - cost/km computed
- Actions:
  - add tyre
  - fit tyre to vehicle (creates tyre_fitments row)
  - remove tyre (closes fitment row)

### 6.5 Fuel
- Table:
  - date, vehicle, liters, amount, odometer, vendor
- Consumption panel:
  - avg L/100km by vehicle (computed)
- Anomaly queue:
  - open anomalies list
  - review + dismiss

### 6.6 Maintenance
- Service plans list (due/overdue)
- Work order board (optional Kanban; MVP can be table + status filter)
- Work order detail:
  - parts + labor
  - downtime
  - close work order

### 6.7 Compliance
- Document list with color-coded expiry:
  - Valid / Expiring / Expired
- Upload + categorize doc
- Expiry calendar view (optional)

### 6.8 Map (MVP)
- If telemetry exists:
  - show last known point per vehicle
  - click vehicle → details (time, speed, address optional)
- Trip playback:
  - pick vehicle + date range → draw polyline (if using web map)

Implementation options:
- **QWebEngineView** embedding a local HTML file with Leaflet and JS bridge
- Or open external browser link (fastest MVP)

---

## 7) Business Logic (Services)

### 7.1 Fuel consumption & anomaly rules (MVP)
- Compute consumption:
  - Get last 2 fuel transactions for a vehicle with odometer values
  - distance = odometer2 - odometer1 (must be > 0)
  - consumption = liters2 / distance (or L/100km)
- Flag anomalies:
  - distance <= 0 → missing/invalid odometer anomaly
  - consumption > vehicle_baseline * 1.35 → spike anomaly (baseline can be config or rolling average)
  - more than N refuels in 24h → frequent_small anomaly

### 7.2 Service due calculation
For each active service plan:
- If interval_km set:
  - due if current_odometer >= next_due_odometer_km
- If interval_days set:
  - due if today >= next_due_date
- Create notification at thresholds (e.g., 14/7/1 days or 500km/200km/overdue)

### 7.3 Document expiry alerts
- For each document with expiry_date:
  - if days_to_expiry in {60, 30, 14, 7, 1} → create notification
  - if expired → critical notification

### 7.4 Tyre threshold alerts
- Low tread: tread_depth_mm <= configured threshold
- Overlife: life_used_km >= expected_life_km
- Repeated puncture: > X removals for puncture within Y days (optional)

---

## 8) PyQt6 Implementation Notes

### 8.1 Database connection (single point)
- Use `sqlite3` with row factory for dict-like rows
- Keep DB access in repositories
- Use transactions for multi-step operations (e.g., tyre fitment)

### 8.2 Model-view tables
- Use `QAbstractTableModel` for tables
- Filtering:
  - `QSortFilterProxyModel` for search and depot filter

### 8.3 Non-blocking operations
- Use `QRunnable + QThreadPool` for exports and heavy reporting
- UI updates via signals

### 8.4 Notifications Scheduler
- Use `QTimer` every 10–30 minutes:
  - run expiry/service checks
  - insert new notifications (deduplicate)
  - emit signal to refresh dashboard badge

---

## 9) Minimal Starter Code Snippets

### 9.1 `core/db.py`
```python
import sqlite3
from pathlib import Path

DB_PATH = Path("data/willberg_fms.db")

class Database:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_pragmas()

    def _init_pragmas(self):
        cur = self.conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON;")
        cur.execute("PRAGMA journal_mode=WAL;")
        cur.execute("PRAGMA synchronous=NORMAL;")
        self.conn.commit()

    def execute(self, sql: str, params: tuple = ()):
        cur = self.conn.cursor()
        cur.execute(sql, params)
        self.conn.commit()
        return cur

    def query(self, sql: str, params: tuple = ()):
        cur = self.conn.cursor()
        cur.execute(sql, params)
        return cur.fetchall()

    def close(self):
        self.conn.close()
````

### 9.2 Example repository (`repos/vehicle_repo.py`)

```python
from fms.core.db import Database

class VehicleRepo:
    def __init__(self, db: Database):
        self.db = db

    def list(self):
        return self.db.query("""
            SELECT v.*, d.name AS depot_name
            FROM vehicles v
            LEFT JOIN depots d ON d.id = v.depot_id
            ORDER BY v.plate_number
        """)

    def create(self, plate, make, model, year, depot_id, status="active"):
        self.db.execute("""
            INSERT INTO vehicles (plate_number, make, model, year, depot_id, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
        """, (plate, make, model, year, depot_id, status))
```

### 9.3 Notifications scheduler (`core/scheduler.py`)

```python
from PyQt6.QtCore import QObject, QTimer, pyqtSignal
from datetime import date

class Scheduler(QObject):
    notifications_updated = pyqtSignal()

    def __init__(self, notifications_service, interval_ms=15*60*1000):
        super().__init__()
        self.svc = notifications_service
        self.timer = QTimer(self)
        self.timer.setInterval(interval_ms)
        self.timer.timeout.connect(self.run_checks)

    def start(self):
        self.run_checks()
        self.timer.start()

    def run_checks(self):
        self.svc.run_document_expiry_checks(today=date.today())
        self.svc.run_service_due_checks(today=date.today())
        self.svc.run_tyre_threshold_checks()
        self.notifications_updated.emit()
```

---

## 10) MVP Deliverables Checklist

### Functional

* [ ] Login + roles (RBAC)
* [ ] Vehicles CRUD + odometer logs
* [ ] Tyres CRUD + fitment + inspections + alerts
* [ ] Fuel logging + consumption + anomaly queue
* [ ] Service plans + work orders + alerts
* [ ] Document upload + expiry notifications
* [ ] Dashboard with KPIs + charts + alerts list
* [ ] Map page (telemetry viewer or embedded web map)
* [ ] Reports export (CSV MVP)

### Quality & Enterprise foundations

* [ ] Audit log on critical actions
* [ ] Backups (copy DB + attachments)
* [ ] Configurable thresholds (tread, expiry intervals, anomaly rules)
* [ ] Data validation + mandatory fields for compliance items

---

## 11) Next Steps (Recommended)

1. Generate **SQLite migration script** (all CREATE TABLE statements + indexes)
2. Build **MainWindow + Navigation + QStackedWidget pages**
3. Implement repositories and core services
4. Implement scheduler + notifications center
5. Add charts + reporting exports
6. Add map integration (telemetry import + web map embed)

---

## Appendix: Indexes (Performance)

Add indexes for:

* vehicles(plate_number), vehicles(depot_id), vehicles(status)
* tyre_fitments(tyre_id), tyre_fitments(vehicle_id), tyre_fitments(removed_at)
* fuel_transactions(vehicle_id, transaction_datetime)
* documents(owner_type, owner_id), documents(expiry_date)
* notifications(status, severity, created_at)
* telemetry_points(vehicle_id, recorded_at)

---

**End of document**

```

If you want, I can also generate the **complete SQLite migration file** (`migrations.py` or `schema.sql`) and a **starter PyQt6 app skeleton** (`MainWindow`, navigation, and a working Dashboard page) so you can run it immediately.
```
