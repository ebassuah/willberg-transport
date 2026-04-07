from fms.core.db import Database


SCHEMA = """
CREATE TABLE IF NOT EXISTS depots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    location_text TEXT
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name TEXT,
    role TEXT NOT NULL,
    depot_id INTEGER,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (depot_id) REFERENCES depots(id)
);

CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate_number TEXT UNIQUE NOT NULL,
    vin TEXT UNIQUE,
    make TEXT,
    model TEXT,
    year INTEGER,
    depot_id INTEGER,
    status TEXT NOT NULL DEFAULT 'active',
    odometer_km REAL,
    odometer_updated_at TEXT,
    tank_capacity_liters REAL,
    expected_km_per_liter REAL,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (depot_id) REFERENCES depots(id)
);

CREATE TABLE IF NOT EXISTS drivers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    phone TEXT,
    license_number TEXT,
    license_expiry_date TEXT,
    vehicle_id INTEGER,
    depot_id INTEGER,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (depot_id) REFERENCES depots(id),
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id)
);

CREATE TABLE IF NOT EXISTS truck_movements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    movement_date TEXT NOT NULL,
    vehicle_id INTEGER NOT NULL,
    driver_id INTEGER,
    origin TEXT,
    destination TEXT,
    odometer_km REAL,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id),
    FOREIGN KEY (driver_id) REFERENCES drivers(id)
);

CREATE TABLE IF NOT EXISTS expenditures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    expense_date TEXT NOT NULL,
    amount REAL NOT NULL,
    vendor TEXT,
    notes TEXT,
    vehicle_id INTEGER,
    category TEXT,
    fault_type TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id)
);

CREATE TABLE IF NOT EXISTS tyres (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tyre_code TEXT UNIQUE NOT NULL,
    brand TEXT,
    size TEXT,
    serial_number TEXT,
    purchase_date TEXT,
    purchase_cost REAL,
    vendor TEXT,
    expected_life_km REAL,
    status TEXT NOT NULL DEFAULT 'in_store',
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS tyre_fitments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tyre_id INTEGER NOT NULL,
    vehicle_id INTEGER NOT NULL,
    axle_position TEXT NOT NULL,
    fitted_at TEXT NOT NULL DEFAULT (datetime('now')),
    fitted_odometer_km REAL,
    removed_at TEXT,
    removed_odometer_km REAL,
    removal_reason TEXT,
    created_by_user_id INTEGER,
    FOREIGN KEY (tyre_id) REFERENCES tyres(id),
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id),
    FOREIGN KEY (created_by_user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS tyre_inspections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tyre_id INTEGER NOT NULL,
    inspection_date TEXT NOT NULL DEFAULT (date('now')),
    tread_depth_mm REAL NOT NULL,
    pressure_psi REAL,
    condition TEXT NOT NULL DEFAULT 'ok',
    notes TEXT,
    created_by_user_id INTEGER,
    FOREIGN KEY (tyre_id) REFERENCES tyres(id),
    FOREIGN KEY (created_by_user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS fuel_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id INTEGER NOT NULL,
    driver_id INTEGER,
    transaction_datetime TEXT NOT NULL,
    liters REAL NOT NULL,
    amount REAL NOT NULL,
    vendor TEXT,
    location_text TEXT,
    odometer_km REAL,
    receipt_path TEXT,
    created_by_user_id INTEGER,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id),
    FOREIGN KEY (created_by_user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS fuel_thefts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_date TEXT NOT NULL,
    fuel_transaction_id INTEGER,
    vehicle_id INTEGER,
    driver_id INTEGER,
    liters REAL,
    amount REAL,
    distance_km REAL,
    expected_liters REAL,
    location_text TEXT,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    created_by_user_id INTEGER,
    FOREIGN KEY (fuel_transaction_id) REFERENCES fuel_transactions(id),
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id),
    FOREIGN KEY (driver_id) REFERENCES drivers(id),
    FOREIGN KEY (created_by_user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS service_plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id INTEGER NOT NULL,
    plan_name TEXT NOT NULL,
    interval_km REAL,
    interval_days INTEGER,
    last_service_date TEXT,
    last_service_odometer_km REAL,
    next_due_date TEXT,
    next_due_odometer_km REAL,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id)
);

CREATE TABLE IF NOT EXISTS work_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id INTEGER NOT NULL,
    opened_at TEXT NOT NULL DEFAULT (datetime('now')),
    closed_at TEXT,
    status TEXT NOT NULL DEFAULT 'open',
    category TEXT NOT NULL DEFAULT 'preventive',
    description TEXT,
    odometer_km REAL,
    downtime_start TEXT,
    downtime_end TEXT,
    created_by_user_id INTEGER,
    assigned_to_user_id INTEGER,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id),
    FOREIGN KEY (created_by_user_id) REFERENCES users(id),
    FOREIGN KEY (assigned_to_user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_type TEXT NOT NULL,
    owner_id INTEGER NOT NULL,
    doc_type TEXT NOT NULL,
    reference_number TEXT,
    issue_date TEXT,
    expiry_date TEXT,
    file_path TEXT,
    status TEXT NOT NULL DEFAULT 'valid',
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    created_by_user_id INTEGER,
    FOREIGN KEY (created_by_user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT NOT NULL,
    entity_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    severity TEXT NOT NULL DEFAULT 'info',
    status TEXT NOT NULL DEFAULT 'new',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    due_at TEXT,
    acknowledged_at TEXT,
    acknowledged_by_user_id INTEGER,
    FOREIGN KEY (acknowledged_by_user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT NOT NULL,
    entity_type TEXT,
    entity_id INTEGER,
    details_json TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX IF NOT EXISTS idx_vehicles_plate ON vehicles(plate_number);
CREATE INDEX IF NOT EXISTS idx_vehicles_status ON vehicles(status);
CREATE INDEX IF NOT EXISTS idx_drivers_license_expiry ON drivers(license_expiry_date);
CREATE INDEX IF NOT EXISTS idx_truck_movements_vehicle ON truck_movements(vehicle_id, movement_date);
CREATE INDEX IF NOT EXISTS idx_expenditures_date ON expenditures(expense_date);
CREATE INDEX IF NOT EXISTS idx_tyre_fitments_vehicle ON tyre_fitments(vehicle_id);
CREATE INDEX IF NOT EXISTS idx_tyre_inspections_tyre ON tyre_inspections(tyre_id, inspection_date);
CREATE INDEX IF NOT EXISTS idx_fuel_vehicle_date ON fuel_transactions(vehicle_id, transaction_datetime);
CREATE INDEX IF NOT EXISTS idx_fuel_thefts_date ON fuel_thefts(incident_date);
CREATE INDEX IF NOT EXISTS idx_documents_expiry ON documents(expiry_date);
CREATE INDEX IF NOT EXISTS idx_notifications_status ON notifications(status, severity, created_at);
"""


