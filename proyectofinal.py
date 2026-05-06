import tkinter as tk
import csv
import os
from tkinter import ttk, messagebox
from tkinter import scrolledtext
from PIL import Image, ImageTk
from functools import partial
from datetime import datetime

# -------------------------
# Configuración de productos
# -------------------------
productos = {
    "entrada": {
        "Yuca": {"precio": 9000, "file": "yuca.jpg"},
        "Patacones": {"precio": 10000, "file": "patacones.jpg"}
    },
    "platillo": {
        "Churrasco": {"precio": 20000, "file": "churrasco.jpg"},
        "Camarones": {"precio": 30000, "file": "camarones.jpg"}
    },
    "bebida": {
        "Limonada natural": {"precio": 5000, "file": "limonadanatural.jpg"},
        "Limonada de coco": {"precio": 10000, "file": "limonadadecoco.jpg"}
    }
}

# -------------------------
# Estado del carrito
# -------------------------
carrito = {}

imagenes_cache = {}

# -------------------------
# Funciones
# -------------------------
def cargar_imagen(ruta, tamaño=(150,150)):
    """Carga y redimensiona la imagen; devuelve ImageTk.PhotoImage"""
    if not os.path.exists(ruta):
        # Crear una imagen placeholder sencilla si no existe archivo
        placeholder = Image.new("RGBA", tamaño, (220,220,220,255))
        tkimg = ImageTk.PhotoImage(placeholder)
        return tkimg
    img = Image.open(ruta).convert("RGBA")
    img = img.resize(tamaño, Image.LANCZOS)
    return ImageTk.PhotoImage(img)

def add_to_cart(tipo, nombre, cantidad_var):
    """Agrega el producto al carrito con la cantidad actual del spin (cantidad_var)"""
    qty = int(cantidad_var.get())
    if qty <= 0:
        messagebox.showinfo("Cantidad inválida", "Selecciona una cantidad mayor a 0 antes de agregar.")
        return

    precio = productos[tipo][nombre]["precio"]
    key = nombre  # asumimos nombres únicos entre categorías; si pueden repetirse, usar (tipo+nombre)
    if key in carrito:
        carrito[key]["cantidad"] += qty
    else:
        carrito[key] = {"tipo": tipo, "precio": precio, "cantidad": qty}

    cantidad_var.set(0)
    refresh_cart_view()
    messagebox.showinfo("Agregado", f"Se agregaron {qty} × {nombre} al carrito.")

def refresh_cart_view():
    """Refresca el Treeview del carrito"""
    for row in tree.get_children():
        tree.delete(row)
    for item_name, info in carrito.items():
        precio = info["precio"]
        qty = info["cantidad"]
        subtotal = precio * qty
        tree.insert("", "end", iid=item_name, values=(info["tipo"], item_name, precio, qty, subtotal))

def remove_selected():
    sel = tree.selection()
    if not sel:
        messagebox.showinfo("Eliminar", "Selecciona un item del carrito para eliminar.")
        return
    for iid in sel:
        if iid in carrito:
            del carrito[iid]
    refresh_cart_view()

def empty_cart():
    if not carrito:
        return
    if not messagebox.askyesno("Vaciar carrito", "¿Deseas vaciar todo el carrito?"):
        return
    carrito.clear()
    refresh_cart_view()

def calcular_total():
    total = sum(info["precio"] * info["cantidad"] for info in carrito.values())
    if not carrito:
        messagebox.showinfo("Total", "El carrito está vacío.")
        return
    messagebox.showinfo("Total a pagar", f"TOTAL: ${total:,}")
    
