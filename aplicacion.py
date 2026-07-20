# ============================================================ #
# ARCHIVO: juego.py (VERSIÓN CON PÁGINAS, SIN ROTACIÓN Y CALENDARIO)
# Ejecutar con: python juego.py
# ============================================================ #
import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import json
import os
import random
import calendar
from datetime import datetime

# Intentamos importar Pillow para dar soporte a la imagen JPG de portada
try:
    from PIL import Image as PILImage, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# ============================================================
# BANCO DE PREGUNTAS EXPANDIDO
# ============================================================
DEFAULT_BANCO = {
    "Matemáticas": [
        {"pregunta": "Calcule la integral definida:\n∫ (from 0 to 1) x^2 dx", "opciones": ["1/3", "1/2", "1", "1/4"], "correcta": "1/3", "dificultad": "Intermedio"},
        {"pregunta": "¿Cuál es el valor de x en: 3x - 7 = 5?", "opciones": ["4", "3", "6", "2"], "correcta": "4", "dificultad": "Fácil"},
        {"pregunta": "¿Cuál es la derivada de f(x) = ln(x)?", "opciones": ["1/x", "e^x", "1", "x * ln(x)"], "correcta": "1/x", "dificultad": "Intermedio"},
        {"pregunta": "¿Resultado de simplificar: (P ∧ Q) ∨ (P ∧ ¬Q)?", "opciones": ["P", "Q", "P ∧ Q", "Verdadero"], "correcta": "P", "dificultad": "Avanzado"},
        {"pregunta": "Si A es una matriz de 3x3 y det(A) = 5, ¿cuál es det(2A)?", "opciones": ["40", "10", "30", "15"], "correcta": "40", "dificultad": "Avanzado"},
        {"pregunta": "¿Cuál es el límite cuando x tiende a 0 de sin(x)/x?", "opciones": ["1", "0", "Infinito", "No existe"], "correcta": "1", "dificultad": "Intermedio"},
        {"pregunta": "Si dos vectores son ortogonales, su producto escalar es:", "opciones": ["0", "1", "-1", "Depende de su norma"], "correcta": "0", "dificultad": "Fácil"},
        {"pregunta": "¿Cuál es el espacio muestral al lanzar dos monedas al aire?", "opciones": ["4 resultados", "2 resultados", "6 resultados", "8 resultados"], "correcta": "4 resultados", "dificultad": "Fácil"},
        {"pregunta": "¿Cuál es el determinante de una matriz identidad de orden n?", "opciones": ["1", "0", "n", "n!"], "correcta": "1", "dificultad": "Fácil"},
        {"pregunta": "Dada la ecuación diferencial dy/dx = y, ¿cuál es su solución general?", "opciones": ["y = C*e^x", "y = x + C", "y = C*ln(x)", "y = e^x"], "correcta": "y = C*e^x", "dificultad": "Avanzado"},
        {"pregunta": "En un espacio vectorial, el vector nulo es siempre:", "opciones": ["Único", "Dependiente", "Variable", "Ortogonal a sí mismo únicamente"], "correcta": "Único", "dificultad": "Intermedio"}
    ],
    "Física": [
        {"pregunta": "💡 Ángulo b = 30° respecto al suelo, ¿qué trayectoria describe un proyectil libre de fricción?", "opciones": ["Parabólica", "Rectilínea", "Circular", "Exponencial"], "correcta": "Parabólica", "dificultad": "Fácil"},
        {"pregunta": "¿Cuál es la aceleración de la gravedad estándar en la Tierra?", "opciones": ["9.8 m/s²", "10 m/s²", "9.8 km/h", "1.6 m/s²"], "correcta": "9.8 m/s²", "dificultad": "Fácil"},
        {"pregunta": "¿Qué ley establece que 'a toda acción corresponde una reacción'?", "opciones": ["Tercera Ley de Newton", "Primera Ley de Newton", "Ley de Gravitación", "Segunda Ley de Newton"], "correcta": "Tercera Ley de Newton", "dificultad": "Fácil"},
        {"pregunta": "Si un cuerpo se deja caer desde una altura H libre de fricción, ¿su velocidad antes de tocar el suelo es?", "opciones": ["√(2gH)", "gH", "2gH", "√(gH)"], "correcta": "√(2gH)", "dificultad": "Intermedio"},
        {"pregunta": "En un fluido ideal en régimen estacionario, si la sección transversal disminuye, la velocidad:", "opciones": ["Aumenta", "Disminuye", "Se mantiene igual", "Se vuelve cero"], "correcta": "Aumenta", "dificultad": "Intermedio"},
        {"pregunta": "Si el torque neto aplicado sobre un cuerpo rígido en equilibrio rotacional es cero, podemos asegurar que:", "opciones": ["Su aceleración angular es cero", "Está en reposo absoluto", "Su velocidad lineal es constante", "No hay fuerzas actuando"], "correcta": "Su aceleración angular es cero", "dificultad": "Intermedio"},
        {"pregunta": "¿Cuál es la unidad del Sistema Internacional para la presión?", "opciones": ["Pascal", "Newton", "Joules", "Watts"], "correcta": "Pascal", "dificultad": "Fácil"},
        {"pregunta": "Un objeto realiza un movimiento circular uniforme. ¿Qué vector apunta al centro?", "opciones": ["Aceleración centrípeta", "Velocidad tangencial", "Momento lineal", "Fuerza de fricción"], "correcta": "Aceleración centrípeta", "dificultad": "Fácil"},
        {"pregunta": "De acuerdo con el principio de conservación de la energía, en un sistema aislado:", "opciones": ["La energía total permanece constante", "La energía cinética no cambia", "El trabajo neto es siempre positivo", "La energía potencial se destruye"], "correcta": "La energía total permanece constante", "dificultad": "Fácil"}
    ],
    "Programación": [
        {"pregunta": "¿Cuál es la salida de `print(type([]))` en Python?", "opciones": ["<class 'list'>", "<class 'tuple'>", "<class 'dict'>", "<class 'array'>"], "correcta": "<class 'list'>", "dificultad": "Fácil"},
        {"pregunta": "En JavaScript, ¿cuál es la diferencia principal entre 'let' y 'var'?", "opciones": ["El alcance (scope)", "El tipo de dato", "Var es una constante", "Let no permite reasignación"], "correcta": "El alcance (scope)", "dificultad": "Intermedio"},
        {"pregunta": "¿Qué estructura de datos sigue el principio LIFO (Last In, First Out)?", "opciones": ["Pila (Stack)", "Cola (Queue)", "Árbol", "Grafo"], "correcta": "Pila (Stack)", "dificultad": "Fácil"},
        {"pregunta": "En el desarrollo de videojuegos con Pygame, ¿para qué se utiliza el método `pygame.display.flip()`?", "opciones": ["Para actualizar la pantalla completa", "Para cerrar la ventana", "Para invertir los controles", "Para pausar el juego"], "correcta": "Para actualizar la pantalla completa", "dificultad": "Intermedio"},
        {"pregunta": "¿Cuál es la complejidad temporal promedio de búsqueda en un Hash Map?", "opciones": ["O(1)", "O(log n)", "O(n)", "O(n log n)"], "correcta": "O(1)", "dificultad": "Intermedio"},
        {"pregunta": "En Python, ¿qué palabra clave se utiliza para crear una función anónima?", "opciones": ["lambda", "def", "anon", "inline"], "correcta": "lambda", "dificultad": "Fácil"},
        {"pregunta": "¿Qué paradigma de programación se centra en el uso de 'objetos' y 'clases'?", "opciones": ["POO (Orientada a Objetos)", "Funcional", "Imperativa", "Estructurada"], "correcta": "POO (Orientada a Objetos)", "dificultad": "Fácil"}
    ],
    "Lógica y Geometría": [
        {"pregunta": "Si un triángulo tiene lados de longitud 3, 4 y 5, ¿qué tipo de triángulo es?", "opciones": ["Rectángulo", "Isósceles", "Equilátero", "Acutángulo"], "correcta": "Rectángulo", "dificultad": "Fácil"},
        {"pregunta": "¿Cuál es el valor de la suma de los ángulos internos de un hexágono regular?", "opciones": ["720°", "540°", "360°", "180°"], "correcta": "720°", "dificultad": "Intermedio"},
        {"pregunta": "La negación de la proposición 'Todos los números son pares' es:", "opciones": ["Existe al menos un número impar", "Ningún número es par", "Todos los números son impares", "Algunos números son pares"], "correcta": "Existe al menos un número impar", "dificultad": "Intermedio"},
        {"pregunta": "¿Cuántos lados tiene un icosaedro regular?", "opciones": ["20", "12", "8", "30"], "correcta": "20", "dificultad": "Intermedio"},
        {"pregunta": "Si P es verdadero y Q es falso, ¿cuál es el valor de la implicación P -> Q?", "opciones": ["Falso", "Verdadero", "Inconcluyente", "Contradictorio"], "correcta": "Falso", "dificultad": "Fácil"},
        {"pregunta": "¿Cuál es el área de un círculo expresada en función de su radio r?", "opciones": ["π * r²", "2 * π * r", "π * d", "(π * r²)/2"], "correcta": "π * r²", "dificultad": "Fácil"}
    ]
}