def migrate(db: Database) -> None:
    statements = [s.strip() for s in SCHEMA.split(";") if s.strip()]
    for stmt in statements:
        db.execute(stmt)

    _ensure_driver_vehicle_column(db)
    _ensure_vehicle_fuel_columns(db)
    _ensure_fuel_theft_tx_column(db)
    _ensure_fuel_theft_calc_columns(db)
    _seed_defaults(db)


def _seed_defaults(db: Database) -> None:
    depots = db.query("SELECT id FROM depots LIMIT 1")
    if not depots:
        db.execute("INSERT INTO depots (name, location_text) VALUES (?, ?)", ("Main Depot", "HQ"))
        depots = db.query("SELECT id FROM depots LIMIT 1")
    depot_id = depots[0]["id"] if depots else None

    users = db.query("SELECT id FROM users LIMIT 1")
    if not users:
        db.execute(
            """
            INSERT INTO users (username, password_hash, full_name, role, depot_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("admin", "admin", "System Admin", "admin", depot_id),
        )


def _ensure_driver_vehicle_column(db: Database) -> None:
    try:
        db.execute("ALTER TABLE drivers ADD COLUMN vehicle_id INTEGER")
    except Exception:
        pass
    try:
        db.execute("CREATE INDEX IF NOT EXISTS idx_drivers_vehicle ON drivers(vehicle_id)")
    except Exception:
        pass


def _ensure_vehicle_fuel_columns(db: Database) -> None:
    try:
        db.execute("ALTER TABLE vehicles ADD COLUMN tank_capacity_liters REAL")
    except Exception:
        pass
    try:
        db.execute("ALTER TABLE vehicles ADD COLUMN expected_km_per_liter REAL")
    except Exception:
        pass


def _ensure_fuel_theft_tx_column(db: Database) -> None:
    try:
        db.execute("ALTER TABLE fuel_thefts ADD COLUMN fuel_transaction_id INTEGER")
    except Exception:
        pass
    try:
        db.execute("CREATE INDEX IF NOT EXISTS idx_fuel_thefts_tx ON fuel_thefts(fuel_transaction_id)")
    except Exception:
        pass


def _ensure_fuel_theft_calc_columns(db: Database) -> None:
    try:
        db.execute("ALTER TABLE fuel_thefts ADD COLUMN distance_km REAL")
    except Exception:
        pass
    try:
        db.execute("ALTER TABLE fuel_thefts ADD COLUMN expected_liters REAL")
    except Exception:
        pass
