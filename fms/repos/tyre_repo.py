from fms.core.db import Database


class TyreRepo:
    def __init__(self, db: Database):
        self.db = db

    def list(self):
        return self.db.query(
            """
            SELECT t.*, v.plate_number AS current_vehicle, tf.axle_position AS current_position
            FROM tyres t
            LEFT JOIN tyre_fitments tf ON tf.tyre_id = t.id AND tf.removed_at IS NULL
            LEFT JOIN vehicles v ON v.id = tf.vehicle_id
            ORDER BY t.tyre_code
            """
        )

    def create(self, tyre_code, brand, size, serial_number, purchase_date, purchase_cost, vendor, expected_life_km, status, notes):
        self.db.execute(
            """
            INSERT INTO tyres (
                tyre_code, brand, size, serial_number, purchase_date, purchase_cost,
                vendor, expected_life_km, status, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                tyre_code,
                brand,
                size,
                serial_number,
                purchase_date,
                purchase_cost,
                vendor,
                expected_life_km,
                status,
                notes,
            ),
        )

    def update(self, tyre_id, tyre_code, brand, size, serial_number, purchase_date, purchase_cost, vendor, expected_life_km, status, notes):
        self.db.execute(
            """
            UPDATE tyres
            SET tyre_code = ?, brand = ?, size = ?, serial_number = ?, purchase_date = ?, purchase_cost = ?,
                vendor = ?, expected_life_km = ?, status = ?, notes = ?
            WHERE id = ?
            """,
            (
                tyre_code,
                brand,
                size,
                serial_number,
                purchase_date,
                purchase_cost,
                vendor,
                expected_life_km,
                status,
                notes,
                tyre_id,
            ),
        )

    def fit(self, tyre_id, vehicle_id, axle_position, fitted_odometer_km, created_by_user_id):
        self.db.execute(
            """
            INSERT INTO tyre_fitments (tyre_id, vehicle_id, axle_position, fitted_odometer_km, created_by_user_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            (tyre_id, vehicle_id, axle_position, fitted_odometer_km, created_by_user_id),
        )
        self.db.execute("UPDATE tyres SET status = 'fitted' WHERE id = ?", (tyre_id,))

    def remove(self, fitment_id, tyre_id, removed_odometer_km, removal_reason):
        self.db.execute(
            """
            UPDATE tyre_fitments
            SET removed_at = datetime('now'), removed_odometer_km = ?, removal_reason = ?
            WHERE id = ?
            """,
            (removed_odometer_km, removal_reason, fitment_id),
        )
        self.db.execute("UPDATE tyres SET status = 'removed' WHERE id = ?", (tyre_id,))

    def get_active_fitment(self, tyre_id):
        rows = self.db.query(
            """
            SELECT tf.*, v.plate_number
            FROM tyre_fitments tf
            JOIN vehicles v ON v.id = tf.vehicle_id
            WHERE tf.tyre_id = ? AND tf.removed_at IS NULL
            LIMIT 1
            """,
            (tyre_id,),
        )
        return rows[0] if rows else None

    def add_inspection(self, tyre_id, inspection_date, tread_depth_mm, pressure_psi, condition, notes, created_by_user_id):
        self.db.execute(
            """
            INSERT INTO tyre_inspections (
                tyre_id, inspection_date, tread_depth_mm, pressure_psi, condition, notes, created_by_user_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (tyre_id, inspection_date, tread_depth_mm, pressure_psi, condition, notes, created_by_user_id),
        )

    def list_inspections(self, tyre_id):
        return self.db.query(
            """
            SELECT * FROM tyre_inspections
            WHERE tyre_id = ?
            ORDER BY inspection_date DESC
            """,
            (tyre_id,),
        )

    def list_fitments(self, tyre_id):
        return self.db.query(
            """
            SELECT tf.*, v.plate_number
            FROM tyre_fitments tf
            JOIN vehicles v ON v.id = tf.vehicle_id
            WHERE tf.tyre_id = ?
            ORDER BY tf.fitted_at DESC
            """,
            (tyre_id,),
        )

    def delete(self, tyre_id):
        self.db.execute("DELETE FROM tyre_fitments WHERE tyre_id = ?", (tyre_id,))
        self.db.execute("DELETE FROM tyre_inspections WHERE tyre_id = ?", (tyre_id,))
        self.db.execute("DELETE FROM tyres WHERE id = ?", (tyre_id,))
