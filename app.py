from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime

app = Flask(__name__)

def conectar_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


# 🔹 INVENTARIO
@app.route("/")
def index():
    
    if "usuario" not in session:
        return redirect("/login")

    conn = conectar_db()
    buscar = request.args.get("buscar")

    if buscar:
        tintes = conn.execute("""
        SELECT * FROM tintes
        WHERE codigo LIKE ? OR marca LIKE ? OR color LIKE ?
        """,("%"+buscar+"%","%"+buscar+"%","%"+buscar+"%")).fetchall()
    else:
        tintes = conn.execute("SELECT * FROM tintes").fetchall()

    conn.close()
    return render_template("index.html", tintes=tintes)


# 🔹 AGREGAR
@app.route("/agregar", methods=["GET","POST"])
def agregar():

    if request.method == "POST":
        codigo = request.form["codigo"]
        marca = request.form["marca"]
        color = request.form["color"]
        cantidad = int(request.form["cantidad"])
        stock = int(request.form["stock"])

        conn = conectar_db()

        conn.execute("""
        INSERT INTO tintes (codigo,marca,color,cantidad,stock_minimo)
        VALUES (?,?,?,?,?)
        """,(codigo,marca,color,cantidad,stock))

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("agregar.html")


# 🔹 EDITAR
@app.route("/editar/<int:id>", methods=["GET","POST"])
def editar(id):

    conn = conectar_db()

    if request.method == "POST":
        codigo = request.form["codigo"]
        marca = request.form["marca"]
        color = request.form["color"]
        cantidad = request.form["cantidad"]
        stock = request.form["stock"]

        conn.execute("""
        UPDATE tintes
        SET codigo=?, marca=?, color=?, cantidad=?, stock_minimo=?
        WHERE id=?
        """,(codigo,marca,color,cantidad,stock,id))

        conn.commit()
        conn.close()

        return redirect("/")

    tinte = conn.execute("SELECT * FROM tintes WHERE id=?", (id,)).fetchone()
    conn.close()

    return render_template("editar.html", tinte=tinte)


# 🔹 ELIMINAR
@app.route("/eliminar/<int:id>")
def eliminar(id):

    conn = conectar_db()
    conn.execute("DELETE FROM tintes WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/")


# 🔹 CONSUMIR
@app.route("/consumir/<int:id>")
def consumir(id):

    conn = conectar_db()

    tinte = conn.execute(
        "SELECT * FROM tintes WHERE id=?",(id,)
    ).fetchone()

    nueva = tinte["cantidad"] - 1

    if nueva < 0:
        nueva = 0

    conn.execute("""
    UPDATE tintes SET cantidad=? WHERE id=?
    """,(nueva,id))

    conn.execute("""
    INSERT INTO historial (codigo,fecha,cantidad)
    VALUES (?,?,?)
    """,(tinte["codigo"],datetime.now(),1))

    conn.commit()
    conn.close()

    return redirect("/")


# 🔹 HISTORIAL
@app.route("/historial")
def historial():

    conn = conectar_db()
    datos = conn.execute("SELECT * FROM historial ORDER BY fecha DESC").fetchall()
    conn.close()

    return render_template("historial.html", datos=datos)


# 🌐 IMPORTANTE PARA RED
if __name__ == "__main__":
    app.run(debug=True)

app.secret_key = "1234a"

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        usuario = request.form["usuario"]
        password = request.form["password"]

        conn = conectar_db()

        user = conn.execute("""
        SELECT * FROM usuarios
        WHERE usuario=? AND password=?
        """,(usuario,password)).fetchone()

        conn.close()

        if user:
            session["usuario"] = usuario
            return redirect("/")
        else:
            return "Credenciales incorrectas"

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")