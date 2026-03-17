import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE tintes(
id INTEGER PRIMARY KEY AUTOINCREMENT,
codigo TEXT UNIQUE,
marca TEXT,
color TEXT,
cantidad INTEGER,
stock_minimo INTEGER
)
""")

cursor.execute("""
CREATE TABLE historial(
id INTEGER PRIMARY KEY AUTOINCREMENT,
codigo TEXT,
fecha TEXT,
cantidad INTEGER
)
""")

cursor.execute("""
CREATE TABLE usuarios(
id INTEGER PRIMARY KEY AUTOINCREMENT,
usuario TEXT UNIQUE,
password TEXT
)
""")

# Usuario inicial
cursor.execute("""
INSERT INTO usuarios (usuario,password)
VALUES ('admin','1234')
""")


conn.commit()
conn.close()

print("Base de datos creada correctamente")