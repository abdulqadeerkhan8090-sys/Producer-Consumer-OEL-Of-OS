import random
import threading
import time
import tkinter as tk
from tkinter import messagebox, scrolledtext


class ModernTheme:
    BG_APP = "#090d16"
    BG_SURFACE = "#111827"
    BG_ELEVATED = "#182234"
    BG_INPUT = "#0b101b"
    BORDER = "#243047"
    BORDER_FOCUS = "#6366f1"

    TEXT_PRIMARY = "#f8fafc"
    TEXT_SECONDARY = "#94a3b8"
    TEXT_MUTED = "#64748b"

    ACCENT = "#6366f1"       # Indigo
    ACCENT_HOVER = "#4f46e5"
    SUCCESS = "#10b981"      # Emerald
    SUCCESS_BG = "#062e22"
    WARNING = "#f59e0b"      # Amber
    WARNING_BG = "#2e1e05"
    DANGER = "#f43f5e"       # Rose
    DANGER_BG = "#330a14"
    INFO = "#38bdf8"         # Sky blue


class RoundedCard(tk.Canvas):
    """Modern dark card with crisp border and clean inner frame."""

    def __init__(
        self,
        parent,
        bg=ModernTheme.BG_SURFACE,
        border=ModernTheme.BORDER,
        auto_height=True,
        **kwargs,
    ):
        super().__init__(
            parent,
            bg=ModernTheme.BG_APP,
            highlightthickness=0,
            bd=0,
            **kwargs,
        )
        self._card_bg = bg
        self._border_color = border
        self._auto_height = auto_height
        self.body = tk.Frame(self, bg=self._card_bg)
        self._win_id = self.create_window(1, 1, window=self.body, anchor="nw")
        self.bind("<Configure>", self._redraw)
        if self._auto_height:
            self.body.bind("<Configure>", self._sync_height)

    def _sync_height(self, _event=None):
        req_h = self.body.winfo_reqheight() + 2
        if req_h > 10:
            self.configure(height=req_h)
        self._redraw()

    def _redraw(self, _event=None):
        w = max(self.winfo_width(), 20)
        h = max(self.winfo_height(), 20)
        self.itemconfigure(self._win_id, width=max(w - 2, 10), height=max(h - 2, 10))
        self.delete("card_bg_rect")
        self.create_rectangle(
            1,
            1,
            w - 1,
            h - 1,
            fill=self._card_bg,
            outline=self._border_color,
            width=1,
            tags="card_bg_rect",
        )
        self.tag_lower("card_bg_rect")