def guardar_csv():
    if not carrito:
        messagebox.showinfo("Guardar pedido", "El carrito está vacío, no hay nada para guardar.")
        return

    # nombre archivo con fecha y hora
    ahora = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"pedido_{ahora}.csv"

    # escribir CSV
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Tipo", "Producto", "Precio Unitario", "Cantidad", "Subtotal"])

        for nombre, info in carrito.items():
            subtotal = info["precio"] * info["cantidad"]
            writer.writerow([info["tipo"], nombre, info["precio"], info["cantidad"], subtotal])

        total = sum(info["precio"] * info["cantidad"] for info in carrito.values())
        writer.writerow([])
        writer.writerow(["", "", "", "TOTAL", total])

    messagebox.showinfo("Pedido guardado", f"El pedido fue guardado como:\n\n{filename}")

# -------------------------
# Interfaz con scrollbar
# -------------------------
root = tk.Tk()
root.title("Menú Visual - Restaurante (Carrito)")
root.geometry("980x760")
root.configure(bg="#E8EAF6")

# Canvas y scrollbar vertical (para el menú)
canvas = tk.Canvas(root, bg="#E8EAF6", highlightthickness=0)
v_scroll = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
canvas.configure(yscrollcommand=v_scroll.set)

v_scroll.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)

# Frame con el contenido
frame = tk.Frame(canvas, bg="#E8EAF6")
canvas_window = canvas.create_window((0,0), window=frame, anchor="nw")

def actualizar_scrollregion(event=None):
    canvas.configure(scrollregion=canvas.bbox("all"))
    # centrar horizontalmente si hay espacio
    canvas_width = canvas.winfo_width()
    frame_width = frame.winfo_reqwidth()
    if frame_width < canvas_width:
        x = (canvas_width - frame_width) // 2
        canvas.coords(canvas_window, x, 0)
    else:
        canvas.coords(canvas_window, 0, 0)

frame.bind("<Configure>", actualizar_scrollregion)
canvas.bind("<Configure>", actualizar_scrollregion)

# Título
tk.Label(frame, text="Menú Interactivo - Añadir al carrito",
         font=("Arial", 20, "bold"), bg="#E8EAF6", fg="#1A237E").pack(pady=12)

# -------------------------
# Crear sección de productos 
# -------------------------
def crear_seccion_centrada(titulo, opciones_dict, tipo):
    sec = tk.Frame(frame, bg="#E8EAF6")
    sec.pack(pady=10, fill="x")

    tk.Label(sec, text=titulo, font=("Arial", 16, "bold"), bg="#E8EAF6", fg="#1A237E").pack(pady=6)

    grid = tk.Frame(sec, bg="#E8EAF6")
    grid.pack()

    col = 0
    # guardamos las variables de cantidad en un dict si hace falta luego
    for nombre, meta in opciones_dict.items():
        file = meta["file"]
        tkimg = cargar_imagen(file, tamaño=(150,150))
        imagenes_cache[file] = tkimg

        tarjeta = tk.Frame(grid, bg="#F5F5F5", padx=8, pady=8)
        tarjeta.grid(row=0, column=col, padx=18, pady=6, sticky="n")

        # Imagen
        lbl_img = tk.Label(tarjeta, image=tkimg, bg="#F5F5F5")
        lbl_img.image = tkimg
        lbl_img.pack()

        # Nombre y precio
        tk.Label(tarjeta, text=f"{nombre}", font=("Arial", 12, "bold"), bg="#F5F5F5").pack(pady=(6,0))
        tk.Label(tarjeta, text=f"${meta['precio']:,}", font=("Arial", 11), bg="#F5F5F5").pack(pady=(0,6))

        # Controles de cantidad (-, cantidad, +)
        controls = tk.Frame(tarjeta, bg="#F5F5F5")
        controls.pack(pady=4)

        cantidad_var = tk.IntVar(value=0)

        def decrementar(var=cantidad_var):
            val = var.get()
            if val > 0:
                var.set(val - 1)

        def incrementar(var=cantidad_var):
            val = var.get()
            if val < 99:
                var.set(val + 1)

        btn_minus = tk.Button(controls, text="-", width=3, command=decrementar)
        btn_minus.grid(row=0, column=0, padx=2)
        lbl_cant = tk.Label(controls, textvariable=cantidad_var, width=4, relief="sunken")
        lbl_cant.grid(row=0, column=1, padx=2)
        btn_plus = tk.Button(controls, text="+", width=3, command=incrementar)
        btn_plus.grid(row=0, column=2, padx=2)

        # Botón Agregar al carrito
        btn_add = tk.Button(tarjeta, text="Agregar", bg="#2E7D32", fg="white",
                            font=("Arial", 10, "bold"),
                            command=partial(add_to_cart, tipo, nombre, cantidad_var))
        btn_add.pack(pady=(8,4), fill="x")

        col += 1

    # Ajuste para centrar
    for i in range(col + 2):
        grid.grid_columnconfigure(i, weight=1)

