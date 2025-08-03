import customtkinter as ctk
import os
import json
import sys
import ctypes
import tkinter as tk
from tkinter import filedialog, messagebox
import webbrowser

# --- FUNCIÓN PARA VERIFICAR Y SOLICITAR PRIVILEGIOS DE ADMINISTRADOR ---
def run_as_admin():
    try:
        is_admin = (os.getuid() == 0)
    except AttributeError:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0

    if not is_admin:
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
        return False
    return True

# --- CONFIGURACIÓN ---
DEFAULT_DB_FILE = "links_db.json"
CONFIG_FILE = "config.json"
APP_TITLE = "XlerionSLC"
WINDOW_SIZE = "900x650"
ICON_FILE = "icon.ico" # Nombre del archivo de ícono
BASE_PATH = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))


# --- CLASE PRINCIPAL DE LA APLICACIÓN ---
class SymlinkManagerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.app_config = self.load_config()
        self.db_file_path = self.app_config.get("last_db_path", os.path.join(BASE_PATH, DEFAULT_DB_FILE))

        self.title(APP_TITLE)
        self.geometry(WINDOW_SIZE)
        
        # --- Cargar el ícono de la ventana ---
        icon_path = os.path.join(BASE_PATH, ICON_FILE)
        try:
            if os.path.exists(icon_path):
                self.iconbitmap(icon_path)
        except Exception:
            # Si hay un error al cargar el ícono, la app no se cerrará.
            print(f"Advertencia: No se pudo cargar el ícono desde {icon_path}")

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.links_data = self.load_links_from_db()
        self.current_editing_path = None

        self.create_menu()
        self.create_widgets()
        self.refresh_link_list()
        
        self.guide_window = None
        self.about_window = None

    def create_menu(self):
        self.menubar = tk.Menu(self)
        
        # Menú Archivo
        file_menu = tk.Menu(self.menubar, tearoff=0)
        file_menu.add_command(label="Cargar Base de Datos...", command=self.load_external_db)
        file_menu.add_separator()
        file_menu.add_command(label="Salir", command=self.quit)
        self.menubar.add_cascade(label="Archivo", menu=file_menu)

        # Menú Ayuda
        help_menu = tk.Menu(self.menubar, tearoff=0)
        help_menu.add_command(label="Guía de Uso", command=self.show_guide)
        help_menu.add_separator()
        help_menu.add_command(label="Acerca de...", command=self.show_about)
        self.menubar.add_cascade(label="Ayuda", menu=help_menu)

        self.configure(menu=self.menubar)

    def create_widgets(self):
        # --- Frame para crear/editar enlaces ---
        self.form_frame = ctk.CTkFrame(self)
        self.form_frame.grid(row=1, column=0, padx=20, pady=20, sticky="ew")
        self.form_frame.grid_columnconfigure(1, weight=1)

        self.form_title = ctk.CTkLabel(self.form_frame, text="Crear Nuevo Enlace", font=ctk.CTkFont(size=18, weight="bold"))
        self.form_title.grid(row=0, column=0, columnspan=3, padx=10, pady=(10, 15))

        ctk.CTkLabel(self.form_frame, text="Ruta de Origen:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.source_path_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Ruta al archivo o carpeta original")
        self.source_path_entry.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkButton(self.form_frame, text="Buscar...", width=100, command=self.browse_source).grid(row=1, column=2, padx=10, pady=5)

        ctk.CTkLabel(self.form_frame, text="Ruta del Enlace:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.link_path_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Dónde se creará el enlace simbólico")
        self.link_path_entry.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkButton(self.form_frame, text="Guardar en...", width=100, command=self.browse_link).grid(row=2, column=2, padx=10, pady=5)

        ctk.CTkLabel(self.form_frame, text="Descripción:").grid(row=3, column=0, padx=10, pady=5, sticky="w")
        self.description_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Descripción opcional del enlace (ej: Proyecto Cliente X)")
        self.description_entry.grid(row=3, column=1, columnspan=2, padx=10, pady=5, sticky="ew")

        self.action_button = ctk.CTkButton(self.form_frame, text="Crear Enlace", command=self.add_or_update_link)
        self.action_button.grid(row=4, column=1, padx=10, pady=15, sticky="w")
        
        self.cancel_button = ctk.CTkButton(self.form_frame, text="Cancelar Edición", fg_color="gray", hover_color="#555", command=self.cancel_edit)

        # --- Frame para la lista de enlaces ---
        self.list_frame = ctk.CTkFrame(self)
        self.list_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.list_frame.grid_columnconfigure(0, weight=1)
        self.list_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(self.list_frame, text="Enlaces Existentes", font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        self.link_list_frame = ctk.CTkScrollableFrame(self.list_frame, label_text="Estado | Descripción y Rutas")
        self.link_list_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        self.link_list_frame.grid_columnconfigure(1, weight=1)

    # --- Métodos del Menú y de UI ---
    def show_guide(self):
        if self.guide_window is None or not self.guide_window.winfo_exists():
            self.guide_window = ctk.CTkToplevel(self)
            self.guide_window.title("Guía de Uso")
            self.guide_window.geometry("600x450")
            self.guide_window.transient(self)

            textbox = ctk.CTkTextbox(self.guide_window, wrap="word", font=("Arial", 12))
            textbox.pack(expand=True, fill="both", padx=10, pady=10)
            
            guide_text = """
GUÍA DE USO DEL GESTOR DE ENLACES SIMBÓLICOS

Esta aplicación te permite crear "accesos directos inteligentes" (enlaces simbólicos) para organizar tus archivos y optimizar tu flujo de trabajo.

---

1. CREAR UN ENLACE:

   - Ruta de Origen: Es el archivo o carpeta ORIGINAL que quieres enlazar. Usa el botón "Buscar..." para seleccionarlo fácilmente.

   - Ruta del Enlace: Es la ubicación y el nombre del "portal" o acceso directo que se va a crear. Usa "Guardar en..." para elegir dónde ponerlo.

   - Descripción: Añade un texto para recordar fácilmente para qué sirve este enlace (ej: "Proyecto 3ds Max en SSD").

   - Botón "Crear Enlace": Una vez rellenados los campos, haz clic aquí para crear la conexión.

---

2. GESTIONAR ENLACES EXISTENTES:

   La lista principal te muestra todos los enlaces que has creado con la aplicación.

   - Estado:
     - OK (Verde): El enlace y su origen existen y están conectados correctamente.
     - Roto (Rojo): El enlace o el archivo/carpeta original ha sido movido o eliminado. El enlace ya no funciona.

   - Editar: Carga los datos de un enlace en el formulario de arriba para que puedas modificar su descripción o rutas.

   - Eliminar: Borra el enlace simbólico de tu computadora y lo quita de la lista de forma permanente.
"""
            textbox.insert("0.0", guide_text)
            textbox.configure(state="disabled")
        else:
            self.guide_window.focus()

    def show_about(self):
        if self.about_window is None or not self.about_window.winfo_exists():
            self.about_window = ctk.CTkToplevel(self)
            self.about_window.title("Acerca de XlerionSLC")
            self.about_window.geometry("400x220")
            self.about_window.transient(self)

            ctk.CTkLabel(self.about_window, text=APP_TITLE, font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(20, 10))
            ctk.CTkLabel(self.about_window, text="Versión 2.0 (Estable)").pack()
            ctk.CTkLabel(self.about_window, text="\nCreado por: Miguel Rodriguez Martinez").pack()
            
            # Etiqueta web clickeable
            website_label = ctk.CTkLabel(self.about_window, text="xlerion.com", text_color="#6495ED", cursor="hand2")
            website_label.pack()
            website_label.bind("<Button-1>", lambda e: webbrowser.open_new("http://xlerion.com"))

            ctk.CTkLabel(self.about_window, text="\nAsistido por IA: Gemini (Google)").pack()
            
            ctk.CTkButton(self.about_window, text="Cerrar", command=self.about_window.destroy).pack(pady=20)
        else:
            self.about_window.focus()
    
    # --- Lógica de configuración y base de datos ---
    def load_config(self):
        config_path = os.path.join(BASE_PATH, CONFIG_FILE)
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}

    def save_config(self):
        config_path = os.path.join(BASE_PATH, CONFIG_FILE)
        self.app_config["last_db_path"] = self.db_file_path
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(self.app_config, f, indent=4)

    def load_external_db(self):
        filepath = filedialog.askopenfilename(
            title="Cargar Base de Datos...",
            filetypes=(("JSON files", "*.json"), ("All files", "*.*"))
        )
        if not filepath:
            return
        
        self.db_file_path = filepath
        self.links_data = self.load_links_from_db()
        self.refresh_link_list()
        self.save_config() # Guardar la nueva ruta de la BD como la última usada

    def browse_source(self):
        path = filedialog.askdirectory(title="Seleccionar Carpeta de Origen")
        if not path:
            path = filedialog.askopenfilename(title="Seleccionar Archivo de Origen")
        if path:
            self.source_path_entry.delete(0, 'end')
            self.source_path_entry.insert(0, path)
            
    def browse_link(self):
        path = filedialog.asksaveasfilename(title="Guardar enlace como...")
        if path:
            self.link_path_entry.delete(0, 'end')
            self.link_path_entry.insert(0, path)

    def load_links_from_db(self):
        if not os.path.exists(self.db_file_path):
            return []
        try:
            with open(self.db_file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []

    def save_links_to_db(self):
        with open(self.db_file_path, 'w', encoding='utf-8') as f:
            json.dump(self.links_data, f, indent=4)
        self.save_config() # Asegurarse de que la sesión se guarde con cualquier cambio

    # --- Lógica principal de la aplicación ---
    def refresh_link_list(self):
        for widget in self.link_list_frame.winfo_children():
            widget.destroy()

        for i, link_info in enumerate(self.links_data):
            link_path = link_info["link_path"]
            source_path = link_info["source_path"]
            description = link_info.get("description", "Sin descripción")

            status = "OK"
            color = "#22c55e"
            if not os.path.exists(link_path) or not os.path.exists(source_path):
                status = "Roto"
                color = "#ef4444"
            
            row_frame = ctk.CTkFrame(self.link_list_frame)
            row_frame.grid(row=i, column=0, columnspan=3, padx=5, pady=5, sticky="ew")
            row_frame.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(row_frame, text=status, text_color=color, width=50).grid(row=0, column=0, padx=5, pady=5)
            
            text_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
            text_frame.grid(row=0, column=1, padx=5, pady=5, sticky="w")
            
            ctk.CTkLabel(text_frame, text=description, font=ctk.CTkFont(weight="bold")).pack(anchor="w")
            ctk.CTkLabel(text_frame, text=f"{link_path} -> {source_path}", wraplength=450, justify="left").pack(anchor="w")
            
            edit_button = ctk.CTkButton(row_frame, text="Editar", width=70, command=lambda lp=link_path: self.populate_form_for_edit(lp))
            edit_button.grid(row=0, column=2, padx=5, pady=5)
            
            delete_button = ctk.CTkButton(row_frame, text="Eliminar", width=70, fg_color="#D32F2F", hover_color="#B71C1C", command=lambda lp=link_path: self.delete_link(lp))
            delete_button.grid(row=0, column=3, padx=5, pady=5)

    def add_or_update_link(self):
        source = self.source_path_entry.get().strip()
        link = self.link_path_entry.get().strip()
        description = self.description_entry.get().strip()

        if not source or not link:
            messagebox.showerror("Error", "Ambos campos, origen y enlace, son obligatorios.")
            return
        
        if not os.path.exists(source):
            messagebox.showerror("Error", f"La ruta de origen no existe:\n{source}")
            return

        if self.current_editing_path:
            if os.path.exists(self.current_editing_path) or os.path.islink(self.current_editing_path):
                try:
                    os.remove(self.current_editing_path)
                except OSError as e:
                    messagebox.showerror("Error", f"No se pudo eliminar el enlace anterior: {e}")
                    return
            self.links_data = [l for l in self.links_data if l["link_path"] != self.current_editing_path]
            
        try:
            target_is_dir = os.path.isdir(source)
            os.symlink(source, link, target_is_directory=target_is_dir)
            self.links_data.append({"source_path": source, "link_path": link, "description": description})
            self.save_links_to_db()
            self.refresh_link_list()
            self.cancel_edit()
            messagebox.showinfo("Éxito", "¡Enlace simbólico creado/actualizado correctamente!")
        except Exception as e:
            messagebox.showerror("Error al crear enlace", str(e))

    def delete_link(self, link_path_to_delete):
        if not messagebox.askyesno("Confirmar Eliminación", f"¿Estás seguro de que quieres eliminar el enlace?\n\n{link_path_to_delete}"):
            return

        try:
            if os.path.islink(link_path_to_delete) or os.path.exists(link_path_to_delete):
                os.remove(link_path_to_delete)
            
            self.links_data = [link for link in self.links_data if link["link_path"] != link_path_to_delete]
            self.save_links_to_db()
            self.refresh_link_list()
            messagebox.showinfo("Éxito", "Enlace eliminado correctamente.")
        except Exception as e:
            messagebox.showerror("Error al eliminar", str(e))

    def populate_form_for_edit(self, link_path):
        link_to_edit = next((link for link in self.links_data if link["link_path"] == link_path), None)
        if not link_to_edit:
            return

        self.current_editing_path = link_path
        
        self.source_path_entry.delete(0, 'end')
        self.source_path_entry.insert(0, link_to_edit["source_path"])
        
        self.link_path_entry.delete(0, 'end')
        self.link_path_entry.insert(0, link_to_edit["link_path"])

        self.description_entry.delete(0, 'end')
        self.description_entry.insert(0, link_to_edit.get("description", ""))

        self.form_title.configure(text="Editando Enlace")
        self.action_button.configure(text="Guardar Cambios")
        self.cancel_button.grid(row=4, column=1, padx=(150, 10), pady=15, sticky="w")

    def cancel_edit(self):
        self.current_editing_path = None
        self.source_path_entry.delete(0, 'end')
        self.link_path_entry.delete(0, 'end')
        self.description_entry.delete(0, 'end')
        
        self.form_title.configure(text="Crear Nuevo Enlace")
        self.action_button.configure(text="Crear Enlace")
        self.cancel_button.grid_forget()

# --- PUNTO DE ENTRADA DE LA APLICACIÓN ---
if __name__ == "__main__":
    if sys.platform == 'win32':
        if run_as_admin():
            try:
                app = SymlinkManagerApp()
                app.mainloop()
            except Exception as e:
                # Mostrar cualquier error inesperado en una ventana de mensaje
                messagebox.showerror("Error Crítico", f"Ha ocurrido un error inesperado y la aplicación debe cerrarse.\n\nDetalles: {e}")
    else:
        # Para otros sistemas operativos (no necesita el manejo de admin de Windows)
        try:
            app = SymlinkManagerApp()
            app.mainloop()
        except Exception as e:
            messagebox.showerror("Error Crítico", f"Ha ocurrido un error inesperado y la aplicación debe cerrarse.\n\nDetalles: {e}")
