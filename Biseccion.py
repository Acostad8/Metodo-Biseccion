import tkinter as tk
from tkinter import ttk, messagebox, font
import math
import re

# ─────────────────────────────────────────────
#  PALETA DE COLORES
#  Diccionario con todos los colores usados en la interfaz.
#  Centralizar los colores aquí facilita cambiarlos sin
#  tener que buscarlos uno por uno en el código.
# ─────────────────────────────────────────────
C = {
    "bg_dark":     "#0A1628",
    "bg_mid":      "#0F2044",
    "bg_card":     "#152B5E",
    "bg_input":    "#1A3570",
    "accent":      "#2979FF",
    "accent2":     "#00B0FF",
    "accent3":     "#64B5F6",
    "btn_fn":      "#1565C0",
    "btn_op":      "#0D47A1",
    "btn_spec":    "#01579B",
    "btn_green":   "#00695C",
    "btn_red":     "#B71C1C",
    "btn_orange":  "#E65100",
    "text":        "#E3F2FD",
    "text_dim":    "#90CAF9",
    "text_head":   "#FFFFFF",
    "border":      "#1E3A6E",
    "row_even":    "#0F2044",
    "row_odd":     "#122550",
    "row_last":    "#1A3A6E",
    "tbl_head":    "#0D47A1",
    "conclusion":  "#0D2137",
}

# ─────────────────────────────────────────────
#  UTILIDADES
# ─────────────────────────────────────────────

def safe_eval(expr: str, x_val=None) -> float:
    """
    Evalúa de forma segura una expresión matemática dada como texto.
    Convierte la notación del teclado ('^', '2x') a Python ('**', '2*x'),
    e inyecta las funciones de 'math' (sin, cos, log, etc.) y el valor
    actual de 'x' antes de ejecutar eval().
    Devuelve el resultado como número decimal (float).
    """
    expr = expr.replace("^", "**")
    expr = re.sub(r'(\d)([a-zA-Z(])', r'\1*\2', expr)
    ns = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
    ns.update({"e": math.e, "pi": math.pi})
    if x_val is not None:
        ns["x"] = x_val
    return float(eval(expr, {"__builtins__": {}}, ns))


def fmt4(v: float) -> str:
    """
    Formatea un número con exactamente 4 cifras decimales.
    Ejemplo: 0.5 → '0.5000',  -1.23456 → '-1.2346'
    Se usa en toda la tabla de iteraciones para uniformidad visual.
    """
    return f"{v:.4f}"


def bisection(fx_str: str, a: float, c: float, tol: float, max_iter: int):
    """
    Implementa el algoritmo númérico de bisección.

    Recibe:
        fx_str   → la función f(x) como texto, ej. 'exp(x) - 2'
        a        → límite inferior del intervalo
        c        → límite superior del intervalo
        tol      → tolerancia (error máximo aceptado)
        max_iter → número máximo de iteraciones permitidas

        Proceso por cada iteración:
        1. Calcula el punto medio b = (a + c) / 2
        2. Evalúa f(a), f(b) y f(c)
        3. Decide en qué mitad del intervalo está la raíz:
            - Si f(a)·f(b) < 0 → la raíz está en [a, b] → actualiza c = b
            - Si no            → la raíz está en [b, c] → actualiza a = b
        4. Para cuando |f(b)| < tol  o  el intervalo es suficientemente pequeño

        Devuelve:
        rows → lista de tuplas con los datos de cada iteración para la tabla
        b    → la raíz aproximada encontrada
        """
    fa = safe_eval(fx_str, a)
    fc = safe_eval(fx_str, c)
    # Verificación del Teorema de Bolzano: f(a) y f(c) deben tener signos opuestos
    if fa * fc > 0:
        raise ValueError(
            f"f(a) = {fa:.4f}  y  f(c) = {fc:.4f} tienen el mismo signo.\n"
            "El método requiere que f(a) · f(c) < 0."
        )

    rows = []
    b = (a + c) / 2

    for i in range(1, max_iter + 1):
        # Calcula el punto medio de la iteración actual
        b = (a + c) / 2
        fa = safe_eval(fx_str, a)
        fb = safe_eval(fx_str, b)
        fc = safe_eval(fx_str, c)

        # Guarda la fila de datos con el orden: i | a | b | c | f(a) | f(b) | f(c)
        rows.append((
            i,
            fmt4(a), fmt4(b), fmt4(c),
            fmt4(fa), fmt4(fb), fmt4(fc),
        ))

        # Criterio de parada: f(b) es suficientemente pequeño o el intervalo es mínimo
        if abs(fb) < tol or (c - a) / 2 < tol:
            break

        # Actualiza los límites del intervalo según el signo de f(a)·f(b)
        if fa * fb < 0:
            c = b   # La raíz está en la mitad izquierda
        else:
            a = b   # La raíz está en la mitad derecha

    return rows, b


