import tkinter as tk
from tkinter import ttk, messagebox
from servicios.tarea_servicio import TareaServicio


class AppTkinter:
    """
    Capa UI: gestiona toda la interfaz gráfica con Tkinter.
    Solo se comunica con la lógica a través del TareaServicio.
    No contiene lógica de negocio directamente.

    [SEMANA 16 — MEJORAS]
    Se agregan atajos de teclado mediante .bind() para mejorar la
    interacción sin alterar la arquitectura por capas:
      - <Return>   → Agregar tarea (ya existía, se mantiene)
      - c / C      → Marcar tarea seleccionada como completada
      - <Delete>   → Eliminar tarea seleccionada
      - d / D      → Eliminar tarea seleccionada (alternativa)
      - <Escape>   → Cerrar la aplicación
    """

    def __init__(self, root: tk.Tk, servicio: TareaServicio):
        self.root = root
        self.servicio = servicio

        self.root.title("Lista de Tareas — Semana 16")
        self.root.geometry("600x450")
        self.root.resizable(True, True)

        self._construir_ui()
        self._vincular_eventos()

    # ------------------------------------------------------------------ #
    #  Construccion de la interfaz                                         #
    # ------------------------------------------------------------------ #

    def _construir_ui(self):
        """Crea y organiza todos los widgets de la ventana."""

        # --- Frame superior: entrada de texto y boton Anadir ---
        frame_entrada = tk.Frame(self.root, pady=10, padx=10)
        frame_entrada.pack(fill=tk.X)

        tk.Label(frame_entrada, text="Nueva tarea:").pack(side=tk.LEFT)

        self.entry_descripcion = tk.Entry(frame_entrada, width=40)
        self.entry_descripcion.pack(side=tk.LEFT, padx=6)

        btn_agregar = tk.Button(
            frame_entrada,
            text="Anadir Tarea",
            command=self._accion_agregar,
            bg="#4CAF50",
            fg="white",
            padx=6,
        )
        btn_agregar.pack(side=tk.LEFT, padx=4)

        # --- Frame central: lista de tareas (Treeview) ---
        frame_lista = tk.Frame(self.root, padx=10)
        frame_lista.pack(fill=tk.BOTH, expand=True)

        columnas = ("id", "estado", "descripcion")
        self.tree = ttk.Treeview(
            frame_lista,
            columns=columnas,
            show="headings",
            selectmode="browse",
        )

        self.tree.heading("id", text="ID")
        self.tree.heading("estado", text="Estado")
        self.tree.heading("descripcion", text="Descripcion")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("estado", width=110, anchor="center")
        self.tree.column("descripcion", width=400)

        # Tags visuales para diferenciar claramente tareas pendientes y completadas
        self.tree.tag_configure("completada", foreground="gray")
        self.tree.tag_configure("pendiente", foreground="#222222")

        scrollbar = ttk.Scrollbar(
            frame_lista, orient=tk.VERTICAL, command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)

        # --- Frame inferior: botones de accion ---
        frame_botones = tk.Frame(self.root, pady=10, padx=10)
        frame_botones.pack(fill=tk.X)

        btn_completar = tk.Button(
            frame_botones,
            text="Marcar Completada  [C]",
            command=self._accion_completar,
            bg="#2196F3",
            fg="white",
            padx=6,
        )
        btn_completar.pack(side=tk.LEFT, padx=4)

        btn_eliminar = tk.Button(
            frame_botones,
            text="Eliminar  [Del / D]",
            command=self._accion_eliminar,
            bg="#f44336",
            fg="white",
            padx=6,
        )
        btn_eliminar.pack(side=tk.LEFT, padx=4)

        # [SEMANA 16] Etiqueta de atajos visible para el usuario
        lbl_atajos = tk.Label(
            frame_botones,
            text="Atajos: Enter=Anadir  |  C=Completar  |  Del/D=Eliminar  |  Esc=Salir",
            fg="#666666",
            font=("Arial", 8),
        )
        lbl_atajos.pack(side=tk.LEFT, padx=12)

        self.lbl_estado = tk.Label(
            frame_botones, text="", fg="gray", font=("Arial", 9)
        )
        self.lbl_estado.pack(side=tk.RIGHT, padx=8)

    # ------------------------------------------------------------------ #
    #  Vinculacion de eventos  [SEMANA 16 — BLOQUE PRINCIPAL DE CAMBIOS]  #
    # ------------------------------------------------------------------ #

    def _vincular_eventos(self):
        """
        Vincula eventos de teclado y raton usando el metodo .bind().
        Adicional a los command= de los botones.

        [SEMANA 16 — NUEVOS ATAJOS AGREGADOS]
        Se agregan los siguientes atajos globales sobre la ventana raiz:
          - <Return>   en Entry  → agregar tarea (existia en Semana 15)
          - c / C      globales  → marcar completada
          - <Delete>   globales  → eliminar tarea
          - d / D      globales  → eliminar tarea (tecla alternativa)
          - <Escape>   global    → cerrar aplicacion
          - <Double-1> Treeview  → marcar completada (existia en Semana 15)
        """

        # == Semana 15: Enter en el campo de texto agrega la tarea =======
        self.entry_descripcion.bind("<Return>", self._evento_enter)

        # == Semana 15: Doble clic sobre item marca como completado =======
        self.tree.bind("<Double-1>", self._evento_doble_clic)

        # == [SEMANA 16] Nuevos atajos globales sobre la ventana raiz ====

        # Tecla C (mayuscula y minuscula) → marcar completada
        self.root.bind("c", self._evento_tecla_completar)
        self.root.bind("C", self._evento_tecla_completar)

        # Tecla Delete y D/d → eliminar tarea
        self.root.bind("<Delete>", self._evento_tecla_eliminar)
        self.root.bind("d", self._evento_tecla_eliminar)
        self.root.bind("D", self._evento_tecla_eliminar)

        # Tecla Escape → cerrar aplicacion
        self.root.bind("<Escape>", self._evento_tecla_salir)

    # ------------------------------------------------------------------ #
    #  Manejadores de eventos                                              #
    # ------------------------------------------------------------------ #

    # -- Heredados de Semana 15 ------------------------------------------

    def _evento_enter(self, event):
        """
        Manejador del evento <Return> en el campo de entrada.
        El parametro 'event' lo pasa Tkinter automaticamente con .bind().
        """
        self._accion_agregar()

    def _evento_doble_clic(self, event):
        """
        Manejador del evento <Double-1> (doble clic) sobre el Treeview.
        El parametro 'event' lo pasa Tkinter automaticamente con .bind().
        """
        self._accion_completar()

    # -- [SEMANA 16] Nuevos manejadores de teclado -----------------------

    def _evento_tecla_completar(self, event):
        """
        [SEMANA 16] Manejador de la tecla 'C' / 'c'.
        Solo actua si el foco NO esta en el Entry, para no interferir
        con la escritura del usuario en el campo de texto.
        """
        if self.root.focus_get() is self.entry_descripcion:
            return  # Dejar que el usuario escriba libremente
        self._accion_completar()

    def _evento_tecla_eliminar(self, event):
        """
        [SEMANA 16] Manejador de la tecla <Delete> y 'd' / 'D'.
        Solo actua si el foco NO esta en el Entry para no borrar texto
        accidentalmente mientras el usuario escribe.
        """
        if self.root.focus_get() is self.entry_descripcion:
            return  # Dejar que el usuario borre texto en el campo
        self._accion_eliminar()

    def _evento_tecla_salir(self, event):
        """
        [SEMANA 16] Manejador de la tecla <Escape>.
        Cierra la ventana principal y termina la aplicacion.
        """
        self.root.destroy()

    # ------------------------------------------------------------------ #
    #  Acciones (logica de UI que delega al servicio)                     #
    # ------------------------------------------------------------------ #

    def _accion_agregar(self):
        """Lee el Entry, llama al servicio y actualiza el Treeview."""
        descripcion = self.entry_descripcion.get()
        try:
            tarea = self.servicio.agregar(descripcion)
            self.tree.insert(
                "",
                tk.END,
                iid=str(tarea.id),
                values=(tarea.id, "Pendiente", tarea.descripcion),
                tags=("pendiente",),
            )
            self.entry_descripcion.delete(0, tk.END)
            self.entry_descripcion.focus()
            self._mostrar_estado(f"Tarea '{tarea.descripcion}' anadida.")
        except ValueError as e:
            messagebox.showwarning("Atencion", str(e))

    def _accion_completar(self):
        """Marca el item seleccionado como completado."""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showinfo("Seleccion", "Selecciona una tarea primero.")
            return
        id_tarea = int(seleccion[0])
        try:
            tarea = self.servicio.completar(id_tarea)
            self.tree.item(
                str(id_tarea),
                values=(id_tarea, "[Hecho]", tarea.descripcion),
                tags=("completada",),
            )
            self._mostrar_estado(f"Tarea '{tarea.descripcion}' marcada como completada.")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _accion_eliminar(self):
        """Elimina la tarea seleccionada."""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showinfo("Seleccion", "Selecciona una tarea primero.")
            return
        id_tarea = int(seleccion[0])
        confirmar = messagebox.askyesno(
            "Confirmar", "Seguro que deseas eliminar esta tarea?"
        )
        if not confirmar:
            return
        try:
            self.servicio.eliminar(id_tarea)
            self.tree.delete(str(id_tarea))
            self._mostrar_estado("Tarea eliminada.")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _mostrar_estado(self, mensaje: str):
        """Muestra un mensaje temporal en la barra de estado inferior."""
        self.lbl_estado.config(text=mensaje)
        self.root.after(3000, lambda: self.lbl_estado.config(text=""))
