import tkinter as tk
import random

class JuegoSnake:
    # Ajustes iniciales de la pantalla y el tamaño de los cuadritos
    ANCHO, ALTO, CELDA = 600, 400, 20

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("🐍 La Serpiente Veloz")
        self.ventana.resizable(False, False) # No dejamos que estiren la ventana

        # El marcador de puntos de arriba 
        self.marcador = tk.Label(ventana, text="Puntaje: 0  |  Nivel: 1",
                                 font=("Consolas", 16, "bold"),
                                 bg="#06060c", fg="#4ade80")
        self.marcador.pack(fill="x")

        # El lienzo negro donde se dibuja todo el juego
        self.lienzo = tk.Canvas(ventana, width=self.ANCHO, height=self.ALTO,
                                bg="#06060c", highlightthickness=0)
        self.lienzo.pack()

        # Botón de reiniciar que empieza oculto que luego aparece
        self.boton_reiniciar = tk.Button(ventana, text="🔄 Volver a Jugar", 
                                         command=self.reiniciar_juego,
                                         font=("Consolas", 14, "bold"),
                                         bg="#22d3ee", fg="#06060c",
                                         activebackground="#4ade80",
                                         borderwidth=0, cursor="hand2")

        # Conectamos las flechas del teclado para controlar el rumbo
        for tecla in ("Left", "Right", "Up", "Down"):
            self.ventana.bind(f"<{tecla}>", lambda e, t=tecla: self.girar(t))

        # Arrancamos todo por primera vez
        self.iniciar_valores()
        self.actualizar()

    def iniciar_valores(self):
        # Esta función define cómo empieza todo 
        self.puntaje = 0
        self.nivel = 1
        self.velocidad = 120 # Tiempo inicial en milisegundos 
        self.direccion = "Right"
        self.juego_activo = True
        
        # Cuerpo inicial de la serpiente (3 cuadritos)
        self.serpiente = [(100, 100), (80, 100), (60, 100)]
        self.comida = self.nueva_comida()
        
        # Actualizamos el texto de arriba
        self.actualizar_marcador()

    def nueva_comida(self):
        # Elige un lugar random en la cuadrícula para soltar la manzana rosa
        x = random.randint(0, (self.ANCHO - self.CELDA) // self.CELDA) * self.CELDA
        y = random.randint(0, (self.ALTO - self.CELDA) // self.CELDA) * self.CELDA
        return (x, y)

    def girar(self, nueva):
        # Evita que la serpiente se suicide intentando ir hacia atrás directamente
        opuestos = {"Left": "Right", "Right": "Left", "Up": "Down", "Down": "Up"}
        if nueva != opuestos[self.direccion]:
            self.direccion = nueva

    def actualizar_marcador(self):
        self.marcador.config(text=f"Puntaje: {self.puntaje}  |  Nivel: {self.nivel} ⚡")

    def mover(self):
        # Tomamos dónde está la cabeza ahorita
        x, y = self.serpiente[0]
        
        # Calculamos el siguiente paso según la flecha presionada
        if   self.direccion == "Right": x += self.CELDA
        elif self.direccion == "Left":  x -= self.CELDA
        elif self.direccion == "Up":    y -= self.CELDA
        elif self.direccion == "Down":  y += self.CELDA

        nueva_cabeza = (x, y)
        self.serpiente.insert(0, nueva_cabeza) # Agregamos la nueva cabeza al frente

        # ¿Llegamos a donde estaba la comida?
        if nueva_cabeza == self.comida:
            self.puntaje += 10
            
            # Lógica de aceleración cada 50 puntos
            if self.puntaje % 50 == 0:
                self.nivel += 1
                # Le restamos milisegundos para que vaya más rápido (mínimo de 40 para que sea humano jugarlo)
                self.velocidad = max(40, self.velocidad - 15) 
            
            self.actualizar_marcador()
            self.comida = self.nueva_comida() # Ponemos otra manzana
        else:
            self.serpiente.pop() # Si no comió, borramos la cola para simular que camina y no crece de gratis

    def hay_choque(self):
        x, y = self.serpiente[0]
        # ¿Chocó las paredes?
        fuera = x < 0 or x >= self.ANCHO or y < 0 or y >= self.ALTO
        # ¿Se mordió solita?
        se_muerde = self.serpiente[0] in self.serpiente[1:]
        return fuera or se_muerde

    def dibujar(self):
        self.lienzo.delete("all") # Borramos la pantalla vieja para pintar la nueva escena
        
        # Dibujamos la comida 
        cx, cy = self.comida
        self.lienzo.create_oval(cx, cy, cx + self.CELDA, cy + self.CELDA,
                                fill="#ff2d78", outline="")
        
        # Dibujamos a la serpiente cuadro por cuadro
        for i, (x, y) in enumerate(self.serpiente):
            # La cabeza va celeste, el cuerpo verde brillante
            color = "#22d3ee" if i == 0 else "#4ade80"
            self.lienzo.create_rectangle(x, y, x + self.CELDA, y + self.CELDA,
                                         fill=color, outline="#06060c")

    def game_over(self):
        self.juego_activo = False
        # Letrero enorme de derrota en el centro
        self.lienzo.create_text(self.ANCHO // 2, self.ALTO // 2 - 20,
                                text="GAME OVER 💀", fill="#ff2d78",
                                font=("Consolas", 42, "bold"))
        self.lienzo.create_text(self.ANCHO // 2, self.ALTO // 2 + 30,
                                text=f"Llegaste al Nivel {self.nivel} con {self.puntaje} puntos",
                                fill="white", font=("Consolas", 14))
        
        # Hacemos aparecer el botón de reiniciar abajo en la pantalla
        self.boton_reiniciar.pack(pady=10, ipady=5, ipadx=15)

    def reiniciar_juego(self):
        # Escondemos el botón de reiniciar 
        self.boton_reiniciar.pack_forget()
        # Reseteamos los puntos, cuerpo y velocidad de la serpiente
        self.iniciar_valores()
        # Volvemos a encender el motor del juego
        self.actualizar()

    def actualizar(self):
        if self.hay_choque():
            self.game_over()
            return # Frena el bucle porque perdiste
        
        self.mover()
        self.dibujar()
        
        # Se vuelve a llamar a sí mismo usando la velocidad actual (que disminuye cada 50 puntos)
        if self.juego_activo:
            self.ventana.after(self.velocidad, self.actualizar)

if __name__ == "__main__":
    raiz = tk.Tk()
    JuegoSnake(raiz)
    raiz.mainloop()