# ─────────────────────────────────────────────
#  APLICACIÓN PRINCIPAL
#  Clase principal que hereda de tk.Tk.
#  Contiene toda la lógica de la interfaz gráfica:
#  construcción de ventanas, teclado, tabla y botones.
# ─────────────────────────────────────────────
class BiseccionApp(tk.Tk):
    def __init__(self):
        """
        Constructor de la aplicación.
        Configura la ventana principal (tamaño, título, color de fondo)
        y define las fuentes tipográficas reutilizables en toda la UI.
        Al final llama a _build_ui() para construir la interfaz.
        """
        super().__init__()
        self.title("Método de Bisección — Análisis Numérico")
        self.geometry("1200x840")
        self.minsize(1050, 720)
        self.configure(bg=C["bg_dark"])
        self.resizable(True, True)

        # Definición de fuentes tipográficas reutilizables
        self.f_title  = font.Font(family="Consolas", size=17, weight="bold")
        self.f_label  = font.Font(family="Consolas", size=10)
        self.f_btn    = font.Font(family="Consolas", size=9,  weight="bold")
        self.f_entry  = font.Font(family="Consolas", size=11)
        self.f_result = font.Font(family="Consolas", size=11, weight="bold")
        self.f_concl  = font.Font(family="Consolas", size=10, weight="bold")
        self.f_card_h = font.Font(family="Consolas", size=9,  weight="bold")

        self._build_ui()

    # ─────────────────────────────────────────
    #  UI PRINCIPAL
    # ─────────────────────────────────────────
    def _build_ui(self):
        """
            Construye la estructura general de la interfaz:
            - Barra superior (header) con el título y botones de acción.
            - Cuerpo dividido en dos columnas:
                · Izquierda (_build_left): formulario de entrada y teclado.
                · Derecha (_build_right): tabla de iteraciones y conclusión.
            """
        # HEADER — barra azul superior con título y botones rápidos
        hdr = tk.Frame(self, bg=C["bg_mid"], height=58)
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)

        tk.Label(hdr, text="⟨ MÉTODO DE BISECCIÓN ⟩",
                bg=C["bg_mid"], fg=C["accent2"],
                font=self.f_title).pack(side="left", padx=20, pady=10)
        tk.Label(hdr, text="Análisis Numérico",
                bg=C["bg_mid"], fg=C["text_dim"],
                font=self.f_label).pack(side="left")

        # Botones de acción rápida en el header (se crean de derecha a izquierda)
        for txt, cmd, col in [
            ("📋 Instrucciones", self._show_instructions, C["btn_spec"]),
            ("📊 Graficar",      self._plot_function,     C["btn_green"]),
            ("🗑 Limpiar",       self._clear_all,          C["btn_red"]),
            ("💡 Ejemplo",       self._load_example,       C["btn_orange"]),
        ]:
            self._hbtn(hdr, txt, cmd, col)

        # BODY — área principal dividida en dos columnas
        body = tk.Frame(self, bg=C["bg_dark"])
        body.pack(fill="both", expand=True, padx=10, pady=8)
        body.columnconfigure(0, weight=0)   # Columna izquierda: ancho fijo
        body.columnconfigure(1, weight=1)   # Columna derecha: ocupa el espacio restante
        body.rowconfigure(0, weight=1)

        left = tk.Frame(body, bg=C["bg_dark"])
        left.grid(row=0, column=0, sticky="ns", padx=(0, 8))
        self._build_left(left)

        right = tk.Frame(body, bg=C["bg_dark"])
        right.grid(row=0, column=1, sticky="nsew")
        self._build_right(right)

    def _hbtn(self, parent, text, cmd, color):
        """
        Crea un botón estilizado para la barra de encabezado (header).
        Recibe el contenedor padre, texto, función de comando y color de fondo.
        """
        b = tk.Button(parent, text=text, command=cmd,
                    bg=color, fg=C["text_head"],
                    font=self.f_btn, bd=0, relief="flat",
                    padx=10, pady=6, cursor="hand2",
                    activebackground=C["accent"],
                    activeforeground=C["text_head"])
        b.pack(side="right", padx=5, pady=12)

    # ─────────────────────────────────────────
    #  COLUMNA IZQUIERDA
    # ─────────────────────────────────────────
    def _build_left(self, parent):
        """
            Construye la columna izquierda de la interfaz, que contiene:
            1. Panel 'FUNCIÓN f(x)': campo de texto para ingresar la función
                y el teclado de funciones matemáticas.
            2. Panel 'PARÁMETROS': campos para a, c, tolerancia e iteraciones.
            3. Botón principal '▶ CALCULAR BISECCIÓN'.
            4. Panel 'RESULTADO': muestra la raíz aproximada y el nº de iteraciones.
            """
        # Panel función
        fcard = self._card(parent, "FUNCIÓN  f(x)")
        fcard.pack(fill="x", pady=(0, 6))

        tk.Label(fcard, text="Ingresa f(x):", bg=C["bg_card"],
                fg=C["text_dim"], font=self.f_label
                ).pack(anchor="w", padx=10, pady=(8, 2))

        self.entry_fx = tk.Entry(fcard, font=self.f_entry,
                                bg=C["bg_input"], fg=C["text"],
                                insertbackground=C["accent2"],
                                relief="flat", bd=6)
        self.entry_fx.pack(fill="x", padx=10, pady=(0, 6))

        # Teclado virtual de funciones matemáticas
        self._build_keyboard(fcard)

        # Panel parámetros numéricos
        pcard = self._card(parent, "PARÁMETROS")
        pcard.pack(fill="x", pady=(0, 6))

        param_labels = [
            "a  (límite inferior):",
            "c  (límite superior):",
            "Tolerancia  E =",
            "Máx. iteraciones:",
        ]
        self.entries = {}
        for lbl, key in zip(param_labels, ["a", "c", "tol", "maxiter"]):
            row = tk.Frame(pcard, bg=C["bg_card"])
            row.pack(fill="x", padx=10, pady=3)
            tk.Label(row, text=lbl, bg=C["bg_card"],
                    fg=C["text_dim"], font=self.f_label,
                    width=22, anchor="w").pack(side="left")
            e = tk.Entry(row, font=self.f_entry,
                        bg=C["bg_input"], fg=C["text"],
                        insertbackground=C["accent2"],
                        relief="flat", bd=4, width=12)
            e.pack(side="left", padx=(4, 0))
            self.entries[key] = e

        # Botón principal que dispara el cálculo
        tk.Button(parent, text="▶  CALCULAR BISECCIÓN",
                command=self._calculate,
                bg=C["accent"], fg=C["text_head"],
                font=font.Font(family="Consolas", size=12, weight="bold"),
                bd=0, relief="flat", pady=12, cursor="hand2",
                activebackground=C["accent2"],
                activeforeground=C["bg_dark"]
                ).pack(fill="x", pady=(0, 6))

        # Panel de resultado rápido (raíz e iteraciones)
        rcard = self._card(parent, "RESULTADO")
        rcard.pack(fill="x", pady=(0, 6))
        self.lbl_result = tk.Label(rcard, text="—",
                                bg=C["bg_card"], fg=C["accent2"],
                                font=self.f_result, pady=6, wraplength=340)
        self.lbl_result.pack(fill="x", padx=10)
        self.lbl_iters = tk.Label(rcard, text="",
                                bg=C["bg_card"], fg=C["text_dim"],
                                font=self.f_label, pady=3)
        self.lbl_iters.pack(fill="x", padx=10)



    # ─────────────────────────────────────────
    #  TECLADO DE FUNCIONES
    # ─────────────────────────────────────────
    def _build_keyboard(self, parent):
        """
            Construye el teclado virtual de funciones matemáticas.
            Cada botón, al pulsarse, inserta su texto en el campo entry_fx.
            Botones especiales:
            ⌫ → borra el último carácter escrito en f(x)
            C → limpia completamente el campo f(x)
            La distribución de botones se define en la lista 'layout',
            que agrupa filas con pares (texto_a_mostrar, color_del_botón).
        """
        kb = tk.Frame(parent, bg=C["bg_card"])
        kb.pack(fill="x", padx=10, pady=(0, 8))

        # Mapeo de etiquetas especiales a los valores reales que se insertan
        insert_map = {
            "x²": "**2", "x³": "**3", "√(": "sqrt(",
            "⌫": "__DEL__", "C": "__CLR__",
        }

        # Distribución del teclado: cada fila es una lista de (texto, color)
        layout = [
            [("sin(",  C["btn_fn"]),  ("cos(",   C["btn_fn"]),  ("tan(",   C["btn_fn"]),
            ("asin(", C["btn_fn"]),  ("acos(",  C["btn_fn"]),  ("atan(",  C["btn_fn"])],
            [("x²",   C["btn_op"]),  ("x³",    C["btn_op"]),  ("√(",    C["btn_op"]),
            ("log(",  C["btn_op"]),  ("log10(",C["btn_op"]),  ("exp(",  C["btn_op"])],
            [("pi",   C["btn_spec"]),("e",     C["btn_spec"]),("(",     C["btn_spec"]),
            (")",    C["btn_spec"]),("**",    C["btn_spec"]),("abs(",  C["btn_spec"])],
            [("7",    C["btn_op"]),  ("8",     C["btn_op"]),  ("9",     C["btn_op"]),
            ("/",    C["btn_op"]),  ("*",     C["btn_op"]),  ("⌫",   C["btn_red"])],
            [("4",    C["btn_op"]),  ("5",     C["btn_op"]),  ("6",     C["btn_op"]),
            ("+",    C["btn_op"]),  ("-",     C["btn_op"]),  ("C",    C["btn_red"])],
            [("1",    C["btn_op"]),  ("2",     C["btn_op"]),  ("3",     C["btn_op"]),
            ("0",    C["btn_op"]),  (".",     C["btn_op"]),  ("x",    C["btn_spec"])],
        ]

        # Construye cada fila y sus botones dinámicamente
        for row in layout:
            fr = tk.Frame(kb, bg=C["bg_card"])
            fr.pack(fill="x", pady=1)
            for txt, col in row:
                def _cmd(t=txt, m=insert_map):
                    val = m.get(t, t)
                    if val == "__DEL__":
                        # Borra el último carácter del campo de función
                        cur = self.entry_fx.get()
                        self.entry_fx.delete(0, "end")
                        self.entry_fx.insert(0, cur[:-1])
                    elif val == "__CLR__":
                        # Limpia completamente el campo de función
                        self.entry_fx.delete(0, "end")
                    else:
                        # Inserta el texto del botón al final del campo
                        self.entry_fx.insert("end", val)
                tk.Button(fr, text=txt, command=_cmd,
                        bg=col, fg=C["text_head"],
                        font=self.f_btn, bd=0, relief="flat",
                        padx=0, pady=5, cursor="hand2",
                        activebackground=C["accent"],
                        activeforeground=C["text_head"]
                        ).pack(side="left", expand=True, fill="x", padx=1)

    # ─────────────────────────────────────────
    #  COLUMNA DERECHA — TABLA
    # ─────────────────────────────────────────
    def _build_right(self, parent):
        """
        Construye la columna derecha de la interfaz, que contiene:
            1. Título y leyenda de columnas de la tabla.
            2. Tabla (Treeview) donde se muestran las iteraciones del método.
                Columnas: i | a | b | c | f(a) | f(b) | f(c)
                Las filas se alternan de color (par/impar) y la última
                fila (raíz final) se resalta en azul.
            3. Nota al pie con información de convergencia.
            4. Panel 'CONCLUSIÓN' con el mensaje académico final.
            """
        tk.Label(parent, text="TABLA DE ITERACIONES",
                bg=C["bg_dark"], fg=C["accent3"],
                font=font.Font(family="Consolas", size=11, weight="bold")
                ).pack(anchor="w", pady=(0, 2))

        tk.Label(parent,
                text="  Columnas: i | a (inf) | b (a+c)/2 | c (sup) | f(a) | f(b) | f(c)",
                bg=C["bg_dark"], fg=C["text_dim"],
                font=font.Font(family="Consolas", size=8)
                ).pack(anchor="w", pady=(0, 4))

        frame = tk.Frame(parent, bg=C["bg_dark"])
        frame.pack(fill="both", expand=True)

        # Estilo visual de la tabla (colores, fuente, encabezados)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Bise.Treeview",
                        background=C["row_even"],
                        foreground=C["text"],
                        fieldbackground=C["row_even"],
                        rowheight=27,
                        font=("Consolas", 9))
        style.configure("Bise.Treeview.Heading",
                        background=C["tbl_head"],
                        foreground=C["text_head"],
                        font=("Consolas", 9, "bold"),
                        relief="flat")
        style.map("Bise.Treeview",
                background=[("selected", C["accent"])],
                foreground=[("selected", C["text_head"])])

        # Definición de columnas y sus anchos en píxeles
        # ORDEN CORRECTO: i | a | b | c | f(a) | f(b) | f(c)
        cols  = ("i", "a", "b", "c", "f(a)", "f(b)", "f(c)")
        widths = [36,  95,  95,  95,   95,     95,     95]

        self.tree = ttk.Treeview(frame, columns=cols,
                                show="headings", style="Bise.Treeview")
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center", minwidth=36)

        # Etiquetas de color para las filas de la tabla
        self.tree.tag_configure("even", background=C["row_even"])
        self.tree.tag_configure("odd",  background=C["row_odd"])
        self.tree.tag_configure("last", background=C["row_last"],
                                foreground=C["accent2"])  # Resalta la fila final

        # Barra de desplazamiento vertical para la tabla
        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        # Nota al pie de la tabla (se actualiza al calcular)
        self.lbl_note = tk.Label(parent, text="",
                                bg=C["bg_dark"], fg=C["text_dim"],
                                font=font.Font(family="Consolas", size=9))
        self.lbl_note.pack(anchor="w", pady=(4, 6))

        # Panel conclusión académica — debajo de la tabla, siempre visible
        ccard = self._card(parent, "CONCLUSIÓN")
        ccard.pack(fill="x", pady=(0, 4))
        self.lbl_conclusion = tk.Label(
            ccard, text="",
            bg=C["conclusion"], fg="#82CFFF",
            font=font.Font(family="Consolas", size=11, weight="bold"),
            pady=12, padx=16,
            justify="left", wraplength=720, anchor="w"
        )
        self.lbl_conclusion.pack(fill="x", padx=10, pady=(4, 10))

    # ─────────────────────────────────────────
    #  HELPERS
    # ─────────────────────────────────────────
    def _card(self, parent, title):
        """
        Crea y devuelve un 'panel tarjeta' reutilizable con borde y título.
        Se usa para agrupar visualmente secciones de la interfaz
        (FUNCIÓN, PARÁMETROS, RESULTADO, CONCLUSIÓN).
        """
        f = tk.Frame(parent, bg=C["bg_card"],
                    highlightbackground=C["border"],
                    highlightthickness=1)
        tk.Label(f, text=f"  {title}",
                bg=C["bg_card"], fg=C["accent3"],
                font=self.f_card_h, anchor="w").pack(fill="x", pady=(6, 2))
        tk.Frame(f, bg=C["border"], height=1).pack(fill="x")
        return f

    def _fx_pretty(self, fx: str) -> str:
        """
        Convierte la sintaxis interna de f(x) a una notación más legible
        para mostrar en la conclusión y la gráfica.
        Ejemplos: '**' → '^',  'exp(x)' → 'eˣ',  'sqrt(' → '√('
        """
        return (fx.replace("**", "^")
                .replace("exp(x)", "eˣ")
                .replace("sqrt(", "√("))

    # ─────────────────────────────────────────
    #  CALCULAR
    # ─────────────────────────────────────────
    def _calculate(self):
        """
            Función central que se ejecuta al presionar '▶ CALCULAR BISECCIÓN'.
            Pasos que realiza:
            1. Lee y valida los valores del formulario (f(x), a, c, tol, maxiter).
            2. Llama al algoritmo bisection() para obtener las filas de la tabla.
            3. Rellena la tabla Treeview con las iteraciones calculadas,
                aplicando colores alternados y resaltando la última fila.
            4. Actualiza el panel RESULTADO con la raíz aproximada.
            5. Genera y muestra el texto de CONCLUSIÓN académica.
            6. Actualiza la nota al pie con el error de convergencia.
            """
        fx = self.entry_fx.get().strip()
        if not fx:
            messagebox.showerror("Error", "Ingresa una función f(x).")
            return
        try:
            a   = float(self.entries["a"].get())
            c   = float(self.entries["c"].get())
            tol = float(self.entries["tol"].get())
            mi  = int(self.entries["maxiter"].get())
        except ValueError:
            messagebox.showerror("Error", "Revisa los parámetros (a, c, tolerancia, iteraciones).")
            return

        try:
            rows, root = bisection(fx, a, c, tol, mi)
        except Exception as ex:
            messagebox.showerror("Error de cálculo", str(ex))
            return

        # Limpia la tabla anterior y llena con las nuevas iteraciones
        for item in self.tree.get_children():
            self.tree.delete(item)
        for idx, row in enumerate(rows):
            # La última fila recibe la etiqueta 'last' (color especial)
            tag = "last" if idx == len(rows) - 1 else ("even" if idx % 2 == 0 else "odd")
            self.tree.insert("", "end", values=row, tags=(tag,))

        # Actualiza el panel RESULTADO
        self.lbl_result.config(text=f"Raíz aproximada:  x ≈ {fmt4(root)}")
        self.lbl_iters.config(
            text=f"Iteraciones: {len(rows)}   "
        )

        # Genera el texto de conclusión estilo académico (con coma decimal)
        root_str   = fmt4(root).replace(".", ",")
        fx_pretty  = self._fx_pretty(fx)
        self.lbl_conclusion.config(
            text=(
                f"Luego, el valor aproximado del cero de la función\n"
                f"f(x) = {fx_pretty}\n"
                f"es {root_str} para una tolerancia de E = {tol}"
            )
        )

        # Nota al pie: muestra el valor de f(raíz) para verificar cercanía a 0
        try:
            froot = safe_eval(fx, root)
        except Exception:
            froot = float("nan")
        self.lbl_note.config(
            text=f"✔ Convergencia alcanzada con tolerancia {tol} |  f({fmt4(root)}) ≈ {fmt4(froot)} | f(x) en [{a}, {c}]"
        )
        self._fx_str = fx

    # ─────────────────────────────────────────
    #  LIMPIAR
    # ─────────────────────────────────────────
    def _clear_all(self):
        """
        Restablece la interfaz a su estado inicial vacío.
        Borra: el campo f(x), los parámetros, la tabla de iteraciones,
        el resultado, la conclusión y la nota al pie.
        """
        self.entry_fx.delete(0, "end")
        for e in self.entries.values():
            e.delete(0, "end")
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.lbl_result.config(text="—")
        self.lbl_iters.config(text="")
        self.lbl_conclusion.config(text="")
        self.lbl_note.config(text="")

    # ─────────────────────────────────────────
    #  EJEMPLO
    # ─────────────────────────────────────────
    def _load_example(self):
        """
        Carga automáticamente un ejemplo predefinido en el formulario:
        f(x) = exp(x) - 2,  a = 0,  c = 2,  tol = 0.01,  max_iter = 50
        Luego ejecuta el cálculo de inmediato para ver el resultado.
        Útil para demostrar el funcionamiento de la aplicación rápidamente.
        """
        self.entry_fx.delete(0, "end")
        self.entry_fx.insert(0, "exp(x) - 2")
        for key, val in [("a", "0"), ("c", "2"), ("tol", "0.01"), ("maxiter", "50")]:
            self.entries[key].delete(0, "end")
            self.entries[key].insert(0, val)
        self._calculate()

    # ─────────────────────────────────────────
    #  GRAFICAR
    # ─────────────────────────────────────────
    def _plot_function(self):
        """
        Abre una ventana con la gráfica de f(x) en el intervalo [a, c].
        Usa matplotlib y numpy para generar la curva.
        Además traza líneas verticales en a y c, y marca la raíz con un
        punto verde si el cálculo ya fue realizado.
        Muestra un error si matplotlib no está instalado.
        """
        fx = self.entry_fx.get().strip()
        if not fx:
            messagebox.showwarning("Sin función", "Primero ingresa f(x).")
            return
        try:
            a = float(self.entries["a"].get())
            c = float(self.entries["c"].get())
        except ValueError:
            a, c = -5.0, 5.0

        try:
            import matplotlib
            matplotlib.use("TkAgg")
            import matplotlib.pyplot as plt
            import numpy as np
        except ImportError:
            messagebox.showerror(
                "Matplotlib no disponible",
                "Instala las dependencias:\n  pip install matplotlib numpy"
            )
            return

        # Genera los valores de x y evalúa f(x) en cada punto
        margen = max((c - a) * 0.6, 1.0)
        xs = np.linspace(a - margen, c + margen, 800)
        ys = []
        for xv in xs:
            try:
                ys.append(safe_eval(fx, float(xv)))
            except Exception:
                ys.append(float("nan"))  # Punto inválido (dominio fuera de rango)
        ys = np.array(ys, dtype=float)

        # Configuración visual del gráfico (colores del tema oscuro)
        fig, ax = plt.subplots(figsize=(9, 5))
        fig.patch.set_facecolor("#0A1628")
        ax.set_facecolor("#0F2044")
        for spine in ax.spines.values():
            spine.set_color("#1E3A6E")
        ax.tick_params(colors="#90CAF9", labelsize=9)
        ax.xaxis.label.set_color("#90CAF9")
        ax.yaxis.label.set_color("#90CAF9")
        ax.title.set_color("#E3F2FD")

        # Curva principal de f(x) y línea horizontal en y=0
        ax.plot(xs, ys, color="#2979FF", linewidth=2.4,
                label=f"f(x) = {self._fx_pretty(fx)}")
        ax.axhline(0, color="#64B5F6", linewidth=0.8, linestyle="--", alpha=0.6)
        # Líneas verticales que marcan los límites del intervalo
        ax.axvline(a, color="#FF7043", linewidth=1.2, linestyle=":",
                label=f"a = {fmt4(a)}")
        ax.axvline(c, color="#FFCA28", linewidth=1.2, linestyle=":",
                label=f"c = {fmt4(c)}")

        # Marca la raíz encontrada con un punto verde (si el cálculo es válido)
        try:
            tol = float(self.entries["tol"].get())
            mi  = int(self.entries["maxiter"].get())
            _, root = bisection(fx, a, c, tol, mi)
            ax.scatter([root], [0], color="#00E676", zorder=6, s=90,
                    label=f"Raíz ≈ {fmt4(root)}")
            ax.axvline(root, color="#00E676", linewidth=0.8,
                    linestyle="--", alpha=0.4)
        except Exception:
            pass

        ax.set_xlabel("x", fontsize=10)
        ax.set_ylabel("f(x)", fontsize=10)
        ax.set_title(f"Gráfica  —  f(x) = {self._fx_pretty(fx)}", pad=14, fontsize=11)
        ax.legend(facecolor="#152B5E", labelcolor="#E3F2FD",
                edgecolor="#1E3A6E", fontsize=9)
        ax.grid(True, color="#1E3A6E", linewidth=0.5, alpha=0.8)
        plt.tight_layout()
        plt.show()

    # ─────────────────────────────────────────
    #  INSTRUCCIONES (modal)
    # ─────────────────────────────────────────
    def _show_instructions(self):
        """
        Abre una ventana emergente (modal) con el manual de usuario completo.
        Cubre: qué es el método, fundamento teórico, convención de columnas,
        pasos de uso, sintaxis válida de funciones y errores frecuentes.
        La ventana bloquea la interacción con la ventana principal (grab_set)
        hasta que el usuario la cierre.
        """
        win = tk.Toplevel(self)
        win.title("Instrucciones — Método de Bisección")
        win.geometry("700x660")
        win.configure(bg=C["bg_mid"])
        win.resizable(False, False)
        win.grab_set()  # Bloquea la ventana principal mientras esta esté abierta

        tk.Label(win, text="📋  INSTRUCCIONES DE USO",
                bg=C["bg_mid"], fg=C["accent2"],
                font=font.Font(family="Consolas", size=14, weight="bold")
                ).pack(pady=(16, 4), padx=20, anchor="w")
        tk.Frame(win, bg=C["border"], height=1).pack(fill="x", padx=20)

        # Área de texto desplazable con el contenido del manual
        txt = tk.Text(win, bg=C["bg_card"], fg=C["text"],
                    font=font.Font(family="Consolas", size=10),
                    wrap="word", relief="flat", bd=0,
                    padx=18, pady=14,
                    insertbackground=C["accent2"])
        txt.pack(fill="both", expand=True, padx=20, pady=12)

        contenido = """\
¿QUÉ ES EL MÉTODO DE BISECCIÓN?
════════════════════════════════════════════════════════════
El método de bisección es un algoritmo de análisis numérico
que encuentra raíces de funciones continuas. Parte de un
intervalo [a, b] donde la función cambia de signo, y en cada
iteración divide el intervalo a la mitad, descartando la mitad
donde no hay cambio de signo. La raíz se aproxima iteración
a iteración hasta alcanzar la tolerancia deseada.

FUNDAMENTO TEÓRICO
════════════════════════════════════════════════════════════
• Teorema de Bolzano: si f es continua en [a, c] y
f(a) · f(c) < 0, existe al menos una raíz en [a, c].
• Punto medio:  b = (a + c) / 2
– Si f(a) · f(b) < 0  →  raíz en [a, b]  →  c = b
– Si f(a) · f(b) > 0  →  raíz en [b, c]  →  a = b
– Si f(c) = 0         →  c es la raíz exacta
• Error máximo en la iteración n:  E ≤ (b − a) / 2ⁿ

CONVENCIÓN DE COLUMNAS EN ESTA CALCULADORA
════════════════════════════════════════════════════════════
i    → número de iteración
a    → límite inferior del intervalo actual
c    → límite superior del intervalo actual
b    → punto medio calculado: b = (a + c) / 2
f(a) → valor de la función en a
f(b) → valor de la función en b
f(c) → valor de la función en c  (criterio de parada)

Todos los valores se muestran con exactamente 4 cifras
decimales (p.ej. 0,0000  1,0000  −0,3512).
La última fila (resaltada en azul) contiene la raíz final.

PASOS PARA USAR LA CALCULADORA
════════════════════════════════════════════════════════════
    1. Ingresa f(x) en el campo de texto o usa el teclado de
    funciones para construirla carácter por carácter.

    2. Ingresa el intervalo inicial:
        a → límite inferior   (debe cumplir f(a)·f(c) < 0)
        c → límite superior

    3. Ingresa la tolerancia E (error máximo aceptado),
        ejemplos: 0.01  |  0.001  |  0.0001

    4. Ingresa el número máximo de iteraciones (ej. 50).

    5. Presiona  ▶ CALCULAR BISECCIÓN.
        La tabla se llena con todas las iteraciones y aparece
        la conclusión con el valor exacto de la raíz.

TECLADO DE FUNCIONES
════════════════════════════════════════════════════════════
        Trigonométricas : sin(  cos(  tan(  asin(  acos(  atan(
        Potencias/raíces: x²  x³  √(  **
        Logaritmos      : log(  (logaritmo natural)
                            log10(  (logaritmo base 10)
        Exponencial     : exp(x)  equivale a  eˣ
        Constantes      : pi  ≈ 3.1416     e  ≈ 2.7183
        Paréntesis      : (   )
        Operadores      : +  −  *  /
        Utilidades      : ⌫  borra el último carácter
                            C   limpia todo el campo f(x)

SINTAXIS — EJEMPLOS DE FUNCIONES VÁLIDAS
════════════════════════════════════════════════════════════
    exp(x) - 2          →  eˣ − 2
    x**3 - x - 2        →  x³ − x − 2
    sin(x) - x/2        →  sin(x) − x/2
    log(x) - 1          →  ln(x) − 1
    x**2 - 4            →  x² − 4
    cos(x) - x          →  cos(x) − x
    tan(x) - 2*x        →  tan(x) − 2x

BOTONES ESPECIALES
════════════════════════════════════════════════════════════
    💡 Ejemplo      → Carga f(x) = eˣ − 2 con parámetros
                        típicos y calcula automáticamente.
    🗑 Limpiar      → Deja todos los campos y la tabla vacíos.
    📊 Graficar     → Abre la gráfica de f(x) con los límites
                        a, b y la raíz marcada en verde.
                        Requiere: pip install matplotlib numpy
    📋 Instrucciones→ Abre este panel de ayuda.

ERRORES FRECUENTES Y SOLUCIONES
════════════════════════════════════════════════════════════
    ✘ f(a) y f(b) tienen el mismo signo
        → Elige otro intervalo donde la función cambie de signo.
        → Grafíca primero para ver dónde está la raíz.

    ✘ División por cero o dominio inválido
        → Verifica que f(x) esté definida en todo [a, b].
        → Ej: log(x) requiere x > 0; sqrt(x) requiere x ≥ 0.

    ✘ El método no converge o da muchas iteraciones
        → Puede haber múltiples raíces; acota mejor el intervalo.
        → Aumenta el número máximo de iteraciones.
    """
        txt.insert("1.0", contenido)
        txt.config(state="disabled")  # Solo lectura, el usuario no puede editar
        tk.Button(win, text="  Cerrar  ", command=win.destroy,
                    bg=C["accent"], fg=C["text_head"],
                    font=font.Font(family="Consolas", size=10, weight="bold"),
                    bd=0, relief="flat", padx=18, pady=8, cursor="hand2"
                    ).pack(pady=(0, 14))


# ─────────────────────────────────────────────
#  ENTRY POINT
#  Punto de entrada del programa.
#  Crea la instancia de la aplicación y arranca el bucle
#  principal de eventos de tkinter (mainloop), que mantiene
#  la ventana abierta y respondiendo a interacciones del usuario.
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = BiseccionApp()
    app.mainloop()