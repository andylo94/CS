import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# -------------------------------------
# FUNCIONES DE BASE DE DATOS
# -------------------------------------
def conectar_db():
    """Crea la conexión y las tablas si no existen."""
    conn = sqlite3.connect("localidades.db")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS pais (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT UNIQUE)")
    cursor.execute("CREATE TABLE IF NOT EXISTS departamento (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, pais_id INTEGER, FOREIGN KEY(pais_id) REFERENCES pais(id))")
    cursor.execute("CREATE TABLE IF NOT EXISTS ciudad (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, departamento_id INTEGER, FOREIGN KEY(departamento_id) REFERENCES departamento(id))")
    conn.commit()
    conn.close()

conectar_db()


# -------------------------------------
# CLASE PRINCIPAL
# -------------------------------------
class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Localidades")
        self.root.geometry("400x300")

        # Botones principales
        tk.Button(root, text="Gestionar Países", width=20, command=self.ventana_pais).place(x=120, y=50)
        tk.Button(root, text="Gestionar Departamentos", width=20, command=self.ventana_departamento).place(x=120, y=100)
        tk.Button(root, text="Gestionar Ciudades", width=20, command=self.ventana_ciudad).place(x=120, y=150)
        tk.Button(root, text="Ver Listado General", width=20, command=self.ventana_listado).place(x=120, y=200)

    # -------------------------------------
    # VENTANA DE PAÍS
    # -------------------------------------
    def ventana_pais(self):
        v = tk.Toplevel(self.root)
        v.title("Gestión de Países")
        v.geometry("500x350")

        tk.Label(v, text="Nombre del País:").place(x=50, y=30)
        nombre_entry = tk.Entry(v)
        nombre_entry.place(x=160, y=30)

        # Treeview para mostrar países
        tree = ttk.Treeview(v, columns=("ID", "Nombre"), show="headings", height=10)
        tree.heading("ID", text="ID")
        tree.heading("Nombre", text="Nombre")
        tree.place(x=50, y=80)

        def cargar_paises():
            tree.delete(*tree.get_children())
            conn = sqlite3.connect("localidades.db")
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM pais")
            for row in cursor.fetchall():
                tree.insert("", tk.END, values=row)
            conn.close()

        def agregar_pais():
            nombre = nombre_entry.get().strip()
            if not nombre:
                messagebox.showwarning("Error", "Debes ingresar un nombre")
                return
            try:
                conn = sqlite3.connect("localidades.db")
                cursor = conn.cursor()
                cursor.execute("INSERT INTO pais (nombre) VALUES (?)", (nombre,))
                conn.commit()
                conn.close()
                nombre_entry.delete(0, tk.END)
                cargar_paises()
            except sqlite3.IntegrityError:
                messagebox.showwarning("Error", "Ese país ya existe")

        def eliminar_pais():
            seleccionado = tree.selection()
            if not seleccionado:
                messagebox.showwarning("Error", "Selecciona un país")
                return
            item = tree.item(seleccionado)
            id_pais = item["values"][0]
            conn = sqlite3.connect("localidades.db")
            cursor = conn.cursor()
            cursor.execute("DELETE FROM pais WHERE id=?", (id_pais,))
            conn.commit()
            conn.close()
            cargar_paises()

        def editar_pais():
            seleccionado = tree.selection()
            if not seleccionado:
                messagebox.showwarning("Error", "Selecciona un país para editar")
                return
            item = tree.item(seleccionado)
            id_pais, nombre_actual = item["values"]

            nuevo_nombre = tk.simpledialog.askstring("Editar País", f"Nuevo nombre para '{nombre_actual}':")
            if nuevo_nombre:
                conn = sqlite3.connect("localidades.db")
                cursor = conn.cursor()
                cursor.execute("UPDATE pais SET nombre=? WHERE id=?", (nuevo_nombre, id_pais))
                conn.commit()
                conn.close()
                cargar_paises()

        tk.Button(v, text="Agregar", command=agregar_pais).place(x=130, y=315)
        tk.Button(v, text="Editar", command=editar_pais).place(x=230, y=315)
        tk.Button(v, text="Eliminar", command=eliminar_pais).place(x=330, y=315)

        cargar_paises()

    # -------------------------------------
    # VENTANA DE DEPARTAMENTO
    # -------------------------------------
    def ventana_departamento(self):
        v = tk.Toplevel(self.root)
        v.title("Gestión de Departamentos")
        v.geometry("500x400")

        tk.Label(v, text="Nombre del Departamento:").place(x=50, y=30)
        nombre_entry = tk.Entry(v)
        nombre_entry.place(x=220, y=30)

        tk.Label(v, text="País:").place(x=50, y=70)
        pais_combo = ttk.Combobox(v, state="readonly")
        pais_combo.place(x=220, y=70)

        def cargar_paises_combo():
            conn = sqlite3.connect("localidades.db")
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre FROM pais")
            paises = cursor.fetchall()
            pais_combo["values"] = [f"{p[0]} - {p[1]}" for p in paises]
            conn.close()

        tree = ttk.Treeview(v, columns=("ID", "Departamento", "Pais"), show="headings", height=10)
        tree.heading("ID", text="ID",  )
        tree.heading("Departamento", text="Departamento")
        tree.heading("Pais", text="País")

        tree.column("ID", width=50, anchor="center", stretch=False)           # Pequeña
        tree.column("Departamento", width=200, anchor="center")                    # Ancho medio
        tree.column("Pais", width=150, anchor="center")
        tree.place(x=50, y=120)

        def cargar_departamentos():
            tree.delete(*tree.get_children())
            conn = sqlite3.connect("localidades.db")
            cursor = conn.cursor()
            cursor.execute("""
                SELECT d.id, d.nombre, p.nombre 
                FROM departamento d 
                JOIN pais p ON d.pais_id = p.id
            """)
            for row in cursor.fetchall():
                tree.insert("", tk.END, values=row)
            conn.close()

        def agregar_departamento():
            nombre = nombre_entry.get().strip()
            pais_sel = pais_combo.get()
            if not nombre or not pais_sel:
                messagebox.showwarning("Error", "Completa todos los campos")
                return
            pais_id = int(pais_sel.split(" - ")[0])
            conn = sqlite3.connect("localidades.db")
            cursor = conn.cursor()
            cursor.execute("INSERT INTO departamento (nombre, pais_id) VALUES (?, ?)", (nombre, pais_id))
            conn.commit()
            conn.close()
            nombre_entry.delete(0, tk.END)
            cargar_departamentos()

        def eliminar_departamento():
            seleccionado = tree.selection()
            if not seleccionado:
                messagebox.showwarning("Error", "Selecciona un departamento")
                return
            item = tree.item(seleccionado)
            id_dep = item["values"][0]
            conn = sqlite3.connect("localidades.db")
            cursor = conn.cursor()
            cursor.execute("DELETE FROM departamento WHERE id=?", (id_dep,))
            conn.commit()
            conn.close()
            cargar_departamentos()

        def editar_departamento():
            seleccionado = tree.selection()
            if not seleccionado:
                messagebox.showwarning("Error", "Selecciona un departamento")
                return
            item = tree.item(seleccionado)
            id_dep, nombre_actual, pais_actual = item["values"]
            nuevo_nombre = tk.simpledialog.askstring("Editar Departamento", f"Nuevo nombre para '{nombre_actual}':")
            if nuevo_nombre:
                conn = sqlite3.connect("localidades.db")
                cursor = conn.cursor()
                cursor.execute("UPDATE departamento SET nombre=? WHERE id=?", (nuevo_nombre, id_dep))
                conn.commit()
                conn.close()
                cargar_departamentos()

        tk.Button(v, text="Agregar", command=agregar_departamento).place(x=100, y=360)
        tk.Button(v, text="Editar", command=editar_departamento).place(x=220, y=360)
        tk.Button(v, text="Eliminar", command=eliminar_departamento).place(x=340, y=360)

        cargar_paises_combo()
        cargar_departamentos()

    # -------------------------------------
    # VENTANA DE CIUDAD
    # -------------------------------------
    def ventana_ciudad(self):
        v = tk.Toplevel(self.root)
        v.title("Gestión de Ciudades")
        v.geometry("600x400")

        tk.Label(v, text="Nombre de la Ciudad:").place(x=50, y=30)
        nombre_entry = tk.Entry(v)
        nombre_entry.place(x=220, y=30)

        tk.Label(v, text="Departamento:").place(x=50, y=70)
        dep_combo = ttk.Combobox(v, state="readonly")
        dep_combo.place(x=220, y=70)

        def cargar_departamentos_combo():
            conn = sqlite3.connect("localidades.db")
            cursor = conn.cursor()
            cursor.execute("SELECT d.id, d.nombre, p.nombre FROM departamento d JOIN pais p ON d.pais_id = p.id")
            departamentos = cursor.fetchall()
            dep_combo["values"] = [f"{d[0]} - {d[1]} ({d[2]})" for d in departamentos]
            conn.close()

        tree = ttk.Treeview(v, columns=("ID", "Ciudad", "Departamento", "País"), show="headings", height=10)
        tree.heading("ID", text="ID")
        tree.heading("Ciudad", text="Ciudad")
        tree.heading("Departamento", text="Departamento")
        tree.heading("País", text="País")

        tree.column("ID", width=50, anchor="center")
        tree.column("Ciudad", width=150, anchor="center")
        tree.column("Departamento", width=150, anchor="center")
        tree.column("País", width=150, anchor="center")


        tree.place(x=50, y=120)

        def cargar_ciudades():
            tree.delete(*tree.get_children())
            conn = sqlite3.connect("localidades.db")
            cursor = conn.cursor()
            cursor.execute("""
                SELECT c.id, c.nombre, d.nombre, p.nombre
                FROM ciudad c
                JOIN departamento d ON c.departamento_id = d.id
                JOIN pais p ON d.pais_id = p.id
            """)
            for row in cursor.fetchall():
                tree.insert("", tk.END, values=row)
            conn.close()

        def agregar_ciudad():
            nombre = nombre_entry.get().strip()
            dep_sel = dep_combo.get()
            if not nombre or not dep_sel:
                messagebox.showwarning("Error", "Completa todos los campos")
                return
            dep_id = int(dep_sel.split(" - ")[0])
            conn = sqlite3.connect("localidades.db")
            cursor = conn.cursor()
            cursor.execute("INSERT INTO ciudad (nombre, departamento_id) VALUES (?, ?)", (nombre, dep_id))
            conn.commit()
            conn.close()
            nombre_entry.delete(0, tk.END)
            cargar_ciudades()

        def eliminar_ciudad():
            seleccionado = tree.selection()
            if not seleccionado:
                messagebox.showwarning("Error", "Selecciona una ciudad")
                return
            item = tree.item(seleccionado)
            id_ciu = item["values"][0]
            conn = sqlite3.connect("localidades.db")
            cursor = conn.cursor()
            cursor.execute("DELETE FROM ciudad WHERE id=?", (id_ciu,))
            conn.commit()
            conn.close()
            cargar_ciudades()

        def editar_ciudad():
            seleccionado = tree.selection()
            if not seleccionado:
                messagebox.showwarning("Error", "Selecciona una ciudad")
                return
            item = tree.item(seleccionado)
            id_ciu, nombre_actual, _, _ = item["values"]
            nuevo_nombre = tk.simpledialog.askstring("Editar Ciudad", f"Nuevo nombre para '{nombre_actual}':")
            if nuevo_nombre:
                conn = sqlite3.connect("localidades.db")
                cursor = conn.cursor()
                cursor.execute("UPDATE ciudad SET nombre=? WHERE id=?", (nuevo_nombre, id_ciu))
                conn.commit()
                conn.close()
                cargar_ciudades()

        tk.Button(v, text="Agregar", command=agregar_ciudad).place(x=130, y=360)
        tk.Button(v, text="Editar", command=editar_ciudad).place(x=280, y=360)
        tk.Button(v, text="Eliminar", command=eliminar_ciudad).place(x=400, y=360)

        cargar_departamentos_combo()
        cargar_ciudades()

    # -------------------------------------
    # LISTADO GENERAL
    # -------------------------------------
    def ventana_listado(self):
        v = tk.Toplevel(self.root)
        v.title("Listado General de Ciudades")
        v.geometry("700x400")

        tree = ttk.Treeview(v, columns=("Ciudad", "Departamento", "País"), show="headings", height=15)
        tree.heading("Ciudad", text="Ciudad")
        tree.heading("Departamento", text="Departamento")
        tree.heading("País", text="País")

        tree.column("Ciudad", width=150, anchor="center")
        tree.column("Departamento", width=150, anchor="center")
        tree.column("País", width=150, anchor="center")
        tree.place(x=50, y=50)

        conn = sqlite3.connect("localidades.db")
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.nombre, d.nombre, p.nombre
            FROM ciudad c
            JOIN departamento d ON c.departamento_id = d.id
            JOIN pais p ON d.pais_id = p.id
        """)
        for row in cursor.fetchall():
            tree.insert("", tk.END, values=row)
        conn.close()


# -------------------------------------
# INICIO DEL PROGRAMA
# -------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
