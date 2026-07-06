"""
main.py - Interfaz Gráfica de Genera QR
Usa ttkbootstrap para un diseño moderno y profesional.
"""
import os
import sys
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from PIL import Image, ImageTk

# Agregar la carpeta compiler a la ruta de Python
sys.path.append(os.path.join(os.path.dirname(__file__), 'compiler'))

from lexer import Lexer
from parser import Parser
from semantic import SemanticAnalyzer
from qr_generator import QRGenerator

class GeneraQRApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Genera QR - Compilador Comunitario")
        self.root.geometry("950x700")
        self.root.minsize(800, 600)
        
        self.current_qr_path = None 
        self.qr_image_tk = None     
        
        self.setup_ui()

    def setup_ui(self):
        """Configura toda la interfaz gráfica"""
        # --- Encabezado ---
        header = ttk.Frame(self.root, padding=10)
        header.pack(fill=X)
        ttk.Label(header, text="Genera QR", font=("Helvetica", 22, "bold"), bootstyle="primary").pack(side=LEFT)
        ttk.Label(header, text="Compilador de Códigos QR para la Comunidad", font=("Helvetica", 11)).pack(side=LEFT, padx=15, pady=12)

        # --- Contenedor Principal ---
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=BOTH, expand=True)

        # Lado Izquierdo: Editor de Código
        left_container = ttk.Frame(main_frame, padding=10, bootstyle="secondary border")
        left_container.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 5))
        
        ttk.Label(left_container, text="Código Fuente (.qr)", font=("Helvetica", 11, "bold")).pack(anchor=W, pady=(0, 8))
        
        self.code_text = tk.Text(left_container, wrap="word", font=("Consolas", 11), bg="#f8f9fa", relief="flat")
        self.code_text.pack(fill=BOTH, expand=True)
        self.code_text.insert("1.0", 'QR wifi\n    nombre "Red_Vecinal"\n    password "vecinos2026"\n    seguridad "WPA"\n    guardar "qr_wifi.png"\nFIN_QR')

        # Lado Derecho: Vista Previa del QR
        right_container = ttk.Frame(main_frame, padding=10, bootstyle="secondary border")
        right_container.pack(side=RIGHT, fill=BOTH, expand=True, padx=(5, 0))
        
        ttk.Label(right_container, text="Vista Previa del QR", font=("Helvetica", 11, "bold")).pack(anchor=W, pady=(0, 8))
        
        self.qr_label = ttk.Label(right_container, text="Aquí aparecerá tu código QR", font=("Helvetica", 12), bootstyle="secondary")
        self.qr_label.pack(expand=True)

        # --- Botones de Acción ---
        btn_frame = ttk.Frame(self.root, padding=15)
        btn_frame.pack(fill=X)
        
        self.btn_open = ttk.Button(btn_frame, text="📂 Abrir Archivo", command=self.open_file, bootstyle="outline-info")
        self.btn_open.pack(side=LEFT, padx=5)
        
        self.btn_compile = ttk.Button(btn_frame, text="▶️ Compilar y Generar", command=self.compile_code, bootstyle="success")
        self.btn_compile.pack(side=LEFT, padx=5)
        
        self.btn_save = ttk.Button(btn_frame, text="💾 Guardar QR", command=self.save_qr, bootstyle="outline-warning", state=DISABLED)
        self.btn_save.pack(side=LEFT, padx=5)

        # --- Consola de Salida ---
        console_container = ttk.Frame(self.root, padding=10, bootstyle="secondary border")
        console_container.pack(fill=X, padx=10, pady=(0, 10))
        
        ttk.Label(console_container, text="Consola de Compilación", font=("Helvetica", 11, "bold")).pack(anchor=W, pady=(0, 5))
        
        self.console_text = tk.Text(console_container, height=6, wrap="word", font=("Consolas", 9), bg="#1e1e1e", fg="#d4d4d4", relief="flat")
        self.console_text.pack(fill=X)
        self.log("Sistema iniciado. Esperando código...")

    def log(self, message, is_error=False):
        """Escribe mensajes en la consola"""
        self.console_text.config(state=NORMAL)
        self.console_text.insert(END, message + "\n")
        self.console_text.see(END)
        self.console_text.config(state=DISABLED)

    def open_file(self):
        """Abre un archivo .qr"""
        filepath = filedialog.askopenfilename(filetypes=[("Archivos QR", "*.qr"), ("Todos los archivos", "*.*")])
        if filepath:
            with open(filepath, "r", encoding="utf-8") as f:
                self.code_text.delete("1.0", END)
                self.code_text.insert("1.0", f.read())
            self.log(f"📂 Archivo cargado: {os.path.basename(filepath)}")

    def compile_code(self):
        """Ejecuta el pipeline del compilador"""
        self.log("--- Iniciando compilación ---")
        code = self.code_text.get("1.0", END)
        
        # 1. Análisis Léxico
        lexer = Lexer(code)
        tokens, lex_errors = lexer.tokenize()
        if lex_errors:
            self.log(f"❌ Error Léxico: {lex_errors[0]}")
            return
        self.log("✅ [1/4] Análisis léxico completado.")

        # 2. Análisis Sintáctico
        parser = Parser(tokens)
        ast, parse_errors = parser.parse()
        if parse_errors:
            self.log(f"❌ Error Sintáctico: {parse_errors[0]}")
            return
        self.log("✅ [2/4] Análisis sintáctico completado.")

        # 3. Análisis Semántico
        analyzer = SemanticAnalyzer(ast)
        symbol_table, semantic_errors = analyzer.analyze()
        if semantic_errors:
            self.log(f"❌ Error Semántico: {semantic_errors[0]}")
            return
        self.log("✅ [3/4] Análisis semántico completado.")

        # 4. Generación de QR
        try:
            generator = QRGenerator(output_dir="output")
            generated_files = generator.generate_all(symbol_table)
            
            if generated_files:
                self.current_qr_path = generated_files[0] 
                self.display_qr(self.current_qr_path)
                self.btn_save.config(state=NORMAL)
                self.log(f"🎉 [4/4] ¡Compilación exitosa! QR generado.")
            else:
                self.log("⚠️ No se generaron QRs.")
        except Exception as e:
            self.log(f"❌ Error al generar la imagen: {str(e)}")

    def display_qr(self, filepath):
        """Muestra la imagen del QR en la interfaz"""
        try:
            img = Image.open(filepath)
            img = img.resize((250, 250), Image.Resampling.LANCZOS)
            self.qr_image_tk = ImageTk.PhotoImage(img)
            self.qr_label.config(image=self.qr_image_tk, text="")
        except Exception as e:
            self.log(f"Error al cargar la imagen: {e}")

    def save_qr(self):
        """Guarda el QR generado en una ubicación elegida por el usuario"""
        if not self.current_qr_path:
            return
            
        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("Imágenes PNG", "*.png")],
            initialfile=os.path.basename(self.current_qr_path)
        )
        if filepath:
            shutil.copy(self.current_qr_path, filepath)
            self.log(f"💾 QR guardado exitosamente en: {filepath}")
            messagebox.showinfo("Éxito", "¡Código QR guardado correctamente!")

if __name__ == "__main__":
    root = ttk.Window(themename="cosmo") 
    app = GeneraQRApp(root)
    root.mainloop()