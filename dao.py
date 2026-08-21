import oracledb
from db_config import get_connection

def verify_login(username, password):
    """Returns (user_id, full_name, role) if valid, else None."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """SELECT user_id, full_name, role FROM app_users
               WHERE username = :u AND password = :p""",
            u=username, p=password,
        )
        row = cur.fetchone()
        return row
    finally:
        conn.close()

def get_waste_types():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT waste_id, waste_name, category, hazard_level FROM waste_types ORDER BY waste_id")
        return cur.fetchall()
    finally:
        conn.close()

def add_waste_type(name, category, hazard_level):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO waste_types (waste_name, category, hazard_level) VALUES (:1, :2, :3)",
            [name, category, hazard_level],
        )
        conn.commit()
    finally:
        conn.close()

def update_waste_type(waste_id, name, category, hazard_level):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """UPDATE waste_types SET waste_name=:1, category=:2, hazard_level=:3
               WHERE waste_id=:4""",
            [name, category, hazard_level, waste_id],
        )
        conn.commit()
    finally:
        conn.close()

def delete_waste_type(waste_id):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM waste_types WHERE waste_id=:1", [waste_id])
        conn.commit()
    finally:
        conn.close()

def get_vehicles():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT vehicle_id, vehicle_no, driver_name, capacity_kg, status FROM vehicles ORDER BY vehicle_id")
        return cur.fetchall()
    finally:
        conn.close()

def add_vehicle(vehicle_no, driver_name, capacity_kg, status):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO vehicles (vehicle_no, driver_name, capacity_kg, status) VALUES (:1,:2,:3,:4)",
            [vehicle_no, driver_name, capacity_kg, status],
        )
        conn.commit()
    finally:
        conn.close()

def update_vehicle(vehicle_id, vehicle_no, driver_name, capacity_kg, status):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """UPDATE vehicles SET vehicle_no=:1, driver_name=:2, capacity_kg=:3, status=:4
               WHERE vehicle_id=:5""",
            [vehicle_no, driver_name, capacity_kg, status, vehicle_id],
        )
        conn.commit()
    finally:
        conn.close()

def delete_vehicle(vehicle_id):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM vehicles WHERE vehicle_id=:1", [vehicle_id])
        conn.commit()
    finally:
        conn.close()

def get_collection_records():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """SELECT c.record_id, w.waste_name, v.vehicle_no, c.location,
                      c.quantity_kg, c.collection_date, c.status, c.remarks
               FROM collection_records c
               JOIN waste_types w ON w.waste_id = c.waste_id
               LEFT JOIN vehicles v ON v.vehicle_id = c.vehicle_id
               ORDER BY c.record_id DESC"""
        )
        return cur.fetchall()
    finally:
        conn.close()

def add_collection_record(waste_id, vehicle_id, location, quantity_kg, status, remarks):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO collection_records
               (waste_id, vehicle_id, location, quantity_kg, status, remarks)
               VALUES (:1,:2,:3,:4,:5,:6)""",
            [waste_id, vehicle_id, location, quantity_kg, status, remarks],
        )
        conn.commit()
    finally:
        conn.close()

def update_collection_status(record_id, status):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE collection_records SET status=:1 WHERE record_id=:2", [status, record_id])
        conn.commit()
    finally:
        conn.close()

def delete_collection_record(record_id):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM disposal_records WHERE record_id=:1", [record_id])
        cur.execute("DELETE FROM collection_records WHERE record_id=:1", [record_id])
        conn.commit()
    finally:
        conn.close()

def get_disposal_records():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """SELECT d.disposal_id, d.record_id, w.waste_name, d.disposal_method,
                      d.disposal_site, d.disposal_date
               FROM disposal_records d
               JOIN collection_records c ON c.record_id = d.record_id
               JOIN waste_types w ON w.waste_id = c.waste_id
               ORDER BY d.disposal_id DESC"""
        )
        return cur.fetchall()
    finally:
        conn.close()

def add_disposal_record(record_id, method, site):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO disposal_records (record_id, disposal_method, disposal_site) VALUES (:1,:2,:3)",
            [record_id, method, site],
        )
        cur.execute("UPDATE collection_records SET status='DISPOSED' WHERE record_id=:1", [record_id])
        conn.commit()
    finally:
        conn.close()

def get_summary_stats():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*), NVL(SUM(quantity_kg),0) FROM collection_records")
        total_records, total_qty = cur.fetchone()

        cur.execute("SELECT COUNT(*) FROM collection_records WHERE status='DISPOSED'")
        disposed = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM vehicles WHERE status='ACTIVE'")
        active_vehicles = cur.fetchone()[0]

        cur.execute(
            """SELECT w.category, NVL(SUM(c.quantity_kg),0)
               FROM waste_types w
               LEFT JOIN collection_records c ON c.waste_id = w.waste_id
               GROUP BY w.category
               ORDER BY w.category"""
        )
        by_category = cur.fetchall()

        return {
            "total_records": total_records,
            "total_qty": total_qty,
            "disposed": disposed,
            "active_vehicles": active_vehicles,
            "by_category": by_category,
        }
    finally:
        conn.close()
