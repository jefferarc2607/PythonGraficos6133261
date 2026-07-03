import tkinter as tk
from tkinter import scrolledtext
from datetime import datetime
import random
import requests
import threading
import ssl
import socket

class ChatBotIA:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("🤖 ChatBot IA — Conectado a Gemini")
        self.ventana.geometry("460x700")
        self.ventana.configure(bg="#0d0d18")
        
        # ⚠️ TU API KEY AQUÍ - OBTÉNLA EN: https://aistudio.google.com/apikey
        self.API_KEY = "AQ.Ab8RN6Lo3LJ9Qm9zxmt3hZXJGYkzKDk0PSCrH7G_oH15kwPrLQ"  # <--- REEMPLAZA ESTA
        
        # "Cerebro" local del bot
        self.conocimiento_local = {
            ("hola", "buenas", "hey"): ["¡Hola! ¿En qué te ayudo? 😊"],
            ("como estas", "que tal"): ["¡De maravilla! Listo para ayudarte 🚀"],
            ("nombre",): ["Me llamo ChatBot IA, tu asistente con IA 🤖"],
            ("chiste", "broma"): [
                "¿Por qué los programadores prefieren el modo oscuro? Porque la luz atrae a los bugs 🐛😂",
                "Hay 10 tipos de personas: las que saben binario y las que no."
            ],
            ("gracias",): ["¡De nada! 🙌", "¡Para eso estoy! 💪"],
            ("adios", "chao", "bye"): ["¡Hasta luego! 👋", "¡Chao pescao! 🐟"],
        }
        self.por_defecto = ["No entendí eso 🤔 ¿Lo puedes decir de otra forma?"]

        self.historial = []

        # Interfaz mejorada
        self.chat = scrolledtext.ScrolledText(ventana, wrap=tk.WORD, bg="#141422",
                                              fg="#e8ecf5", font=("Segoe UI", 11),
                                              state="disabled", borderwidth=0)
        self.chat.pack(padx=12, pady=12, fill="both", expand=True)

        # Estado y diagnóstico
        self.estado_frame = tk.Frame(ventana, bg="#0d0d18")
        self.estado_frame.pack(pady=(0, 5), fill="x", padx=12)
        
        self.cargando = tk.Label(self.estado_frame, text="", bg="#0d0d18", fg="#a78bfa",
                                 font=("Segoe UI", 10, "italic"))
        self.cargando.pack(side="left")
        
        self.diagnostico_btn = tk.Button(self.estado_frame, text="🔍 Diagnóstico", 
                                         command=self.diagnosticar_conexion,
                                         bg="#1f2336", fg="#a78bfa", 
                                         font=("Segoe UI", 9), cursor="hand2",
                                         relief="flat", padx=10, pady=2)
        self.diagnostico_btn.pack(side="right")

        # Barra de entrada
        barra = tk.Frame(ventana, bg="#0d0d18")
        barra.pack(padx=12, pady=(0, 12), fill="x")

        self.entrada = tk.Entry(barra, font=("Segoe UI", 12),
                                bg="#1f2336", fg="white", insertbackground="white",
                                borderwidth=0)
        self.entrada.pack(side="left", fill="x", expand=True, ipady=9, padx=(0, 6))
        self.entrada.bind("<Return>", self.enviar)

        tk.Button(barra, text="Enviar ➤", command=self.enviar, borderwidth=0,
                  bg="#a78bfa", fg="#0d0d18",
                  font=("Segoe UI", 11, "bold")).pack(side="right", ipadx=8)

        # Mensaje de bienvenida
        self.responder("¡Hola! 🤖 Soy un chatbot con IA (Gemini).")
        self.responder("💡 Escribe lo que quieras y te responderé con IA.")
        self.responder("🔍 Si hay problemas, usa el botón de Diagnóstico.")
        self.responder(f"📌 API Key: {'✅ Configurada' if self.API_KEY != 'TU_API_KEY_AQUI' else '❌ NO CONFIGURADA'}")

    def imprimir(self, autor, texto, emoji="🤖", color=None):
        """Muestra un mensaje en el chat"""
        self.chat.config(state="normal")
        if color:
            self.chat.insert(tk.END, f"\n{emoji} {autor}: ", color)
            self.chat.insert(tk.END, f"{texto}\n")
        else:
            self.chat.insert(tk.END, f"\n{emoji} {autor}: {texto}\n")
        self.chat.config(state="disabled")
        self.chat.see(tk.END)

    def responder(self, texto):
        """El bot responde (desde el hilo principal)"""
        self.imprimir("ChatBot IA", texto, "🤖")

    def pensar_local(self, mensaje):
        """Respuesta local por palabras clave"""
        m = mensaje.lower()
        if "hora" in m:
            return f"Son las {datetime.now():%H:%M} ⏰"
        if "fecha" in m:
            return f"Hoy es {datetime.now():%d/%m/%Y} 📅"
        for claves, respuestas in self.conocimiento_local.items():
            if any(clave in m for clave in claves):
                return random.choice(respuestas)
        return None

    def diagnosticar_conexion(self):
        """Diagnóstico completo de conexión"""
        self.cargando.config(text="🔍 Ejecutando diagnóstico...")
        
        def diagnosticar():
            resultados = []
            
            # 1. Verificar API Key
            if not self.API_KEY or self.API_KEY == "TU_API_KEY_AQUI":
                resultados.append("❌ API Key NO configurada")
            else:
                resultados.append(f"✅ API Key presente (primeros 10 chars: {self.API_KEY[:10]}...)")
            
            # 2. Verificar conexión a Internet (Google)
            try:
                socket.create_connection(("8.8.8.8", 53), timeout=3)
                resultados.append("✅ Conexión a Internet: OK")
            except:
                resultados.append("❌ No hay conexión a Internet")
            
            # 3. Verificar DNS de Google
            try:
                socket.gethostbyname("generativelanguage.googleapis.com")
                resultados.append("✅ DNS de Gemini: OK")
            except:
                resultados.append("❌ DNS de Gemini: FALLÓ - Revisa tu DNS")
            
            # 4. Probar conexión HTTPS a Gemini
            try:
                # Primero probar SSL/TLS
                context = ssl.create_default_context()
                with socket.create_connection(("generativelanguage.googleapis.com", 443), timeout=5) as sock:
                    with context.wrap_socket(sock, server_hostname="generativelanguage.googleapis.com") as ssock:
                        resultados.append("✅ Conexión SSL/TLS a Gemini: OK")
            except Exception as e:
                resultados.append(f"❌ Conexión SSL a Gemini: {str(e)[:80]}")
            
            # 5. Probar la API con una petición mínima (para probar la API key)
            if self.API_KEY and self.API_KEY != "TU_API_KEY_AQUI":
                try:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={self.API_KEY}"
                    resp = requests.get(url, timeout=5)
                    if resp.status_code == 200:
                        resultados.append("✅ API Key válida (autenticación OK)")
                    elif resp.status_code == 403:
                        resultados.append("❌ API Key inválida o sin permisos (Error 403)")
                    else:
                        resultados.append(f"⚠️ Respuesta API inesperada: HTTP {resp.status_code}")
                except Exception as e:
                    resultados.append(f"❌ Error probando API key: {str(e)[:80]}")
            
            # Mostrar resultados
            self.ventana.after(0, lambda: self.mostrar_diagnostico(resultados))
        
        threading.Thread(target=diagnosticar, daemon=True).start()
    
    def mostrar_diagnostico(self, resultados):
        """Muestra los resultados del diagnóstico"""
        self.cargando.config(text="")
        self.imprimir("🔍 DIAGNÓSTICO", "Resultados de la prueba:", "🔧")
        for r in resultados:
            self.imprimir("   ", r, "📊")
        
        # Consejos según los resultados
        if any("❌" in r for r in resultados):
            self.imprimir("💡 SOLUCIÓN", "Revisa los errores arriba.", "🔧")
            self.imprimir("   ", "1. Verifica tu conexión a Internet", "📌")
            self.imprimir("   ", "2. Si estás en un colegio/empresa, pueden bloquear Gemini", "📌")
            self.imprimir("   ", "3. Prueba a cambiar DNS a 8.8.8.8", "📌")
            self.imprimir("   ", "4. Asegúrate que tu API key es correcta", "📌")
        else:
            self.imprimir("✅ TODO OK", "El diagnóstico no encontró problemas.", "🎉")

    def llamar_api_gemini(self, mensaje):
        """Llama a la API de Gemini con mejor manejo de errores"""
        if not self.API_KEY or self.API_KEY == "TU_API_KEY_AQUI":
            self.ventana.after(0, lambda: self.mostrar_respuesta(
                "⚠️ **API Key no configurada.**\n"
                "1. Ve a https://aistudio.google.com/apikey\n"
                "2. Crea una API key gratis\n"
                "3. Pégala en el código donde dice 'TU_API_KEY_AQUI'"
            ))
            return

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={self.API_KEY}"
        
        # Construir el prompt con contexto
        contexto = "\n".join(self.historial[-6:])
        
        prompt = f"""Eres un asistente virtual amigable y útil llamado ChatBot IA. 
Responde de manera clara y concisa. Si te preguntan por programación, da consejos prácticos.

Historial de la conversación:
{contexto}

Usuario: {mensaje}
Asistente:"""

        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }]
        }

        try:
            # Aumentar timeout y agregar headers
            headers = {"Content-Type": "application/json"}
            respuesta = requests.post(url, json=payload, headers=headers, timeout=10)
            
            # Verificar respuesta HTTP
            if respuesta.status_code == 200:
                datos = respuesta.json()
                texto_respuesta = datos["candidates"][0]["content"]["parts"][0]["text"]
                self.ventana.after(0, lambda: self.mostrar_respuesta(texto_respuesta))
            elif respuesta.status_code == 403:
                self.ventana.after(0, lambda: self.mostrar_respuesta(
                    "❌ **API Key inválida o sin permisos.**\n"
                    "Revisa que tu API key sea correcta y que el proyecto esté habilitado.\n"
                    "👉 https://aistudio.google.com/apikey"
                ))
            elif respuesta.status_code == 429:
                self.ventana.after(0, lambda: self.mostrar_respuesta(
                    "⏳ **Demasiadas peticiones.**\n"
                    "La API gratuita tiene límites. Espera unos segundos e intenta de nuevo."
                ))
            elif respuesta.status_code == 404:
                self.ventana.after(0, lambda: self.mostrar_respuesta(
                    "❌ **Modelo no encontrado.**\n"
                    "Verifica que estás usando 'gemini-2.0-flash' o 'gemini-1.5-pro'"
                ))
            else:
                self.ventana.after(0, lambda: self.mostrar_respuesta(
                    f"⚠️ **Error HTTP {respuesta.status_code}**\n{respuesta.text[:200]}"
                ))
                
        except requests.exceptions.Timeout:
            self.ventana.after(0, lambda: self.mostrar_respuesta(
                "⏰ **Tiempo de espera agotado.**\n"
                "La IA tardó demasiado. Probá con un mensaje más corto."
            ))
        except requests.exceptions.ConnectionError:
            self.ventana.after(0, lambda: self.mostrar_respuesta(
                "🔌 **Error de conexión.**\n"
                "No se puede conectar a Internet. Verifica tu red.\n"
                "Usa el botón 🔍 Diagnóstico para más detalles."
            ))
        except requests.exceptions.RequestException as e:
            self.ventana.after(0, lambda: self.mostrar_respuesta(
                f"❌ **Error en la conexión:**\n{str(e)[:150]}\n\n"
                "Usa el botón 🔍 Diagnóstico para identificar el problema."
            ))
        except (KeyError, IndexError) as e:
            self.ventana.after(0, lambda: self.mostrar_respuesta(
                f"⚠️ **La API respondió con formato inesperado.**\n{str(e)}"
            ))
        except Exception as e:
            self.ventana.after(0, lambda: self.mostrar_respuesta(
                f"❌ **Error inesperado:**\n{str(e)[:150]}"
            ))

    def mostrar_respuesta(self, texto):
        """Muestra la respuesta de la IA y oculta el estado de carga"""
        self.cargando.config(text="")
        self.responder(texto)
        self.historial.append(f"Usuario: {self.ultimo_mensaje}")
        self.historial.append(f"IA: {texto}")
        if len(self.historial) > 20:
            self.historial = self.historial[-20:]

    def enviar(self, evento=None):
        mensaje = self.entrada.get().strip()
        if not mensaje:
            return
        
        self.ultimo_mensaje = mensaje
        self.imprimir("Tú", mensaje, "🧑")
        self.entrada.delete(0, tk.END)
        
        self.historial.append(f"Usuario: {mensaje}")
        if len(self.historial) > 20:
            self.historial = self.historial[-20:]

        # Primero verificar si el bot local puede responder
        respuesta_local = self.pensar_local(mensaje)
        if respuesta_local:
            self.responder(respuesta_local)
            self.historial.append(f"IA: {respuesta_local}")
            return

        # Si no, usar la IA
        self.cargando.config(text="🧠 La IA está pensando...")
        threading.Thread(target=self.llamar_api_gemini, args=(mensaje,), daemon=True).start()


if __name__ == "__main__":
    raiz = tk.Tk()
    app = ChatBotIA(raiz)
    raiz.mainloop()