def cargar_banco_preguntas():
    if os.path.exists("banco_preguntas.json"):
        try:
            with open("banco_preguntas.json", "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return DEFAULT_BANCO

def guardar_banco_preguntas(banco):
    try:
        with open("banco_preguntas.json", "w", encoding="utf-8") as f:
            json.dump(banco, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"Error al guardar el banco de preguntas: {e}")

# ============================================================
# FORMULARIO PARA AGREGAR NUEVAS PREGUNTAS
# ============================================================
class FormularioNuevaPregunta(tk.Toplevel):
    def __init__(self, parent, tema, al_guardar_callback):
        super().__init__(parent)
        self.tema = tema
        self.al_guardar_callback = al_guardar_callback
        
        self.title(f"Pergamino de Creación: {tema}")
        self.geometry("420x480")
        self.configure(bg="#0f111a")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        ancho_pantalla = self.winfo_screenwidth()
        alto_pantalla = self.winfo_screenheight()
        pos_x = int((ancho_pantalla / 2) - (420 / 2))
        pos_y = int((alto_pantalla / 2) - (480 / 2))
        self.geometry(f"420x480+{pos_x}+{pos_y}")

        self.crear_diseno()

    def crear_diseno(self):
        tk.Label(
            self, text=f"✍️ AÑADIR PREGUNTA A: {self.tema.upper()}",
            font=("Courier New", 12, "bold"), bg="#0f111a", fg="#ffcc00"
        ).pack(pady=(20, 15))

        tk.Label(self, text="Pregunta / Acertijo:", bg="#0f111a", fg="#8c9fc2", font=("Arial", 9, "bold")).pack(anchor="w", padx=30)
        self.entry_preg = tk.Entry(self, font=("Arial", 10), bg="#181b28", fg="white", bd=1, relief="solid", insertbackground="white")
        self.entry_preg.pack(fill="x", padx=30, pady=(2, 10), ipady=3)

        tk.Label(self, text="Opción Correcta (La que otorga el oro):", bg="#0f111a", fg="#00ffcc", font=("Arial", 9, "bold")).pack(anchor="w", padx=30)
        self.entry_corr = tk.Entry(self, font=("Arial", 10), bg="#181b28", fg="#00ffcc", bd=1, relief="solid", insertbackground="#00ffcc")
        self.entry_corr.pack(fill="x", padx=30, pady=(2, 10), ipady=3)

        tk.Label(self, text="Opción Incorrecta 1:", bg="#0f111a", fg="#ff3366", font=("Arial", 9)).pack(anchor="w", padx=30)
        self.entry_inc1 = tk.Entry(self, font=("Arial", 10), bg="#181b28", fg="white", bd=1, relief="solid", insertbackground="white")
        self.entry_inc1.pack(fill="x", padx=30, pady=(2, 8), ipady=3)

        tk.Label(self, text="Opción Incorrecta 2:", bg="#0f111a", fg="#ff3366", font=("Arial", 9)).pack(anchor="w", padx=30)
        self.entry_inc2 = tk.Entry(self, font=("Arial", 10), bg="#181b28", fg="white", bd=1, relief="solid", insertbackground="white")
        self.entry_inc2.pack(fill="x", padx=30, pady=(2, 8), ipady=3)

        tk.Label(self, text="Opción Incorrecta 3:", bg="#0f111a", fg="#ff3366", font=("Arial", 9)).pack(anchor="w", padx=30)
        self.entry_inc3 = tk.Entry(self, font=("Arial", 10), bg="#181b28", fg="white", bd=1, relief="solid", insertbackground="white")
        self.entry_inc3.pack(fill="x", padx=30, pady=(2, 15), ipady=3)

        btn_guardar = tk.Button(
            self, text="💾 SELLAR EN LOS PERGAMINOS",
            font=("Courier New", 10, "bold"), bg="#00ffcc", fg="#0f111a",
            bd=0, cursor="hand2", command=self.procesar_guardado
        )
        btn_guardar.pack(fill="x", padx=30, pady=10, ipady=6)

    def procesar_guardado(self):
        preg = self.entry_preg.get().strip()
        corr = self.entry_corr.get().strip()
        i1 = self.entry_inc1.get().strip()
        i2 = self.entry_inc2.get().strip()
        i3 = self.entry_inc3.get().strip()

        if not all([preg, corr, i1, i2, i3]):
            messagebox.showwarning("Campos incompletos", "Por favor, llena todos los campos de texto para poder guardar la pregunta.")
            return

        nueva_pregunta = {
            "pregunta": preg,
            "opciones": [corr, i1, i2, i3],
            "correcta": corr,
            "dificultad": "Personalizado"
        }
        
        self.al_guardar_callback(nueva_pregunta)
        self.destroy()

# ============================================================
# VENTANA DE BIENVENIDA (PORTADA)
# ============================================================
class VentanaBienvenida(tk.Toplevel):
    def __init__(self, al_terminar):
        super().__init__()
        self.al_terminar = al_terminar
        self.title("Pomodoro Quest - ¡Bienvenido!")
        self.ancho_ventana = 380
        self.alto_ventana = 640
        self.withdraw()
        
        ancho_pantalla = self.winfo_screenwidth()
        alto_pantalla = self.winfo_screenheight()
        pos_x = int((ancho_pantalla / 2) - (self.ancho_ventana / 2))
        pos_y = int((alto_pantalla / 2) - (self.alto_ventana / 2))
        self.geometry(f"{self.ancho_ventana}x{self.alto_ventana}+{pos_x}+{pos_y}")
        self.resizable(False, False)
        self.deiconify()

        self.canvas = tk.Canvas(self, width=self.ancho_ventana, height=self.alto_ventana, bg="#0b1326", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        imagen_cargada = False
        if HAS_PIL and os.path.exists("portada.jpg"):
            try:
                img = PILImage.open("portada.jpg")
                img = img.resize((self.ancho_ventana, self.alto_ventana), PILImage.Resampling.LANCZOS)
                self.photo = ImageTk.PhotoImage(img)
                self.canvas.create_image(self.ancho_ventana // 2, self.alto_ventana // 2, image=self.photo, anchor="center")
                imagen_cargada = True
            except Exception as e:
                print(f"Error al cargar la imagen: {e}")

        if not imagen_cargada:
            self.mostrar_diseno_alternativo()

        self.btn_empezar = tk.Button(
            self, text="Empezar ahora",
            font=("Arial", 12, "bold"), bg="#23426b", fg="white",
            activebackground="#1d3557", activeforeground="white",
            bd=0, cursor="hand2", command=self.avanzar
        )
        self.canvas.create_window(190, 545, window=self.btn_empezar, width=285, height=45)

    def mostrar_diseno_alternativo(self):
        self.canvas.create_text(190, 150, text="¡Bienvenido!", font=("Georgia", 24, "bold"), fill="white", justify="center")
        self.canvas.create_text(190, 200, text="Menos ruido, más enfoque.", font=("Arial", 12, "italic"), fill="#a0a0c0", justify="center")

    def avanzar(self):
        self.withdraw()
        self.destroy()
        self.al_terminar()

# ============================================================
# VENTANA DE LOGIN (ESTILO RPG)
# ============================================================
class VentanaLogin(tk.Tk):
    def __init__(self, on_login_success):
        super().__init__()
        self.on_login_success = on_login_success
        self.title("Pomodoro Quest - Acceso")
        self.ancho_login = 380
        self.alto_login = 420
        
        ancho_pantalla = self.winfo_screenwidth()
        alto_pantalla = self.winfo_screenheight()
        pos_x = int((ancho_pantalla / 2) - (self.ancho_login / 2))
        pos_y = int((alto_pantalla / 2) - (self.alto_login / 2))
        self.geometry(f"{self.ancho_login}x{self.alto_login}+{pos_x}+{pos_y}")
        self.configure(bg="#0f111a")
        self.resizable(False, False)
        self.withdraw()
        self.mostrar_bienvenida()

    def mostrar_bienvenida(self):
        self.bienvenida = VentanaBienvenida(al_terminar=self.revelar_login)

    def revelar_login(self):
        self.deiconify()
        self.crear_interfaz()

    def crear_interfaz(self):
        tk.Label(self, text="⚔️ ACCESO AL REINO ⚔️", font=("Courier New", 16, "bold"), bg="#0f111a", fg="#ffcc00").pack(pady=(30, 5))
        tk.Label(self, text="━━━━━━━━━ 🛡️ ━━━━━━━━━", font=("Arial", 10), bg="#0f111a", fg="#3d445c").pack(pady=(0, 15))

        tk.Label(self, text="👤 NOMBRE DEL HÉROE", bg="#0f111a", fg="#8c9fc2", font=("Courier New", 10, "bold")).pack(anchor="w", padx=45)
        self.entry_user = tk.Entry(self, width=26, font=("Consolas", 12), bg="#181b28", fg="#00ffcc", insertbackground="#00ffcc", bd=1, relief="solid", highlightthickness=1, highlightbackground="#2a2f45", highlightcolor="#00ffcc")
        self.entry_user.pack(pady=(5, 15), ipady=5)

        tk.Label(self, text="🔑 PALABRA CLAVE", bg="#0f111a", fg="#8c9fc2", font=("Courier New", 10, "bold")).pack(anchor="w", padx=45)
        self.entry_pass = tk.Entry(self, show="*", width=26, font=("Consolas", 12), bg="#181b28", fg="#00ffcc", insertbackground="#00ffcc", bd=1, relief="solid", highlightthickness=1, highlightbackground="#2a2f45", highlightcolor="#00ffcc")
        self.entry_pass.pack(pady=(5, 25), ipady=5)

        self.btn_entrar = tk.Button(self, text="⚔️ ENTRAR A LA MISIÓN ⚔️", command=self.entrar_app, font=("Courier New", 11, "bold"), bg="#ffcc00", fg="#0f111a", activebackground="#cca300", activeforeground="#0f111a", bd=0, cursor="hand2", padx=15, pady=10)
        self.btn_entrar.pack(pady=10)
        self.btn_entrar.bind("<Enter>", self.al_entrar_mouse)
        self.btn_entrar.bind("<Leave>", self.al_salir_mouse)

    def al_entrar_mouse(self, event):
        self.btn_entrar.config(bg="#00ff99", fg="#0f111a")

    def al_salir_mouse(self, event):
        self.btn_entrar.config(bg="#ffcc00", fg="#0f111a")

    def entrar_app(self):
        user = self.entry_user.get().strip()
        password = self.entry_pass.get().strip()
        
        if not user or not password:
            messagebox.showwarning("Campos Vacíos", "¡Héroe! No puedes dejar las credenciales vacías.")
            return

        credenciales = {}
        if os.path.exists("usuarios.json"):
            with open("usuarios.json", "r") as f:
                try: credenciales = json.load(f)
                except: pass

        if user in credenciales:
            if credenciales[user] == password:
                with open("sesion_activa.json", "w") as f:
                    json.dump({"usuario_actual": user}, f)
                self.withdraw()
                self.destroy()
                self.on_login_success()
            else:
                messagebox.showerror("Error de Acceso", "⚠️ La contraseña no coincide con nuestros pergaminos.\n\nPor favor, verifica tu palabra clave.")
        else:
            credenciales[user] = password
            with open("usuarios.json", "w") as f:
                json.dump(credenciales, f, indent=4)
            with open("sesion_activa.json", "w") as f:
                json.dump({"usuario_actual": user}, f)
            messagebox.showinfo("¡Nuevo Registro!", f"⚔️ Bienvenido al gremio, {user}.\nTu cuenta ha sido creada con éxito.")
            self.withdraw()
            self.destroy()
            self.on_login_success()

# ============================================================
# VENTANA PRINCIPAL (TRES PÁGINAS COMPLETAMENTE ACOPLADAS)
# ============================================================
class VentanaJuego(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pomodoro Quest - Agenda de Campaña")
        self.ancho_juego = 650
        self.alto_juego = 680
        
        ancho_pantalla = self.winfo_screenwidth()
        alto_pantalla = self.winfo_screenheight()
        pos_x = int((ancho_pantalla / 2) - (self.ancho_juego / 2))
        pos_y = int((alto_pantalla / 2) - (self.alto_juego / 2))
        self.geometry(f"{self.ancho_juego}x{self.alto_juego}+{pos_x}+{pos_y}")
        self.configure(bg="#080a12")
        self.resizable(False, False)
        
        self.banco_preguntas = cargar_banco_preguntas()
        self.cargar_usuario()
        
        self.tiempo_restante = 25 * 60
        self.temporizador_corriendo = False
        self.timer_id = None
        
        self.tema_estudio = ""
        self.respuesta_correcta_actual = ""
        self.preguntas_restantes_sesion = [] 
        
        self.oro = 0
        self.xp = 0
        self.nivel = 1
        
        # Atributos de navegación del calendario virtual
        self.hoy = datetime.now()
        self.ano_actual = self.hoy.year
        self.mes_actual = self.hoy.month

        self.cargar_progreso()
        self.configurar_estilos_pestanas()
        self.crear_interfaz_paginas()

    def cargar_usuario(self):
        self.usuario = "Aventurero"
        if os.path.exists("sesion_activa.json"):
            with open("sesion_activa.json", "r") as f:
                try:
                    data = json.load(f)
                    self.usuario = data.get("usuario_actual", "Aventurero")
                except: pass

    def cargar_progreso(self):
        self.archivo_datos = f"progreso_{self.usuario}.json"
        if os.path.exists(self.archivo_datos):
            with open(self.archivo_datos, "r") as f:
                try:
                    datos = json.load(f)
                    self.oro = datos.get("oro", 0)
                    self.xp = datos.get("xp", 0)
                    self.nivel = datos.get("nivel", 1)
                except: pass

    def guardar_progreso(self):
        with open(self.archivo_datos, "w") as f:
            json.dump({"oro": self.oro, "xp": self.xp, "nivel": self.nivel}, f, indent=4)

    def configurar_estilos_pestanas(self):
        style = ttk.Style()
        style.theme_use('default')
        style.configure("TNotebook", background="#080a12", borderwidth=0)
        style.configure("TNotebook.Tab", 
                        background="#111625", 
                        foreground="#8c9fc2", 
                        font=("Courier New", 10, "bold"), 
                        padding=[12, 6], 
                        borderwidth=1, 
                        relief="flat")
        style.map("TNotebook.Tab",
                  background=[("selected", "#ff3366"), ("active", "#1b223c")],
                  foreground=[("selected", "white"), ("active", "#00ffcc")])

    def crear_interfaz_paginas(self):
        # HEADER DE STATS
        panel_heroe = tk.Frame(self, bg="#111625", bd=1, relief="solid")
        panel_heroe.pack(fill="x", padx=20, pady=(15, 5), ipady=8)

        lbl_avatar = tk.Label(panel_heroe, text="🧙‍♂️", font=("Arial", 28), bg="#111625", fg="#ffcc00")
        lbl_avatar.pack(side="left", padx=(20, 10))

        info_frame = tk.Frame(panel_heroe, bg="#111625")
        info_frame.pack(side="left", fill="both", expand=True)

        self.lbl_nombre = tk.Label(info_frame, text=f"CAMPAMENTO DE: {self.usuario.upper()}", font=("Courier New", 13, "bold"), bg="#111625", fg="white")
        self.lbl_nombre.pack(anchor="w", pady=(2, 2))

        self.lbl_stats = tk.Label(info_frame, text=f"Nivel: {self.nivel} | Experiencia: {self.xp}/100 | Oro Acumulado: 💰 {self.oro}", font=("Courier New", 10), bg="#111625", fg="#00ffcc")
        self.lbl_stats.pack(anchor="w")

        # CONTENEDOR DE PÁGINAS (NOTEBOOK)
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)

        # --------------------------------------------------------
        # PÁGINA 1: DIARIO Y METAS
        # --------------------------------------------------------
        self.pag_izquierda = tk.Frame(self.notebook, bg="#1d1b18", bd=0)
        self.notebook.add(self.pag_izquierda, text=" 📓 DIARIO DE TEMAS ")

        tk.Label(self.pag_izquierda, text="📓 DIARIO DE TEMAS & MISIONES", font=("Courier New", 12, "bold"), bg="#2c2822", fg="#f3e5ab", pady=8).pack(fill="x")

        self.frame_tema_agenda = tk.Frame(self.pag_izquierda, bg="#1d1b18", padx=15, pady=10)
        self.frame_tema_agenda.pack(fill="x")

        tk.Label(self.frame_tema_agenda, text="📖 Tema enfocado actualmente:", font=("Arial", 10, "italic"), bg="#1d1b18", fg="#c2b280").pack(anchor="w")
        self.lbl_tema_activo = tk.Label(
            self.frame_tema_agenda, text="[ Sin tema definido ]\nVe a la pestaña del Templo para iniciar.",
            font=("Georgia", 11, "bold"), bg="#24211d", fg="#ffcc00", bd=1, relief="solid", padx=10, pady=10, justify="center"
        )
        self.lbl_tema_activo.pack(fill="x", pady=5)

        tk.Label(self.pag_izquierda, text="📋 Objetivos del Pergamino:", font=("Arial", 10, "bold"), bg="#1d1b18", fg="#c2b280").pack(anchor="w", padx=15, pady=(10, 2))

        frame_add_task = tk.Frame(self.pag_izquierda, bg="#1d1b18", padx=15)
        frame_add_task.pack(fill="x", pady=2)

        self.entry_mision = tk.Entry(frame_add_task, font=("Arial", 10), bg="#2c2822", fg="white", bd=1, relief="solid", insertbackground="white")
        self.entry_mision.pack(side="left", fill="x", expand=True, ipady=3, padx=(0, 5))

        btn_add = tk.Button(frame_add_task, text="＋", command=self.agregar_mision, bg="#c2b280", fg="black", font=("Arial", 9, "bold"), bd=0, cursor="hand2", padx=10)
        btn_add.pack(side="right")

        self.listbox_misiones = tk.Listbox(self.pag_izquierda, bg="#24211d", fg="#eae3c8", selectbackground="#ffcc00", selectforeground="black", font=("Arial", 10), bd=0, highlightthickness=1, highlightcolor="#ffcc00")
        self.listbox_misiones.pack(fill="both", expand=True, padx=15, pady=(5, 15))

        # --------------------------------------------------------
        # PÁGINA 2: ORÁCULO Y TEMPORIZADOR
        # --------------------------------------------------------
        self.pag_derecha = tk.Frame(self.notebook, bg="#0f1222", bd=0)
        self.notebook.add(self.pag_derecha, text=" 🔮 TEMPLO DEL ENFOQUE ")

        tk.Label(self.pag_derecha, text="🔮 TEMPLO DEL ENFOQUE & ORÁCULO", font=("Courier New", 12, "bold"), bg="#141930", fg="#00ffcc", pady=8).pack(fill="x")

        self.frame_reloj = tk.Frame(self.pag_derecha, bg="#0f1222", pady=10)
        self.frame_reloj.pack(fill="x")

        self.lbl_reloj = tk.Label(self.frame_reloj, text="25:00", font=("Consolas", 42, "bold"), bg="#0f1222", fg="#ff3366")
        self.lbl_reloj.pack()

        self.progreso = ttk.Progressbar(self.frame_reloj, orient="horizontal", length=350, mode="determinate")
        self.progreso.pack(pady=5)
        self.progreso["value"] = 100

        self.frame_botones_timer = tk.Frame(self.frame_reloj, bg="#0f1222")
        self.frame_botones_timer.pack()

        self.btn_accion = tk.Button(self.frame_botones_timer, text="⚔️ INICIAR", command=self.controlar_timer, font=("Courier New", 10, "bold"), bg="#ff3366", fg="white", bd=0, cursor="hand2", padx=10, pady=4)
        self.btn_accion.pack(side="left", padx=5)

        btn_reiniciar = tk.Button(self.frame_botones_timer, text="🔄 REPETIR", command=self.reiniciar_timer, font=("Courier New", 10, "bold"), bg="#2a2f45", fg="#8c9fc2", bd=0, cursor="hand2", padx=10, pady=4)
        btn_reiniciar.pack(side="left", padx=5)

        self.frame_oraculo = tk.LabelFrame(self.pag_derecha, text=" Desafío del Conocimiento ", font=("Courier New", 9, "bold"), bg="#13182b", fg="#ffcc00", bd=1, labelanchor="n")
        self.frame_oraculo.pack(fill="both", expand=True, padx=20, pady=(10, 20))

        self.lbl_pregunta_oraculo = tk.Label(self.frame_oraculo, text="El Oráculo duerme...\nInicia el temporizador para despertar sus acertijos.", font=("Georgia", 11, "italic"), bg="#13182b", fg="#8c9fc2", wraplength=450, justify="center")
        self.lbl_pregunta_oraculo.pack(fill="both", expand=True, padx=15, pady=10)

        self.frame_opciones = tk.Frame(self.frame_oraculo, bg="#13182b")
        self.frame_opciones.pack(fill="x", side="bottom", pady=(0, 15), padx=20)

        self.botones_respuestas = []
        for i in range(4):
            btn = tk.Button(self.frame_opciones, text=f"Opción {i+1}", font=("Arial", 10), bg="#1b223c", fg="#00ffcc", activebackground="#00ffcc", activeforeground="black", bd=1, relief="solid", cursor="hand2", command=lambda idx=i: self.comprobar_respuesta_opcion(idx))
            btn.pack(fill="x", pady=3)
            btn.pack_forget()
            self.botones_respuestas.append(btn)

        # --------------------------------------------------------
        # PÁGINA 3: CALENDARIO DE CAMPAÑA (NUEVA PESTAÑA)
        # --------------------------------------------------------
        self.pag_calendario = tk.Frame(self.notebook, bg="#0d0f18", bd=0)
        self.notebook.add(self.pag_calendario, text=" 📅 CALENDARIO DE CAMPAÑA ")

        tk.Label(self.pag_calendario, text="📅 PERGAMINO DEL TIEMPO & CAMPAÑAS", font=("Courier New", 12, "bold"), bg="#141829", fg="#ffcc00", pady=8).pack(fill="x")

        # Controles de Navegación del Calendario
        frame_nav_cal = tk.Frame(self.pag_calendario, bg="#0d0f18", pady=10)
        frame_nav_cal.pack(fill="x")

        btn_prev_mes = tk.Button(frame_nav_cal, text="◀ Anterior", font=("Courier New", 9, "bold"), bg="#1b223c", fg="#00ffcc", bd=0, cursor="hand2", command=self.mes_anterior)
        btn_prev_mes.pack(side="left", padx=20)

        self.lbl_mes_ano = tk.Label(frame_nav_cal, text="", font=("Courier New", 12, "bold"), bg="#0d0f18", fg="white", width=20)
        self.lbl_mes_ano.pack(side="left", expand=True)

        btn_next_mes = tk.Button(frame_nav_cal, text="Siguiente ▶", font=("Courier New", 9, "bold"), bg="#1b223c", fg="#00ffcc", bd=0, cursor="hand2", command=self.mes_siguiente)
        btn_next_mes.pack(side="right", padx=20)

        # Contenedor para la matriz de días
        self.frame_dias_cal = tk.Frame(self.pag_calendario, bg="#0d0f18", padx=20)
        self.frame_dias_cal.pack(fill="both", expand=True, pady=5)

        self.renderizar_calendario()

    # ============================================================
    # LÓGICA Y RENDERIZADO DEL CALENDARIO DINÁMICO
    # ============================================================
    def renderizar_calendario(self):
        # Limpiar widgets antiguos en la cuadrícula
        for widget in self.frame_dias_cal.winfo_children():
            widget.destroy()

        meses_es = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        self.lbl_mes_ano.config(text=f"{meses_es[self.mes_actual - 1].upper()} {self.ano_actual}")

        # Cabecera de días de la semana
        dias_semana = ["LU", "MA", "MI", "JU", "VI", "SÁ", "DO"]
        for col, dia in enumerate(dias_semana):
            lbl_dia_sem = tk.Label(self.frame_dias_cal, text=dia, font=("Courier New", 10, "bold"), bg="#0d0f18", fg="#8c9fc2", pady=5)
            lbl_dia_sem.grid(row=0, column=col, sticky="nsew")

        # Configurar proporciones equilibradas de las columnas
        for i in range(7):
            self.frame_dias_cal.grid_columnconfigure(i, weight=1, uniform="equal")

        # Obtener la matriz de días del mes
        cal = calendar.Calendar(firstweekday=0)
        matriz_mes = cal.monthdayscalendar(self.ano_actual, self.mes_actual)

        fila = 1
        for sem in matriz_mes:
            # Forzar alto regular de filas
            self.frame_dias_cal.grid_rowconfigure(fila, weight=1, uniform="equal")
            for col, num_dia in enumerate(sem):
                if num_dia == 0:
                    # Celda vacía para días fuera del mes actual
                    lbl_vacio = tk.Label(self.frame_dias_cal, text="", bg="#090a10", bd=1, relief="solid", fg="#2a2f45")
                    lbl_vacio.grid(row=fila, column=col, sticky="nsew", padx=2, pady=2)
                else:
                    # Determinar si es el día de hoy real
                    es_hoy = (self.ano_actual == self.hoy.year and self.mes_actual == self.hoy.month and num_dia == self.hoy.day)
                    
                    bg_color = "#ff3366" if es_hoy else "#151a2e"
                    fg_color = "white" if es_hoy else "#00ffcc"
                    font_style = ("Courier New", 11, "bold") if es_hoy else ("Arial", 10, "bold")
                    relief_type = "raised" if es_hoy else "solid"

                    # Botón interactivo para cada día de la campaña
                    btn_dia = tk.Button(
                        self.frame_dias_cal, text=str(num_dia), font=font_style, 
                        bg=bg_color, fg=fg_color, bd=1, relief=relief_type,
                        activebackground="#00ffcc", activeforeground="black", cursor="hand2",
                        command=lambda d=num_dia: self.mostrar_info_dia(d)
                    )
                    btn_dia.grid(row=fila, column=col, sticky="nsew", padx=2, pady=2)
            fila += 1

    def mes_anterior(self):
        self.mes_actual -= 1
        if self.mes_actual < 1:
            self.mes_actual = 12
            self.ano_actual -= 1
        self.renderizar_calendario()

    def mes_next(self): # Alias para mantener compatibilidad si se requiere
        self.mes_siguiente()

    def mes_siguiente(self):
        self.mes_actual += 1
        if self.mes_actual > 12:
            self.mes_actual = 1
            self.ano_actual += 1
        self.renderizar_calendario()

    def mostrar_info_dia(self, dia):
        messagebox.showinfo(
            "📜 Registro del Reino", 
            f"📅 Fecha Seleccionada: {dia}/{self.mes_actual}/{self.ano_actual}\n\n"
            f"⚔️ Estado: Campaña Activa.\n"
            f"Completa tus Pomodoros hoy para consolidar tu conocimiento en el gremio."
        )

    # ============================================================
    # CONTROL DE PREGUNTAS (ESTÁTICO)
    # ============================================================
    def lanzar_pregunta_en_tiempo_real(self):
        tema_activo = self.tema_estudio
        if tema_activo not in self.banco_preguntas: return

        if self.respuesta_correcta_actual:
            return

        if not self.preguntas_restantes_sesion:
            preguntas_totales = self.banco_preguntas[tema_activo]
            if not preguntas_totales:
                self.lbl_pregunta_oraculo.config(text="⚠️ No hay preguntas registradas en este tema todavía.\nUsa un tema con preguntas.", font=("Georgia", 11, "bold"), fg="#ff3366")
                return
            self.preguntas_restantes_sesion = list(preguntas_totales)
            random.shuffle(self.preguntas_restantes_sesion)

        pregunta_seleccionada = self.preguntas_restantes_sesion.pop(0)
        
        pregunta_final = f"[{pregunta_seleccionada.get('dificultad', 'Personalizado')}] — {pregunta_seleccionada['pregunta']}"
        self.respuesta_correcta_actual = pregunta_seleccionada["correcta"]

        respuestas = list(pregunta_seleccionada["opciones"])
        random.shuffle(respuestas)

        self.lbl_pregunta_oraculo.config(text=pregunta_final, font=("Georgia", 11, "bold"), fg="#ffcc00")

        for btn in self.botones_respuestas:
            btn.pack_forget()

        for idx, opcion in enumerate(respuestas):
            if idx < len(self.botones_respuestas):
                btn = self.botones_respuestas[idx]
                btn.config(text=opcion, state="normal", bg="#1b223c", fg="#00ffcc")
                btn.pack(fill="x", pady=3)

    def comprobar_respuesta_opcion(self, indice_boton):
        boton_presionado = self.botones_respuestas[indice_boton]
        respuesta_usuario = boton_presionado.cget("text")
        
        if respuesta_usuario == self.respuesta_correcta_actual:
            self.ganar_bonus_pregunta()
            self.lbl_pregunta_oraculo.config(text=f"🔮 ¡Extraordinario!\nHas demostrado dominio en: '{self.tema_estudio}'.\n\nEl oráculo esperará en silencio tu próximo ciclo de estudio.", font=("Georgia", 11, "italic"), fg="#00ffcc")
        else:
            messagebox.showerror("❌ ACERTIJO FALLIDO", f"El Oráculo sacude la cabeza.\n\nLa respuesta correcta esperada era:\n📌 \"{self.respuesta_correcta_actual}\"")
            self.lbl_pregunta_oraculo.config(text="🔮 Fallaste el acertijo...\nNo pierdas el enfoque, continúa con tu sesión de estudio.", font=("Georgia", 11, "italic"), fg="#ff3366")

        self.respuesta_correcta_actual = ""
        for btn in self.botones_respuestas:
            btn.pack_forget()

    def ganar_bonus_pregunta(self):
        bonus_oro = 15
        bonus_xp = 20
        self.oro += bonus_oro
        self.xp += bonus_xp
        
        subio_nivel = False
        while self.xp >= 100:
            self.nivel += 1
            self.xp -= 100
            subio_nivel = True
            
        self.guardar_progreso()
        self.lbl_stats.config(text=f"Nivel: {self.nivel} | Experiencia: {self.xp}/100 | Oro Acumulado: 💰 {self.oro}")
        
        msg = f"✨ ¡ORÁCULO SATISFECHO! ✨\n\nTu rapidez mental te otorga:\n💰 +{bonus_oro} Monedas de Oro\n✨ +{bonus_xp} Puntos de Experiencia"
        if subio_nivel:
            msg += f"\n\n🔥 ¡¡SUBISTE AL NIVEL {self.nivel}!! Tu estatus mental asciende."
        messagebox.showinfo("🔮 Éxito", msg)

    # ==========================================
    # CONTROLADORES POMODORO
    # ==========================================
    def controlar_timer(self):
        if self.temporizador_corriendo:
            self.pausar_timer()
        else:
            if not self.tema_estudio:
                lista_materias = "\n".join([f"• {key}" for key in self.banco_preguntas.keys()])
                mensaje_seleccion = f"Escribe la materia que deseas estudiar:\n\nMaterias Existentes:\n{lista_materias}"
                
                tema = simpledialog.askstring("🎯 Misión de Estudio", mensaje_seleccion)
                if not tema or not tema.strip():
                    messagebox.showwarning("Aviso", "¡Debes ingresar o elegir un tema válido para iniciar la sesión!")
                    return
                
                tema_limpio = tema.strip()
                
                tema_encontrado = None
                for k in self.banco_preguntas.keys():
                    if k.lower() == tema_limpio.lower():
                        tema_encontrado = k
                        break

                if not tema_encontrado:
                    respuesta = messagebox.askyesno("Nuevo Tema Detectado", f"El tema '{tema_limpio}' no existe en la biblioteca.\n¿Deseas fundar esta materia y añadirle su primera pregunta?")
                    if respuesta:
                        FormularioNuevaPregunta(self, tema_limpio, lambda nueva_preg: self.registrar_nuevo_tema(tema_limpio, nueva_preg))
                        return
                    else: return
                
                self.tema_estudio = tema_encontrado
                self.preguntas_restantes_sesion = []
                self.lbl_tema_activo.config(text=f"📖 {self.tema_estudio.upper()}")
                self.iniciar_timer()
                self.lanzar_pregunta_en_tiempo_real()
            else:
                self.iniciar_timer()

    def registrar_nuevo_tema(self, tema, nueva_pregunta):
        self.banco_preguntas[tema] = [nueva_pregunta]
        guardar_banco_preguntas(self.banco_preguntas)
        
        messagebox.showinfo("¡Felicidades!", f"Has creado la materia '{tema}' con éxito.\n¡Héroe, ahora puedes iniciar la simulación!")
        self.tema_estudio = tema
        self.preguntas_restantes_sesion = [] 
        self.lbl_tema_activo.config(text=f"📖 {self.tema_estudio.upper()}")
        
        self.iniciar_timer()
        self.lanzar_pregunta_en_tiempo_real()

    def iniciar_timer(self):
        self.temporizador_corriendo = True
        self.btn_accion.config(text="⏸ PAUSAR", bg="#ffcc00", fg="#0c0f1d")
        self.lbl_reloj.config(fg="#00ffcc")
        self.bucle_timer()

    def pausar_timer(self):
        self.temporizador_corriendo = False
        self.btn_accion.config(text="⚔️ REANUDAR", bg="#ff3366", fg="white")
        self.lbl_reloj.config(fg="#ffcc00")
        if self.timer_id: self.after_cancel(self.timer_id)

    def reiniciar_timer(self):
        self.pausar_timer()
        self.tiempo_restante = 25 * 60
        self.tema_estudio = ""
        self.respuesta_correcta_actual = ""
        self.preguntas_restantes_sesion = []
        self.lbl_tema_activo.config(text="[ Sin tema definido ]\nVe a la pestaña del Templo para iniciar.")
        self.lbl_pregunta_oraculo.config(text="El Oráculo duerme...\nInicia el temporizador para despertar sus acertijos.", font=("Georgia", 11, "italic"), fg="#8c9fc2")
        for btn in self.botones_respuestas: btn.pack_forget()
        self.actualizar_pantalla_reloj()
        self.progreso["value"] = 100
        self.btn_accion.config(text="⚔️ INICIAR", bg="#ff3366", fg="white")
        self.lbl_reloj.config(fg="#ff3366")

    def bucle_timer(self):
        if self.tiempo_restante > 0:
            self.tiempo_restante -= 1
            self.actualizar_pantalla_reloj()
            porcentaje = (self.tiempo_restante / (25 * 60)) * 100
            self.progreso["value"] = porcentaje
            
            if not self.respuesta_correcta_actual and self.tema_estudio:
                self.lanzar_pregunta_en_tiempo_real()
                
            self.timer_id = self.after(1000, self.bucle_timer)
        else:
            self.temporizador_corriendo = False
            self.recompensar_heroe()

    def actualizar_pantalla_reloj(self):
        minutos = self.tiempo_restante // 60
        segundos = self.tiempo_restante % 60
        self.lbl_reloj.config(text=f"{minutos:02d}:{segundos:02d}")

    def recompensar_heroe(self):
        recompensa_oro = 30
        recompensa_xp = 40
        self.xp += recompensa_xp
        self.oro += recompensa_oro
        
        subio_nivel = False
        while self.xp >= 100:
            self.nivel += 1
            self.xp -= 100
            subio_nivel = True
            
        self.guardar_progreso()
        self.lbl_stats.config(text=f"Nivel: {self.nivel} | Experiencia: {self.xp}/100 | Oro Acumulado: 💰 {self.oro}")
        
        mensaje = f"🏆 ¡HAS COMPLETADO TU BATALLA EN LA AGENDA! 🏆\n\nHas asimilado el tema correctamente:\n💰 +{recompensa_oro} Monedas de Oro\n✨ +{recompensa_xp} Puntos de Experiencia"
        if subio_nivel:
            mensaje += f"\n\n🔥 ¡¡SUBISTE AL NIVEL {self.nivel}!! Tu estatus de sabio aumenta."
        messagebox.showinfo("¡Misión Cumplida!", mensaje)
        self.reiniciar_timer()

    def agregar_mision(self):
        mision = self.entry_mision.get().strip()
        if mision:
            self.listbox_misiones.insert(tk.END, f"📜 {mision}")
            self.entry_mision.delete(0, tk.END)
        else:
            messagebox.showwarning("Aviso", "No puedes añadir una hoja en blanco a la agenda.")

if __name__ == "__main__":
    def iniciar_juego_principal():
        VentanaJuego().mainloop()
        
    app = VentanaLogin(on_login_success=iniciar_juego_principal)
    app.mainloop()