# Crear las tres secciones
crear_seccion_centrada("Entradas", productos["entrada"], "entrada")
crear_seccion_centrada("Platillos", productos["platillo"], "platillo")
crear_seccion_centrada("Bebidas", productos["bebida"], "bebida")

# -------------------------
# Panel derecho: carrito
# -------------------------

panel_derecho = tk.Frame(root, width=320, bg="#FFFFFF")
panel_derecho.pack(side="right", fill="y")

tk.Label(panel_derecho, text="🧾 Carrito", font=("Arial", 16, "bold"), bg="#FFFFFF").pack(pady=8)

# Treeview para mostrar el carrito
cols = ("tipo", "item", "precio", "cant", "subtotal")
tree = ttk.Treeview(panel_derecho, columns=cols, show="headings", height=12)
tree.heading("tipo", text="Tipo")
tree.heading("item", text="Producto")
tree.heading("precio", text="Precio")
tree.heading("cant", text="Cant.")
tree.heading("subtotal", text="Subtotal")
tree.column("tipo", width=70, anchor="center")
tree.column("item", width=110, anchor="w")
tree.column("precio", width=70, anchor="e")
tree.column("cant", width=50, anchor="center")
tree.column("subtotal", width=80, anchor="e")
tree.pack(padx=8, pady=6)

# Scrollbar vertical para el treeview
tree_scroll = tk.Scrollbar(panel_derecho, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=tree_scroll.set)
tree_scroll.pack(side="right", fill="y", padx=(0,4))

# Acciones del carrito
acciones_frame = tk.Frame(panel_derecho, bg="#FFFFFF")
acciones_frame.pack(pady=6)

tk.Button(acciones_frame, text="Eliminar seleccionado", bg="#D32F2F", fg="white",
          command=remove_selected).grid(row=0, column=0, padx=6, pady=4)
tk.Button(acciones_frame, text="Vaciar carrito", bg="#FF7043", fg="white",
          command=empty_cart).grid(row=0, column=1, padx=6, pady=4)
tk.Button(panel_derecho, text="Guardar pedido (CSV)", bg="#00897B", fg="white",
          font=("Arial", 12, "bold"), command=guardar_csv).pack(pady=6, fill="x", padx=10)

tk.Button(panel_derecho, text="Calcular Total", bg="#3949AB", fg="white",
          font=("Arial", 12, "bold"), command=calcular_total).pack(pady=8, fill="x", padx=10)

# Área de texto pequeño para mensajes/log
log_frame = tk.Frame(panel_derecho, bg="#FFFFFF")
log_frame.pack(fill="both", expand=True, padx=6, pady=8)
tk.Label(log_frame, text="Registro:", bg="#FFFFFF").pack(anchor="w")
log_area = scrolledtext.ScrolledText(log_frame, width=36, height=6, font=("Arial", 10))
log_area.pack(fill="both", expand=True)
log_area.insert(tk.END, "Mensajes del sistema...\n")

# -------------------------
# Soporte rueda del mouse
# -------------------------
def _on_mousewheel(event):
    canvas.yview_scroll(int(-1*(event.delta/120)), "units")

canvas.bind_all("<MouseWheel>", _on_mousewheel)

# Inicializar
root.update_idletasks()
actualizar_scrollregion()
root.mainloop()