class PillButton(tk.Canvas):
    """Flat modern button with smooth hover state."""

    def __init__(
        self,
        parent,
        text: str,
        command,
        bg: str = ModernTheme.ACCENT,
        hover_bg: str = ModernTheme.ACCENT_HOVER,
        fg: str = "#ffffff",
        height: int = 38,
    ):
        super().__init__(
            parent,
            height=height,
            bg=ModernTheme.BG_SURFACE,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self._text = text
        self._command = command
        self._bg = bg
        self._hover_bg = hover_bg
        self._fg = fg
        self._disabled = False
        self._current_fill = bg

        self.bind("<Configure>", self._draw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def set_text(self, text: str):
        self._text = text
        self._draw()

    def set_state(self, state: str):
        self._disabled = state == "disabled"
        self.configure(cursor="arrow" if self._disabled else "hand2")
        self._current_fill = "#1e293b" if self._disabled else self._bg
        self._draw()

    def _on_enter(self, _e):
        if not self._disabled:
            self._current_fill = self._hover_bg
            self._draw()

    def _on_leave(self, _e):
        if not self._disabled:
            self._current_fill = self._bg
            self._draw()

    def _on_click(self, _e):
        if not self._disabled and callable(self._command):
            self._command()

    def _draw(self, _e=None):
        w = max(self.winfo_width(), 20)
        h = max(self.winfo_height(), 20)
        self.delete("all")
        text_color = ModernTheme.TEXT_MUTED if self._disabled else self._fg
        border_color = "#283548" if self._disabled else self._current_fill
        self.create_rectangle(
            1,
            1,
            w - 1,
            h - 1,
            fill=self._current_fill,
            outline=border_color,
            width=1,
        )
        self.create_text(
            w // 2,
            h // 2,
            text=self._text,
            fill=text_color,
            font=("Segoe UI Semibold", 10),
        )


class ProducerConsumerSimulator:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Producer–Consumer Synchronization Simulator • OS Lab")
        self.root.geometry("1280x820")
        self.root.minsize(1100, 720)
        self.root.configure(bg=ModernTheme.BG_APP)

        self.running = False
        self.paused = False
        self.stop_event = threading.Event()
        self.pause_event = threading.Event()
        self.pause_event.set()

        self.threads = []
        self.buffer = []
        self.capacity = 6
        self.use_sync = True

        self.mutex = threading.Lock()
        self.empty_sem = threading.Semaphore(6)
        self.full_sem = threading.Semaphore(0)

        self.produced_count = 0
        self.consumed_count = 0
        self.wait_events = 0
        self.race_anomalies = 0
        self.next_item_id = 1
        self.target_items = 20

        self._build_ui()
        self._render_buffer_slots()

    def _section_title(self, parent, text: str, badge: str | None = None):
        row = tk.Frame(parent, bg=ModernTheme.BG_SURFACE)
        row.pack(fill="x", pady=(0, 10))

        tk.Label(
            row,
            text=text,
            bg=ModernTheme.BG_SURFACE,
            fg=ModernTheme.TEXT_PRIMARY,
            font=("Segoe UI Semibold", 11),
        ).pack(side="left")

        if badge:
            tk.Label(
                row,
                text=f"  {badge}  ",
                bg=ModernTheme.BG_ELEVATED,
                fg=ModernTheme.INFO,
                font=("Consolas", 8, "bold"),
                pady=2,
            ).pack(side="right")

    def _build_ui(self):
        # Top Header
        header = tk.Frame(self.root, bg=ModernTheme.BG_APP, padx=22, pady=14)
        header.pack(fill="x")

        left_head = tk.Frame(header, bg=ModernTheme.BG_APP)
        left_head.pack(side="left", fill="x", expand=True)

        tk.Label(
            left_head,
            text="Producer–Consumer Synchronization",
            bg=ModernTheme.BG_APP,
            fg=ModernTheme.TEXT_PRIMARY,
            font=("Segoe UI Bold", 18),
        ).pack(anchor="w")

        tk.Label(
            left_head,
            text="Bounded Buffer • Mutex Lock • Counting Semaphores • Race Condition Inspector",
            bg=ModernTheme.BG_APP,
            fg=ModernTheme.TEXT_SECONDARY,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 0))

        self.mode_pill = tk.Label(
            header,
            text="● SAFE: MUTEX + SEM",
            bg=ModernTheme.SUCCESS_BG,
            fg=ModernTheme.SUCCESS,
            font=("Consolas", 9, "bold"),
            padx=12,
            pady=6,
        )
        self.mode_pill.pack(side="right", anchor="center", padx=(12, 0))

        # Main Two-Column Grid
        body = tk.Frame(self.root, bg=ModernTheme.BG_APP, padx=22, pady=4)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=0, minsize=330)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        # LEFT COLUMN: Inputs + Controls + Status
        left_col = tk.Frame(body, bg=ModernTheme.BG_APP)
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 14), pady=(0, 14))
        left_col.columnconfigure(0, weight=1)

        input_card = RoundedCard(left_col, auto_height=True)
        input_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        in_inner = tk.Frame(input_card.body, bg=ModernTheme.BG_SURFACE, padx=16, pady=16)
        in_inner.pack(fill="both", expand=True)

        self._section_title(in_inner, "Configuration Inputs", "LAB PARAMS")

        self.entries = {}
        input_specs = [
            ("buffer_cap", "Buffer Slots", "6", "1–12"),
            ("num_producers", "Producer Threads", "2", "1–10"),
            ("num_consumers", "Consumer Threads", "2", "1–10"),
            ("prod_delay", "Producer Delay (s)", "0.6", "≥ 0.05"),
            ("cons_delay", "Consumer Delay (s)", "0.9", "≥ 0.05"),
            ("target_items", "Target Items", "20", "≥ 1"),
        ]

        for key, label_text, default_val, hint in input_specs:
            row = tk.Frame(in_inner, bg=ModernTheme.BG_SURFACE)
            row.pack(fill="x", pady=5)

            lbl_wrap = tk.Frame(row, bg=ModernTheme.BG_SURFACE)
            lbl_wrap.pack(side="left")
            tk.Label(
                lbl_wrap,
                text=label_text,
                bg=ModernTheme.BG_SURFACE,
                fg=ModernTheme.TEXT_PRIMARY,
                font=("Segoe UI", 9),
            ).pack(anchor="w")
            tk.Label(
                lbl_wrap,
                text=hint,
                bg=ModernTheme.BG_SURFACE,
                fg=ModernTheme.TEXT_MUTED,
                font=("Consolas", 8),
            ).pack(anchor="w")

            ent_box = tk.Frame(
                row,
                bg=ModernTheme.BG_INPUT,
                highlightbackground=ModernTheme.BORDER,
                highlightthickness=1,
                padx=6,
                pady=3,
            )
            ent_box.pack(side="right")

            ent = tk.Entry(
                ent_box,
                width=9,
                justify="center",
                bg=ModernTheme.BG_INPUT,
                fg=ModernTheme.TEXT_PRIMARY,
                insertbackground=ModernTheme.TEXT_PRIMARY,
                relief="flat",
                font=("Consolas", 10, "bold"),
            )
            ent.insert(0, default_val)
            ent.pack()
            ent.bind(
                "<FocusIn>",
                lambda _e, b=ent_box: b.config(highlightbackground=ModernTheme.BORDER_FOCUS),
            )
            ent.bind(
                "<FocusOut>",
                lambda _e, b=ent_box: b.config(highlightbackground=ModernTheme.BORDER),
            )
            self.entries[key] = ent

        # Mode Selector
        tk.Label(
            in_inner,
            text="Synchronization Strategy",
            bg=ModernTheme.BG_SURFACE,
            fg=ModernTheme.TEXT_PRIMARY,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(10, 5))

        self.mode_var = tk.StringVar(value="safe")
        mode_wrap = tk.Frame(in_inner, bg=ModernTheme.BG_SURFACE)
        mode_wrap.pack(fill="x", pady=(0, 12))
        mode_wrap.columnconfigure(0, weight=1)
        mode_wrap.columnconfigure(1, weight=1)

        self.safe_mode_btn = tk.Radiobutton(
            mode_wrap,
            text="Mutex + Sem",
            variable=self.mode_var,
            value="safe",
            indicatoron=False,
            selectcolor=ModernTheme.ACCENT,
            bg=ModernTheme.ACCENT,
            fg="#ffffff",
            activebackground=ModernTheme.ACCENT_HOVER,
            activeforeground="#ffffff",
            font=("Segoe UI Semibold", 9),
            relief="flat",
            pady=6,
            cursor="hand2",
            command=self._on_mode_change,
        )
        self.safe_mode_btn.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        self.unsafe_mode_btn = tk.Radiobutton(
            mode_wrap,
            text="Race Demo",
            variable=self.mode_var,
            value="unsafe",
            indicatoron=False,
            selectcolor=ModernTheme.DANGER,
            bg=ModernTheme.BG_ELEVATED,
            fg=ModernTheme.TEXT_SECONDARY,
            activebackground=ModernTheme.DANGER_BG,
            activeforeground=ModernTheme.DANGER,
            font=("Segoe UI Semibold", 9),
            relief="flat",
            pady=6,
            cursor="hand2",
            command=self._on_mode_change,
        )
        self.unsafe_mode_btn.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # Action Buttons
        btn_grid = tk.Frame(in_inner, bg=ModernTheme.BG_SURFACE)
        btn_grid.pack(fill="x")
        btn_grid.columnconfigure(0, weight=1)
        btn_grid.columnconfigure(1, weight=1)

        self.start_btn = PillButton(
            btn_grid,
            text="▶  Start",
            command=self.start_simulation,
            bg=ModernTheme.SUCCESS,
            hover_bg="#059669",
        )
        self.start_btn.grid(row=0, column=0, sticky="ew", padx=(0, 4), pady=(0, 8))

        self.pause_btn = PillButton(
            btn_grid,
            text="⏸  Pause",
            command=self.toggle_pause,
            bg=ModernTheme.WARNING,
            hover_bg="#d97706",
        )
        self.pause_btn.set_state("disabled")
        self.pause_btn.grid(row=0, column=1, sticky="ew", padx=(4, 0), pady=(0, 8))

        self.stop_btn = PillButton(
            btn_grid,
            text="⏹  Stop",
            command=self.stop_simulation,
            bg=ModernTheme.DANGER,
            hover_bg="#e11d48",
        )
        self.stop_btn.set_state("disabled")
        self.stop_btn.grid(row=1, column=0, sticky="ew", padx=(0, 4))

        self.reset_btn = PillButton(
            btn_grid,
            text="↺  Reset",
            command=self.reset_simulation,
            bg=ModernTheme.BG_ELEVATED,
            hover_bg="#24324a",
            fg=ModernTheme.TEXT_PRIMARY,
        )
        self.reset_btn.grid(row=1, column=1, sticky="ew", padx=(4, 0))

        # Status Output Card
        status_card = RoundedCard(left_col, auto_height=True)
        status_card.grid(row=1, column=0, sticky="ew")
        st_inner = tk.Frame(status_card.body, bg=ModernTheme.BG_SURFACE, padx=16, pady=12)
        st_inner.pack(fill="both", expand=True)

        tk.Label(
            st_inner,
            text="SIMULATION STATUS",
            bg=ModernTheme.BG_SURFACE,
            fg=ModernTheme.TEXT_MUTED,
            font=("Consolas", 8, "bold"),
        ).pack(anchor="w")

        self.status_var = tk.StringVar(value="● IDLE — Ready to start")
        self.status_label = tk.Label(
            st_inner,
            textvariable=self.status_var,
            bg=ModernTheme.BG_INPUT,
            fg=ModernTheme.INFO,
            font=("Consolas", 9, "bold"),
            anchor="w",
            padx=10,
            pady=8,
        )
        self.status_label.pack(fill="x", pady=(6, 0))

        # RIGHT COLUMN: Buffer + Output Metrics + Execution Log
        right_col = tk.Frame(body, bg=ModernTheme.BG_APP)
        right_col.grid(row=0, column=1, sticky="nsew", pady=(0, 14))
        right_col.columnconfigure(0, weight=1)
        right_col.rowconfigure(2, weight=1)

        # 1. Shared Bounded Buffer Output
        buf_card = RoundedCard(right_col, auto_height=True)
        buf_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        buf_inner = tk.Frame(buf_card.body, bg=ModernTheme.BG_SURFACE, padx=16, pady=14)
        buf_inner.pack(fill="both", expand=True)

        self._section_title(buf_inner, "Shared Bounded Buffer", "FIFO QUEUE")

        self.buffer_slots_frame = tk.Frame(buf_inner, bg=ModernTheme.BG_SURFACE)
        self.buffer_slots_frame.pack(fill="x", pady=(2, 0))
        self.slot_widgets = []

        # 2. Labeled Output Metrics
        metrics_card = RoundedCard(right_col, auto_height=True)
        metrics_card.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        met_inner = tk.Frame(metrics_card.body, bg=ModernTheme.BG_SURFACE, padx=16, pady=14)
        met_inner.pack(fill="both", expand=True)

        self._section_title(met_inner, "Output Telemetry", "LIVE COUNTERS")

        met_grid = tk.Frame(met_inner, bg=ModernTheme.BG_SURFACE)
        met_grid.pack(fill="x")
        for c in range(6):
            met_grid.columnconfigure(c, weight=1, uniform="metrics_col")

        self.stat_vars = {}
        stat_specs = [
            ("empty_slots", "EMPTY", "6", ModernTheme.INFO),
            ("full_slots", "FULL", "0", ModernTheme.SUCCESS),
            ("produced", "PRODUCED", "0", ModernTheme.TEXT_PRIMARY),
            ("consumed", "CONSUMED", "0", ModernTheme.TEXT_PRIMARY),
            ("waits", "SEM WAITS", "0", ModernTheme.WARNING),
            ("anomalies", "RACE ALERTS", "0", ModernTheme.DANGER),
        ]

        for idx, (key, title, init_val, val_color) in enumerate(stat_specs):
            tile = tk.Frame(
                met_grid,
                bg=ModernTheme.BG_ELEVATED,
                highlightbackground=ModernTheme.BORDER,
                highlightthickness=1,
                padx=6,
                pady=10,
            )
            tile.grid(row=0, column=idx, sticky="ew", padx=3)

            tk.Label(
                tile,
                text=title,
                bg=ModernTheme.BG_ELEVATED,
                fg=ModernTheme.TEXT_MUTED,
                font=("Consolas", 8, "bold"),
            ).pack()

            var = tk.StringVar(value=init_val)
            tk.Label(
                tile,
                textvariable=var,
                bg=ModernTheme.BG_ELEVATED,
                fg=val_color,
                font=("Consolas", 14, "bold"),
            ).pack(pady=(3, 0))
            self.stat_vars[key] = var

        # 3. Execution Log Output
        log_card = RoundedCard(right_col, auto_height=False)
        log_card.grid(row=2, column=0, sticky="nsew")
        log_inner = tk.Frame(log_card.body, bg=ModernTheme.BG_SURFACE, padx=16, pady=14)
        log_inner.pack(fill="both", expand=True)

        self._section_title(log_inner, "Thread Execution Stream", "EVENT LOG")

        self.log_area = scrolledtext.ScrolledText(
            log_inner,
            height=10,
            bg=ModernTheme.BG_INPUT,
            fg=ModernTheme.TEXT_PRIMARY,
            insertbackground=ModernTheme.TEXT_PRIMARY,
            selectbackground=ModernTheme.ACCENT,
            relief="flat",
            bd=0,
            padx=10,
            pady=8,
            font=("Consolas", 9),
            state="disabled",
            wrap="word",
        )
        self.log_area.pack(fill="both", expand=True)

        self.log_area.tag_config("prod", foreground=ModernTheme.SUCCESS)
        self.log_area.tag_config("cons", foreground=ModernTheme.INFO)
        self.log_area.tag_config("wait", foreground=ModernTheme.WARNING)
        self.log_area.tag_config("warn", foreground=ModernTheme.DANGER)
        self.log_area.tag_config("sys", foreground=ModernTheme.TEXT_SECONDARY)

    def _on_mode_change(self):
        is_safe = self.mode_var.get() == "safe"
        if is_safe:
            self.safe_mode_btn.config(bg=ModernTheme.ACCENT, fg="#ffffff")
            self.unsafe_mode_btn.config(bg=ModernTheme.BG_ELEVATED, fg=ModernTheme.TEXT_SECONDARY)
            self.mode_pill.config(
                text="● SAFE: MUTEX + SEM",
                bg=ModernTheme.SUCCESS_BG,
                fg=ModernTheme.SUCCESS,
            )
        else:
            self.unsafe_mode_btn.config(bg=ModernTheme.DANGER, fg="#ffffff")
            self.safe_mode_btn.config(bg=ModernTheme.BG_ELEVATED, fg=ModernTheme.TEXT_SECONDARY)
            self.mode_pill.config(
                text="▲ UNSAFE: RACE",
                bg=ModernTheme.DANGER_BG,
                fg=ModernTheme.DANGER,
            )

    def _render_buffer_slots(self):
        for frame, _, _ in self.slot_widgets:
            frame.destroy()
        self.slot_widgets.clear()

        for c in range(self.capacity):
            self.buffer_slots_frame.columnconfigure(c, weight=1, uniform="buf_slot")

        for i in range(self.capacity):
            slot = tk.Frame(
                self.buffer_slots_frame,
                bg=ModernTheme.BG_INPUT,
                highlightbackground=ModernTheme.BORDER,
                highlightthickness=1,
                height=66,
            )
            slot.grid(row=0, column=i, sticky="ew", padx=2, pady=2)
            slot.grid_propagate(False)

            idx_lbl = tk.Label(
                slot,
                text=f"S{i}",
                bg=ModernTheme.BG_INPUT,
                fg=ModernTheme.TEXT_MUTED,
                font=("Consolas", 7, "bold"),
            )
            idx_lbl.pack(anchor="nw", padx=5, pady=(3, 0))

            val_lbl = tk.Label(
                slot,
                text="EMPTY",
                bg=ModernTheme.BG_INPUT,
                fg=ModernTheme.TEXT_MUTED,
                font=("Consolas", 8, "bold"),
            )
            val_lbl.pack(expand=True)

            self.slot_widgets.append((slot, idx_lbl, val_lbl))

    def _refresh_buffer_ui(self):
        for i in range(self.capacity):
            slot, idx_lbl, val_lbl = self.slot_widgets[i]
            if i < len(self.buffer):
                item_label = self.buffer[i]
                slot.config(bg=ModernTheme.SUCCESS_BG, highlightbackground=ModernTheme.SUCCESS)
                idx_lbl.config(bg=ModernTheme.SUCCESS_BG, fg=ModernTheme.SUCCESS)
                val_lbl.config(text=item_label, bg=ModernTheme.SUCCESS_BG, fg="#ecfdf5")
            else:
                slot.config(bg=ModernTheme.BG_INPUT, highlightbackground=ModernTheme.BORDER)
                idx_lbl.config(bg=ModernTheme.BG_INPUT, fg=ModernTheme.TEXT_MUTED)
                val_lbl.config(text="EMPTY", bg=ModernTheme.BG_INPUT, fg=ModernTheme.TEXT_MUTED)

        full_cnt = len(self.buffer)
        empty_cnt = max(0, self.capacity - full_cnt)
        self.stat_vars["empty_slots"].set(str(empty_cnt))
        self.stat_vars["full_slots"].set(str(full_cnt))
        self.stat_vars["produced"].set(str(self.produced_count))
        self.stat_vars["consumed"].set(str(self.consumed_count))
        self.stat_vars["waits"].set(str(self.wait_events))
        self.stat_vars["anomalies"].set(str(self.race_anomalies))

    def _append_log(self, msg: str, tag: str = "sys"):
        ts = time.strftime("%H:%M:%S")
        line = f"[{ts}] {msg}\n"

        def _write():
            self.log_area.config(state="normal")
            self.log_area.insert(tk.END, line, tag)
            self.log_area.see(tk.END)
            self.log_area.config(state="disabled")

        self.root.after(0, _write)

    def _parse_inputs(self):
        try:
            cap = int(self.entries["buffer_cap"].get().strip())
            n_prod = int(self.entries["num_producers"].get().strip())
            n_cons = int(self.entries["num_consumers"].get().strip())
            p_delay = float(self.entries["prod_delay"].get().strip())
            c_delay = float(self.entries["cons_delay"].get().strip())
            target = int(self.entries["target_items"].get().strip())

            if not (1 <= cap <= 12):
                raise ValueError("Buffer slots must be between 1 and 12.")
            if not (1 <= n_prod <= 10 and 1 <= n_cons <= 10):
                raise ValueError("Producer and consumer threads must be between 1 and 10.")
            if p_delay < 0.05 or c_delay < 0.05:
                raise ValueError("Delays must be at least 0.05 seconds.")
            if target < 1:
                raise ValueError("Target items must be at least 1.")

            return cap, n_prod, n_cons, p_delay, c_delay, target
        except ValueError as exc:
            messagebox.showerror("Invalid Input", str(exc))
            return None

    def start_simulation(self):
        if self.running:
            return
        parsed = self._parse_inputs()
        if not parsed:
            return

        cap, n_prod, n_cons, p_delay, c_delay, target = parsed
        self.capacity = cap
        self.target_items = target
        self.use_sync = self.mode_var.get() == "safe"

        self.buffer = []
        self.produced_count = 0
        self.consumed_count = 0
        self.wait_events = 0
        self.race_anomalies = 0
        self.next_item_id = 1

        self.mutex = threading.Lock()
        self.empty_sem = threading.Semaphore(self.capacity)
        self.full_sem = threading.Semaphore(0)

        self.stop_event.clear()
        self.pause_event.set()
        self.running = True
        self.paused = False

        self._render_buffer_slots()
        self._refresh_buffer_ui()

        self.start_btn.set_state("disabled")
        self.pause_btn.set_state("normal")
        self.pause_btn.set_text("⏸  Pause")
        self.stop_btn.set_state("normal")
        self._set_inputs_state("disabled")

        self.status_var.set("● RUNNING — Active thread execution")
        self.status_label.config(fg=ModernTheme.SUCCESS)
        self._append_log(
            f"Simulation started (slots={cap}, P={n_prod}, C={n_cons}, mode={'SAFE' if self.use_sync else 'UNSAFE'})",
            "sys",
        )

        self.threads = []
        for i in range(1, n_prod + 1):
            t = threading.Thread(
                target=self._producer_worker, args=(f"P{i}", p_delay), daemon=True
            )
            self.threads.append(t)
            t.start()

        for j in range(1, n_cons + 1):
            t = threading.Thread(
                target=self._consumer_worker, args=(f"C{j}", c_delay), daemon=True
            )
            self.threads.append(t)
            t.start()

        threading.Thread(target=self._monitor_completion, daemon=True).start()

    def _monitor_completion(self):
        for t in self.threads:
            t.join()
        if not self.stop_event.is_set() and self.running:
            self.root.after(0, self._mark_completed)

    def _mark_completed(self):
        self.running = False
        self.paused = False
        self.start_btn.set_state("normal")
        self.pause_btn.set_state("disabled")
        self.pause_btn.set_text("⏸  Pause")
        self.stop_btn.set_state("disabled")
        self._set_inputs_state("normal")
        self.status_var.set("✓ COMPLETED — Target items processed")
        self.status_label.config(fg=ModernTheme.INFO)
        self._append_log("All producer and consumer threads completed.", "sys")

    def toggle_pause(self):
        if not self.running:
            return
        if not self.paused:
            self.pause_event.clear()
            self.paused = True
            self.pause_btn.set_text("▶  Resume")
            self.status_var.set("❚❚ PAUSED — Threads suspended")
            self.status_label.config(fg=ModernTheme.WARNING)
            self._append_log("Simulation paused.", "wait")
        else:
            self.pause_event.set()
            self.paused = False
            self.pause_btn.set_text("⏸  Pause")
            self.status_var.set("● RUNNING — Execution resumed")
            self.status_label.config(fg=ModernTheme.SUCCESS)
            self._append_log("Simulation resumed.", "sys")

    def stop_simulation(self):
        if not self.running:
            return
        self.stop_event.set()
        self.pause_event.set()
        self.running = False
        self.paused = False

        self.start_btn.set_state("normal")
        self.pause_btn.set_state("disabled")
        self.pause_btn.set_text("⏸  Pause")
        self.stop_btn.set_state("disabled")
        self._set_inputs_state("normal")

        self.status_var.set("■ STOPPED — Run terminated")
        self.status_label.config(fg=ModernTheme.DANGER)
        self._append_log("Simulation stopped.", "sys")

    def reset_simulation(self):
        self.stop_simulation()
        self.buffer = []
        self.produced_count = 0
        self.consumed_count = 0
        self.wait_events = 0
        self.race_anomalies = 0
        self._render_buffer_slots()
        self._refresh_buffer_ui()

        self.log_area.config(state="normal")
        self.log_area.delete("1.0", tk.END)
        self.log_area.config(state="disabled")

        self.status_var.set("● IDLE — Ready to start")
        self.status_label.config(fg=ModernTheme.INFO)

    def _set_inputs_state(self, state: str):
        for ent in self.entries.values():
            ent.config(state=state)
        self.safe_mode_btn.config(state=state)
        self.unsafe_mode_btn.config(state=state)

    def _wait_if_paused(self) -> bool:
        while not self.pause_event.is_set():
            if self.stop_event.is_set():
                return False
            time.sleep(0.05)
        return not self.stop_event.is_set()

    def _producer_worker(self, name: str, delay: float):
        while not self.stop_event.is_set():
            if not self._wait_if_paused():
                break

            with self.mutex:
                if self.produced_count >= self.target_items:
                    break
                item_id = self.next_item_id
                self.next_item_id += 1

            time.sleep(delay * random.uniform(0.7, 1.3))
            if self.stop_event.is_set():
                break

            item_str = f"#{item_id}·{name}"

            if self.use_sync:
                if not self.empty_sem.acquire(blocking=False):
                    self.wait_events += 1
                    self._append_log(f"{name} blocked on empty semaphore (buffer full)", "wait")
                    if not self.empty_sem.acquire(timeout=0.5):
                        continue

                with self.mutex:
                    if self.produced_count < self.target_items and len(self.buffer) < self.capacity:
                        self.buffer.append(item_str)
                        self.produced_count += 1
                        self._append_log(
                            f"{name} produced {item_str} → buffer [{len(self.buffer)}/{self.capacity}]",
                            "prod",
                        )
                        self.root.after(0, self._refresh_buffer_ui)

                self.full_sem.release()
            else:
                if self.produced_count >= self.target_items:
                    break
                if len(self.buffer) >= self.capacity:
                    self.race_anomalies += 1
                    self._append_log(
                        f"RACE ALERT: {name} overflow attempt on {item_str} (buffer full)",
                        "warn",
                    )
                else:
                    self.buffer.append(item_str)
                    self.produced_count += 1
                    self._append_log(
                        f"[UNSAFE] {name} pushed {item_str} without lock [{len(self.buffer)}/{self.capacity}]",
                        "prod",
                    )
                self.root.after(0, self._refresh_buffer_ui)

        self._append_log(f"{name} worker exited.", "sys")

    def _consumer_worker(self, name: str, delay: float):
        while not self.stop_event.is_set():
            if not self._wait_if_paused():
                break

            if self.use_sync:
                with self.mutex:
                    done = (
                        self.produced_count >= self.target_items
                        and len(self.buffer) == 0
                    )
                if done:
                    break

                if not self.full_sem.acquire(blocking=False):
                    self.wait_events += 1
                    self._append_log(f"{name} blocked on full semaphore (buffer empty)", "wait")
                    if not self.full_sem.acquire(timeout=0.5):
                        continue

                consumed_item = None
                with self.mutex:
                    if self.buffer:
                        consumed_item = self.buffer.pop(0)
                        self.consumed_count += 1
                        self._append_log(
                            f"{name} consumed {consumed_item} ← buffer [{len(self.buffer)}/{self.capacity}]",
                            "cons",
                        )
                        self.root.after(0, self._refresh_buffer_ui)

                self.empty_sem.release()

                if consumed_item:
                    time.sleep(delay * random.uniform(0.7, 1.3))
            else:
                if self.produced_count >= self.target_items and len(self.buffer) == 0:
                    break
                if not self.buffer:
                    self.race_anomalies += 1
                    self._append_log(
                        f"RACE ALERT: {name} underflow attempt on empty buffer",
                        "warn",
                    )
                else:
                    item = self.buffer.pop(0)
                    self.consumed_count += 1
                    self._append_log(
                        f"[UNSAFE] {name} popped {item} without lock [{len(self.buffer)}/{self.capacity}]",
                        "cons",
                    )
                self.root.after(0, self._refresh_buffer_ui)
                time.sleep(delay * random.uniform(0.7, 1.3))

        self._append_log(f"{name} worker exited.", "sys")


if __name__ == "__main__":
    root_window = tk.Tk()
    app = ProducerConsumerSimulator(root_window)
    root_window.mainloop()