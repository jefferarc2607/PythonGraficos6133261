import customtkinter as ctk
import tkinter as tk
from datetime import datetime
import threading
import requests

# Ajustamos la interfaz para que sea oscura y moderna
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

class RastreadorCriptoAvanzado(ctk.CTk):
    # Enlace de la base de datos pública de precios cripto
    API = "https://api.coingecko.com/api/v3/simple/price"
    MONEDAS = {"Bitcoin": "bitcoin", "Ethereum": "ethereum",
               "Solana": "solana", "Cardano": "cardano", "Dogecoin": "dogecoin"}

    def __init__(self):
        super().__init__()
        self.title("₿ Cyber Crypto Tracker - El Salvador USD")
        self.geometry("550x710") # Le damos más altura para que quepa la gráfica abajo

        # Aquí guardaremos los precios que vayan llegando para armar la gráfica
        self.historial_precios = []
        self.moneda_actual = "Bitcoin"

        # Título principal de la pantalla
        ctk.CTkLabel(self, text="₿ Panel de Control Cripto",
                     font=ctk.CTkFont(size=24, weight="bold")).pack(pady=15)

        # Menú desplegable para elegir qué moneda ver
        self.selector = ctk.CTkComboBox(self, values=list(self.MONEDAS),
                                        width=250, height=38,
                                        command=self.cambio_de_moneda)
        self.selector.set("Bitcoin")
        self.selector.pack(pady=5)

        # Pantalla gigante para ver el precio en dólares (USD)
        self.precio = ctk.CTkLabel(self, text="$ --- USD",
                                   font=ctk.CTkFont(size=42, weight="bold"),
                                   text_color="#4ade80")
        self.precio.pack(pady=15)

        # Texto que dice el porcentaje que subió o bajó en las últimas 24 horas
        self.cambio = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=16))
        self.cambio.pack(pady=2)

        # Relojito que nos avisa cuándo se actualizó y cuándo viene la próxima revisión
        self.hora = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=12), text_color="gray")
        self.hora.pack(pady=2)

        # --- SECCIÓN DEL CANVAS PARA EL RETO EXTRA ---
        # Letrero guía para la gráfica
        ctk.CTkLabel(self, text="Historial en tiempo real (Últimos cambios):", 
                     font=ctk.CTkFont(size=13, weight="bold"), text_color="#22d3ee").pack(pady=(15, 5))
        
        # El Canvas: una pizarra negra interactiva para dibujar líneas personalizadas
        self.canvas_grafica = tk.Canvas(self, width=480, height=180, 
                                        bg="#06060c", highlightthickness=1, 
                                        highlightbackground="#1f2336")
        self.canvas_grafica.pack(pady=5)

        # Botón manual por si el usuario es impaciente y no quiere esperar los 30 segundos
        ctk.CTkButton(self, text="🔄 Actualizar Ahora", width=180, height=38,
                      command=self.consultar).pack(pady=20)

        # Hacemos la primera descarga automática nada más abrir la app
        self.consultar()

    def cambio_de_moneda(self, seleccion):
        # Si el usuario cambia de moneda (ej: de Bitcoin a Solana), borramos 
        # el historial anterior para no mezclar precios diferentes en la misma gráfica
        self.moneda_actual = seleccion
        self.historial_precios = []
        self.canvas_grafica.delete("all") # Borramos los dibujos del Canvas
        self.consultar()

    def consultar(self):
        self.precio.configure(text="Conectando...")
        # Usamos un "hilo" (un clon invisible del programa) para que viaje a internet 
        # a traer los datos en segundo plano sin congelar o trabar tu ventana
        threading.Thread(target=self._descargar, daemon=True).start()

    def _descargar(self):
        id_moneda = self.MONEDAS[self.moneda_actual]
        # Pedimos el precio en dólares (usd) y el cambio de las últimas 24 horas
        parametros = {"ids": id_moneda, "vs_currencies": "usd", "include_24hr_change": "true"}
        try:
            # Mandamos la solicitud por internet
            datos = requests.get(self.API, params=parametros, timeout=10).json()
            precio_usd = datos[id_moneda]["usd"]
            cambio_24h = datos[id_moneda]["usd_24h_change"]
            
            # Si todo sale bien, mandamos los datos de vuelta al diseño visual
            self.after(0, lambda: self._mostrar(precio_usd, cambio_24h))
        except Exception:
            # Si falla el internet, activa el mensaje de error
            self.after(0, self._error)

    def _mostrar(self, precio, cambio):
        # Mostramos el precio formateado con comas de miles y el texto de USD
        self.precio.configure(text=f"${precio:,.2f} USD")
        
        # Si el precio subió se pinta verde, si bajó se pone rojo/fucsia
        if cambio >= 0:
            self.cambio.configure(text=f"▲ +{cambio:.2f}% (24h)", text_color="#4ade80")
        else:
            self.cambio.configure(text=f"▼ {cambio:.2f}% (24h)", text_color="#ff2d78")
            
        self.hora.configure(text=f"Revisado: {datetime.now():%H:%M:%S} | Siguiente actualización: en 30s")

        # --- MANEJO DEL HISTORIAL (RETO EXTRA) ---
        # Guardamos el precio recién descargado en nuestra lista de memoria
        self.historial_precios.append(precio)
        # Para que la gráfica no se sature, si guardamos más de 15 precios, borramos el más viejo
        if len(self.historial_precios) > 15:
            self.historial_precios.pop(0)

        # Llamamos a la función que dibuja las líneas basándose en la lista de precios
        self.dibujar_grafica()

        # --- RETO EXTRA: REPETIR CADA 30 SEGUNDOS ---
        # Apagamos alarmas viejas por seguridad y creamos una nueva para dentro de 30 segundos (30,000 ms)
        if hasattr(self, '_temporizador_id'):
            self.after_cancel(self._temporizador_id)
        self._temporizador_id = self.after(30000, self.consultar)

    def dibujar_grafica(self):
        # Borramos las líneas viejas del pizarrón para dibujar las nuevas posiciones
        self.canvas_grafica.delete("all")
        
        # Si solo tenemos un precio guardado, no se puede trazar una línea, así que ponemos un texto de espera
        if len(self.historial_precios) < 2:
            self.canvas_grafica.create_text(240, 90, text="Esperando más datos para dibujar...", 
                                            fill="gray", font=("Segoe UI", 11))
            return

        # Matemáticas sencillas para ajustar los precios al tamaño del Canvas (180 píxeles de alto)
        min_p = min(self.historial_precios)
        max_p = max(self.historial_precios)
        rango = max_p - min_p if max_p != min_p else 1

        ancho_canvas = 480
        alto_canvas = 180
        margen = 25 # Espacio para que las líneas no toquen los bordes de la caja

        # Calculamos la separación horizontal entre cada punto guardado
        separacion_x = ancho_canvas / (len(self.historial_precios) - 1)
        puntos_coordenadas = []

        # Convertimos cada precio en una coordenada X y Y matemática en la pantalla
        for indice, precio_hist in enumerate(self.historial_precios):
            x = indice * separacion_x
            # Invertimos el eje Y porque en programación las pantallas empiezan en 0 arriba y crecen hacia abajo
            proporcion = (precio_hist - min_p) / rango
            y = alto_canvas - (proporcion * (alto_canvas - (margen * 2)) + margen)
            puntos_coordenadas.append((x, y))

        # Dibujamos unas líneas punteadas de fondo estilo radar tecnológico
        for i in range(1, 4):
            y_linea = (alto_canvas / 4) * i
            self.canvas_grafica.create_line(0, y_linea, ancho_canvas, y_linea, fill="#141422", dash=(4, 4))

        # Unimos todos los puntos guardados haciendo líneas celestes brillantes
        for i in range(len(puntos_coordenadas) - 1):
            x1, y1 = puntos_coordenadas[i]
            x2, y2 = puntos_coordenadas[i+1]
            # Trazamos la línea principal con un grosor de 3 píxeles
            self.canvas_grafica.create_line(x1, y1, x2, y2, fill="#22d3ee", width=3)
            # Dibujamos un pequeño círculo blanco decorativo en cada nodo
            self.canvas_grafica.create_oval(x2-3, y2-3, x2+3, y2+3, fill="#ffffff", outline="#22d3ee")

    def _error(self):
        self.precio.configure(text="Error de Red ❌")
        self.cambio.configure(text="Sin internet o servidor ocupado", text_color="#ff2d78")
        # Si falla internet, programa un reintento rápido automático en 10 segundos
        self._temporizador_id = self.after(10000, self.consultar)

if __name__ == "__main__":
    RastreadorCriptoAvanzado().mainloop()