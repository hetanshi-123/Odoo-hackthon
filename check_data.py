import sqlite3
conn = sqlite3.connect("fleet_management.db")
cursor = conn.cursor()
cursor.execute("SELECT * FROM vehicles;")
print("Vehicles data:", cursor.fetchall())
conn.close()
