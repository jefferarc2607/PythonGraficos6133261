import customtkinter as ctk
from tkinter import filedialog, colorchooser
import qrcode
from PIL import Image, ImageTk
import os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class GeneradorQRPro(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("⚡ Cyber QR Studio - Personalizado")
        self.geometry("520x720")

        # Variables para guardar las rutas y configuraciones
        self.ruta_logo = None
        self.color_qr_hex = "#22d3ee"  # Color por defecto: Celeste Cyber
        self.imagen_pil_final = None   # Guardará la imagen real lista para guardar

        # Título de la App
        ctk.CTkLabel(self, text="⚡ Generador de QR Corporativo", 
                     font=ctk.CTkFont(size=23, weight="bold")).pack(pady=15)

        # 1. Caja de texto para el enlace o datos
        ctk.CTkLabel(self, text="Introduce el enlace o texto:", font=ctk.CTkFont(size=14)).pack(pady=2)
        self.entrada_texto = ctk.CTkEntry(self, width=400, height=35, 
                                          placeholder_text="https://github.com/tu-usuario")
        self.entrada_texto.pack(pady=5)

        # Marco para las opciones de personalización (Reto Extra)
        marco_opciones = ctk.CTkFrame(self)
        marco_opciones.pack(pady=10, padx=20, fill="x")

        # Botón 1: Selector de Color
        self.btn_color = ctk.CTkButton(marco_opciones, text="🎨 Elegir Color QR", 
                                       fg_color=self.color_qr_hex, text_color="#000000",
                                       hover_color="#0e7490", command=self.seleccionar_color)
        self.btn_color.grid(row=0, column=0, padx=15, pady=15, sticky="ew")

        # Botón 2: Selector de Logo
        self.btn_logo = ctk.CTkButton(marco_opciones, text="🖼️ Cargar Logo Centro", 
                                      fg_color="#1f2336", hover_color="#2d3149",
                                      command=self.seleccionar_logo)
        self.btn_logo.grid(row=0, column=1, padx=15, pady=15, sticky="ew")
        
        marco_opciones.grid_columnconfigure((0, 1), weight=1)

        # Texto que avisa si se cargó un logo
        self.lbl_info_logo = ctk.CTkLabel(self, text="Sin logo incrustado (QR Estándar)", 
                                          font=ctk.CTkFont(size=12), text_color="gray")
        self.lbl_info_logo.pack(pady=2)

        # Botón principal para procesar y fabricar el QR
        ctk.CTkButton(self, text="⚡ Fabricar QR Personalizado", font=ctk.CTkFont(size=15, weight="bold"),
                      fg_color="#4ade80", text_color="#000000", hover_color="#22c55e", height=40,
                      command=self.generar_qr).pack(pady=15)

        # 2. Lienzo o área de vista previa para ver el QR antes de guardarlo
        self.vista_qr = ctk.CTkLabel(self, text="Tu código QR aparecerá aquí", 
                                     width=250, height=250, fg_color="#0d0d18", corner_radius=8)
        self.vista_qr.pack(pady=10)

        # Botón para guardar el archivo final en la computadora
        self.btn_guardar = ctk.CTkButton(self, text="💾 Guardar Imagen QR", fg_color="#e2e8f0", 
                                         text_color="#000000", hover_color="#cbd5e1", state="disabled",
                                         command=self.guardar_qr)
        self.btn_guardar.pack(pady=15)

    def seleccionar_color(self):
        # Abre la paleta de colores nativa de tu sistema operativo
        color = colorchooser.askcolor(title="Selecciona el color para los módulos del QR")
        if color[1]: # Si el usuario eligió un color y no le dio a cancelar
            self.color_qr_hex = color[1]
            # Pintamos el botón del color elegido para que sirva de muestra de color
            self.btn_color.configure(fg_color=self.color_qr_hex)

    def seleccionar_logo(self):
        # Abre el explorador de archivos para buscar imágenes PNG o JPG
        archivo = filedialog.askopenfilename(
            title="Selecciona el logotipo para el centro",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp")]
        )
        if archivo:
            self.ruta_logo = archivo
            nombre_archivo = os.path.basename(archivo)
            self.lbl_info_logo.configure(text=f"Logo cargado: {nombre_archivo}", text_color="#22d3ee")

    def generar_qr(self):
        texto = self.entrada_texto.get().strip()
        if not texto:
            self.entrada_texto.configure(placeholder_text="⚠️ ¡Introduce un texto primero!")
            return

        # Configuración del motor de QR usando corrección de errores ALTA (H)
        # Esto permite que si tapamos el centro con un logo, el QR se siga leyendo perfectamente
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H, 
            box_size=10,
            border=4,
        )
        qr.add_data(texto)
        qr.make(fit=True)

        # Creamos la imagen base del QR aplicando el color personalizado y fondo negro
        self.imagen_pil_final = qr.make_image(fill_color=self.color_qr_hex, back_color="#06060c").convert('RGB')

        # --- RETO EXTRA: INCRUSTAR LOGO EN EL CENTRO ---
        if self.ruta_logo and os.path.exists(self.ruta_logo):
            try:
                # Abrimos el logo con Pillow
                logo = Image.open(self.ruta_logo)
                
                # Calculamos el tamaño ideal del logo (máximo el 22% del tamaño total del QR)
                ancho_qr, alto_qr = self.imagen_pil_final.size
                tamano_max_logo = int(ancho_qr * 0.22)
                
                # Redimensionamos el logo para que quede perfecto y no dañe el código
                logo.thumbnail((tamano_max_logo, tamano_max_logo), Image.Resampling.LANCZOS)
                
                # Calculamos la posición exacta del centro de la pantalla
                pos_x = (ancho_qr - logo.size[0]) // 2
                pos_y = (alto_qr - logo.size[1]) // 2
                
                # Pegamos el logo encima del código QR de fondo
                self.imagen_pil_final.paste(logo, (pos_x, pos_y))
            except Exception as e:
                self.lbl_info_logo.configure(text=f"Error procesando logo: {e}", text_color="#ff2d78")

        # Redimensionamos la imagen final para mostrarla de muestra en la interfaz gráfica
        imagen_muestra = self.imagen_pil_final.resize((250, 250), Image.Resampling.LANCZOS)
        img_tk = ImageTk.PhotoImage(imagen_muestra)
        
        # Colocamos la foto en la pantalla y guardamos una referencia para que no desaparezca
        self.vista_qr.configure(image=img_tk, text="")
        self.vista_qr._image_ref = img_tk
        
        # Habilitamos el botón de guardar
        self.btn_guardar.configure(state="normal")

    def guardar_qr(self):
        if self.imagen_pil_final:
            # Pregunta al usuario dónde quiere guardar el archivo final en su computadora
            ruta_guardar = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("Imagen PNG", "*.png")],
                title="Guardar tu código QR Personalizado"
            )
            if ruta_guardar:
                self.imagen_pil_final.save(ruta_guardar)
                self.lbl_info_logo.configure(text="¡QR Guardado con éxito! 🎉", text_color="#4ade80")

if __name__ == "__main__":
    app = GeneradorQRPro()
    app.mainloop()