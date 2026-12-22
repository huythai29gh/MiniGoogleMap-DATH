import os
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

from graph import Graph

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FINAL_DATA_FILE = os.path.join(BASE_DIR, "datafinal.txt")
DEFAULT_DATA_FILE = FINAL_DATA_FILE if os.path.exists(FINAL_DATA_FILE) else os.path.join(BASE_DIR, "data.txt")


class MiniMapsApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Mini Google Maps - Tim Duong Di Ngan Nhat (Dijkstra)")
        self.root.geometry("1360x800")
        self.root.configure(bg="#f1f5f9")

        self.current_file = DEFAULT_DATA_FILE
        self.graph = Graph()
        self.current_path: list[str] = []

        self.show_edge_labels = tk.BooleanVar(value=True)
        self.show_node_names = tk.BooleanVar(value=True)
        self._pan_start: tuple[float, float] | None = None
        self._base_xlim: tuple[float, float] | None = None
        self._base_ylim: tuple[float, float] | None = None
        self._last_draw_time: float = 0.0

        self._setup_styles()
        self._build_ui()
        self._initial_load()

    def _setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background="#f1f5f9")
        style.configure("Card.TLabelframe", background="#ffffff", borderwidth=1, relief="solid")
        style.configure(
            "Card.TLabelframe.Label",
            background="#ffffff",
            foreground="#0f172a",
            font=("Segoe UI", 9, "bold"),
        )
        style.configure("TLabel", background="#ffffff", foreground="#334155", font=("Segoe UI", 9))
        style.configure("Header.TLabel", background="#f1f5f9", foreground="#1d4ed8", font=("Segoe UI", 13, "bold"))
        style.configure("Sub.TLabel", background="#f1f5f9", foreground="#64748b", font=("Segoe UI", 8))

        style.configure("TButton", font=("Segoe UI", 9), padding=(6, 4))
        style.configure(
            "Primary.TButton",
            background="#2563eb",
            foreground="#ffffff",
            font=("Segoe UI", 9, "bold"),
            padding=(8, 6),
        )
        style.map("Primary.TButton", background=[("active", "#1d4ed8")])

        style.configure("Treeview", font=("Segoe UI", 8), rowheight=22, fieldbackground="#ffffff")
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 8, "bold"),
            background="#e2e8f0",
            foreground="#0f172a",
        )

    def _build_ui(self):
        left_frame = ttk.Frame(self.root, padding=(10, 8), width=390)
        left_frame.pack(side=tk.LEFT, fill=tk.Y)
        left_frame.pack_propagate(False)

        ttk.Label(left_frame, text="MINI GOOGLE MAPS", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            left_frame,
            text="Dinh tuyen do thi & Thuat toan Dijkstra (Q7 - Q8)",
            style="Sub.TLabel",
        ).pack(anchor="w", pady=(0, 6))

        right_frame = ttk.Frame(self.root, padding=(0, 8, 10, 8))
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # --- 1. Quan ly File ---
        file_box = ttk.LabelFrame(left_frame, text=" 1. Nhap / Xuat File Du Lieu ", style="Card.TLabelframe", padding=8)
        file_box.pack(fill=tk.X, pady=4)

        self.lbl_file = ttk.Label(file_box, text="File: ...", foreground="#2563eb", font=("Segoe UI", 9, "bold"))
        self.lbl_file.pack(anchor="w", pady=(0, 5))

        btn_row = tk.Frame(file_box, bg="#ffffff")
        btn_row.pack(fill=tk.X)
        ttk.Button(btn_row, text="Nap mac dinh", command=self.reload_default).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=1)
        ttk.Button(btn_row, text="Mo file...", command=self.open_other_file).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=1)
        ttk.Button(btn_row, text="Luu file", command=self.save_current_file).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=1)

        # --- 2. Tim duong ngan nhat ---
        find_box = ttk.LabelFrame(left_frame, text=" 2. Tim Duong Toi Uu (Dijkstra) ", style="Card.TLabelframe", padding=8)
        find_box.pack(fill=tk.X, pady=4)
        find_box.columnconfigure(1, weight=1)

        ttk.Label(find_box, text="Diem di:").grid(row=0, column=0, sticky="w", pady=2, padx=(0, 6))
        self.cb_start = ttk.Combobox(find_box, state="readonly")
        self.cb_start.grid(row=0, column=1, sticky="ew", pady=2)

        ttk.Label(find_box, text="Diem den:").grid(row=1, column=0, sticky="w", pady=2, padx=(0, 6))
        self.cb_end = ttk.Combobox(find_box, state="readonly")
        self.cb_end.grid(row=1, column=1, sticky="ew", pady=2)

        ttk.Button(
            find_box,
            text="Tim duong ngan nhat",
            style="Primary.TButton",
            command=self.find_shortest_path,
        ).grid(row=2, column=0, columnspan=2, sticky="ew", pady=6)

        self.lbl_result = tk.Label(
            find_box,
            text="Lo trinh: Chua tim kiem",
            bg="#eff6ff",
            fg="#1e3a8a",
            justify="left",
            anchor="w",
            wraplength=340,
            padx=8,
            pady=6,
            font=("Segoe UI", 8, "bold"),
        )
        self.lbl_result.grid(row=3, column=0, columnspan=2, sticky="ew")

        # --- 3. Cap nhat tac duong ---
        traffic_box = ttk.LabelFrame(
            left_frame,
            text=" 3. Mo Phong Tac Duong (Weight = d x he so) ",
            style="Card.TLabelframe",
            padding=8,
        )
        traffic_box.pack(fill=tk.X, pady=4)

        ttk.Label(traffic_box, text="Dinh 1:").grid(row=0, column=0, sticky="w")
        self.cb_tu = ttk.Combobox(traffic_box, state="readonly", width=7)
        self.cb_tu.grid(row=0, column=1, padx=3)

        ttk.Label(traffic_box, text="Dinh 2:").grid(row=0, column=2, sticky="w")
        self.cb_tv = ttk.Combobox(traffic_box, state="readonly", width=7)
        self.cb_tv.grid(row=0, column=3, padx=3)

        ttk.Label(traffic_box, text="He so:").grid(row=1, column=0, sticky="w", pady=5)
        self.ent_factor = ttk.Entry(traffic_box, width=10)
        self.ent_factor.insert(0, "2.5")
        self.ent_factor.grid(row=1, column=1, pady=5)

        ttk.Button(traffic_box, text="Cap nhat tac duong", command=self.apply_traffic).grid(
            row=1, column=2, columnspan=2, sticky="ew", padx=3
        )

        # --- 4. Nhap / Xoa Dia diem & Tuyen duong ---
        edit_box = ttk.LabelFrame(left_frame, text=" 4. Nhap / Chinh Sua Du Lieu Ban Do ", style="Card.TLabelframe", padding=8)
        edit_box.pack(fill=tk.X, pady=4)

        ttk.Label(edit_box, text="Dia diem (ID, Ten dia diem, X, Y):").pack(anchor="w")
        self.ent_vertex = ttk.Entry(edit_box)
        self.ent_vertex.pack(fill=tk.X, pady=2)

        v_btn_row = tk.Frame(edit_box, bg="#ffffff")
        v_btn_row.pack(fill=tk.X, pady=(0, 6))
        ttk.Button(v_btn_row, text="+ Them / Sua dinh", command=self.add_or_update_vertex).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=1)
        ttk.Button(v_btn_row, text="- Xoa dinh (ID)", command=self.delete_vertex).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=1)

        ttk.Label(edit_box, text="Duong di (ID1, ID2, Khoang cach):").pack(anchor="w")
        self.ent_edge = ttk.Entry(edit_box)
        self.ent_edge.pack(fill=tk.X, pady=2)

        e_btn_row = tk.Frame(edit_box, bg="#ffffff")
        e_btn_row.pack(fill=tk.X)
        ttk.Button(e_btn_row, text="+ Them / Sua duong", command=self.add_or_update_edge).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=1)
        ttk.Button(e_btn_row, text="- Xoa duong (ID1,ID2)", command=self.delete_edge).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=1)

        # --- 5. Bang danh sach dia diem ---
        list_box = ttk.LabelFrame(left_frame, text=" 5. Danh Sach Dia Diem Hien Co ", style="Card.TLabelframe", padding=6)
        list_box.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

        self.tree = ttk.Treeview(list_box, columns=("id", "name", "coord"), show="headings", height=6)
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Ten dia diem")
        self.tree.heading("coord", text="Toa do (X,Y)")
        self.tree.column("id", width=38, anchor="center")
        self.tree.column("name", width=190)
        self.tree.column("coord", width=115, anchor="center")
        self.tree.pack(fill=tk.BOTH, expand=True)

        # --- Khung ban do toan phan ---
        map_container = tk.Frame(right_frame, bg="#ffffff", bd=1, relief="solid")
        map_container.pack(fill=tk.BOTH, expand=True)

        top_bar = tk.Frame(map_container, bg="#f8fafc", padx=8, pady=4)
        top_bar.pack(fill=tk.X)

        ttk.Button(top_bar, text="+ Phong to", width=11, command=lambda: self.zoom_center(0.75)).pack(side=tk.LEFT, padx=2)
        ttk.Button(top_bar, text="- Thu nho", width=11, command=lambda: self.zoom_center(1.33)).pack(side=tk.LEFT, padx=2)
        ttk.Button(top_bar, text="Toan canh", width=11, command=self.reset_zoom).pack(side=tk.LEFT, padx=2)

        tk.Checkbutton(
            top_bar,
            text="Hien ten dia diem",
            variable=self.show_node_names,
            command=lambda: self.draw_map(preserve_view=True),
            bg="#f8fafc",
            font=("Segoe UI", 8),
        ).pack(side=tk.LEFT, padx=(10, 4))

        tk.Checkbutton(
            top_bar,
            text="Hien khoang cach",
            variable=self.show_edge_labels,
            command=lambda: self.draw_map(preserve_view=True),
            bg="#f8fafc",
            font=("Segoe UI", 8),
        ).pack(side=tk.LEFT, padx=4)

        tk.Label(
            top_bar,
            text="Lan chuot Zoom | Giu chuot trai keo Pan",
            bg="#f8fafc",
            fg="#64748b",
            font=("Segoe UI", 8),
        ).pack(side=tk.RIGHT)

        self.fig, self.ax = plt.subplots(figsize=(9.5, 7.2), dpi=100)
        self.fig.patch.set_facecolor("#f8fafc")
        self.fig.subplots_adjust(left=0.02, right=0.98, top=0.93, bottom=0.02)

        self.canvas = FigureCanvasTkAgg(self.fig, master=map_container)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        toolbar_frame = tk.Frame(map_container, bg="#f8fafc")
        toolbar_frame.pack(fill=tk.X)
        toolbar = NavigationToolbar2Tk(self.canvas, toolbar_frame)
        toolbar.update()

        self.canvas.mpl_connect("scroll_event", self._on_scroll_zoom)
        self.canvas.mpl_connect("button_press_event", self._on_mouse_press)
        self.canvas.mpl_connect("motion_notify_event", self._on_mouse_move)
        self.canvas.mpl_connect("button_release_event", self._on_mouse_release)

    # --- Nhan loai dia diem sach (khong dung emoji gay loi font) ---
    def _get_place_style(self, vid: str, name: str) -> tuple[str, str, str]:
        low = name.lower()
        if any(k in low for k in ["đh", "đại học", "cao đẳng", "trường", "stu", "rmit"]):
            badge, base_color = "[TR]", "#2563eb"
        elif any(k in low for k in ["bệnh viện", "y tế", "fv"]):
            badge, base_color = "[BV]", "#0891b2"
        elif any(k in low for k in ["mall", "chợ", "lotte", "siêu thị", "parcmall"]):
            badge, base_color = "[TM]", "#7c3aed"
        elif any(k in low for k in ["cầu", "ngã tư", "bến xe"]):
            badge, base_color = "[CA]", "#0284c7"
        elif any(k in low for k in ["công viên", "khu dân cư"]):
            badge, base_color = "[CV]", "#059669"
        elif any(k in low for k in ["nhà thờ", "chùa"]):
            badge, base_color = "[NT]", "#d97706"
        elif any(k in low for k in ["quận ủy", "khu chế xuất"]):
            badge, base_color = "[HC]", "#4f46e5"
        else:
            badge, base_color = "[ĐĐ]", "#3b82f6"

        if self.current_path:
            if vid == self.current_path[0]:
                return "[ĐI]", "#16a34a", "#bbf7d0"
            if vid == self.current_path[-1]:
                return "[ĐẾN]", "#dc2626", "#fecaca"
            if vid in self.current_path:
                return badge, "#ea580c", "#fed7aa"

        return badge, base_color, "#ffffff"

    # --- Zoom & Pan ---
    def _request_view_update(self, force: bool = False):
        now = time.perf_counter()
        if not force and (now - self._last_draw_time) < 0.025:
            return
        self._last_draw_time = now
        self.canvas.draw_idle()

    def _on_scroll_zoom(self, event):
        if event.inaxes != self.ax or event.xdata is None or event.ydata is None:
            return
        scale = 0.8 if event.button == "up" else 1.25
        x0, x1 = self.ax.get_xlim()
        y0, y1 = self.ax.get_ylim()
        w, h = x1 - x0, y1 - y0
        if w <= 0 or h <= 0:
            return

        xdata, ydata = event.xdata, event.ydata
        nw, nh = w * scale, h * scale
        relx = (x1 - xdata) / w
        rely = (y1 - ydata) / h

        self.ax.set_xlim(xdata - nw * (1 - relx), xdata + nw * relx)
        self.ax.set_ylim(ydata - nh * (1 - rely), ydata + nh * rely)
        self._request_view_update(force=True)

    def zoom_center(self, scale: float):
        x0, x1 = self.ax.get_xlim()
        y0, y1 = self.ax.get_ylim()
        cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        hw, hh = (x1 - x0) * scale * 0.5, (y1 - y0) * scale * 0.5
        self.ax.set_xlim(cx - hw, cx + hw)
        self.ax.set_ylim(cy - hh, cy + hh)
        self._request_view_update(force=True)

    def reset_zoom(self):
        if self._base_xlim and self._base_ylim:
            self.ax.set_xlim(self._base_xlim)
            self.ax.set_ylim(self._base_ylim)
            self._request_view_update(force=True)
        else:
            self.draw_map(preserve_view=False)

    def _on_mouse_press(self, event):
        if event.inaxes == self.ax and event.button == 1 and event.xdata is not None and event.ydata is not None:
            self._pan_start = (event.xdata, event.ydata)

    def _on_mouse_move(self, event):
        if self._pan_start is None or event.inaxes != self.ax or event.xdata is None or event.ydata is None:
            return
        dx = event.xdata - self._pan_start[0]
        dy = event.ydata - self._pan_start[1]
        x0, x1 = self.ax.get_xlim()
        y0, y1 = self.ax.get_ylim()
        self.ax.set_xlim(x0 - dx, x1 - dx)
        self.ax.set_ylim(y0 - dy, y1 - dy)
        self._request_view_update(force=False)

    def _on_mouse_release(self, event):
        if self._pan_start is not None:
            self._pan_start = None
            self._request_view_update(force=True)

    # --- Du lieu & Dijkstra ---
    def _initial_load(self):
        try:
            self.graph.load_from_file(self.current_file)
            self._refresh_all()
        except Exception as exc:
            messagebox.showwarning("Thong bao", f"Chua nap duoc file mac dinh:\n{exc}")

    def _refresh_all(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for vid, v in self.graph.vertices.items():
            badge, _, _ = self._get_place_style(vid, v.name)
            self.tree.insert("", tk.END, values=(vid, f"{badge} {v.name}", f"({v.x:.4f}, {v.y:.4f})"))

        display_items = [f"{vid} - {v.name}" for vid, v in self.graph.vertices.items()]
        ids = list(self.graph.vertices.keys())

        self.cb_start["values"] = display_items
        self.cb_end["values"] = display_items
        self.cb_tu["values"] = ids
        self.cb_tv["values"] = ids

        if display_items:
            self.cb_start.current(0)
            self.cb_end.current(len(display_items) - 1)
        if ids:
            self.cb_tu.current(0)
            self.cb_tv.current(min(1, len(ids) - 1))

        self.lbl_file.config(text=f"File: {os.path.basename(self.current_file)} ({len(ids)} dia diem)")
        self.draw_map(preserve_view=False)

    def _extract_id(self, combo_val: str) -> str:
        return combo_val.split(" - ")[0].strip() if combo_val else ""

    def reload_default(self):
        try:
            self.current_file = DEFAULT_DATA_FILE
            self.graph.load_from_file(self.current_file)
            self.current_path = []
            self.lbl_result.config(text=f"Lo trinh: Da nap lai tu {os.path.basename(self.current_file)}")
            self._refresh_all()
        except Exception as exc:
            messagebox.showerror("Loi doc file", str(exc))

    def open_other_file(self):
        path = filedialog.askopenfilename(
            initialdir=BASE_DIR,
            title="Chon file du lieu ban do",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if path:
            try:
                self.current_file = path
                self.graph.load_from_file(self.current_file)
                self.current_path = []
                self._refresh_all()
            except Exception as exc:
                messagebox.showerror("Loi doc file", str(exc))

    def save_current_file(self):
        try:
            self.graph.save_to_file(self.current_file)
            messagebox.showinfo("Thanh cong", f"Da xuat du lieu ra file:\n{self.current_file}")
        except Exception as exc:
            messagebox.showerror("Loi luu file", str(exc))

    def find_shortest_path(self):
        u = self._extract_id(self.cb_start.get())
        v = self._extract_id(self.cb_end.get())
        res = self.graph.dijkstra(u, v)

        if len(res) == 3:
            cost, real_dist, path = res
        else:
            cost, path = res
            real_dist = cost

        self.current_path = path

        if not path or cost == float("inf"):
            self.lbl_result.config(text=f"Khong co duong di tu {u} den {v}.")
        else:
            names = [f"{pid} ({self.graph.vertices[pid].name})" for pid in path]
            self.lbl_result.config(
                text=f"Tong trong so ngan nhat: {cost:.1f} (Khoang cach: {real_dist:.1f}m)\n"
                     f"Lo trinh: {' -> '.join(names)}"
            )
        self.draw_map(preserve_view=True)

    def apply_traffic(self):
        u, v = self.cb_tu.get().strip(), self.cb_tv.get().strip()
        try:
            factor = float(self.ent_factor.get().strip())
            if factor <= 0:
                raise ValueError("He so phai lon hon 0.")
            self.graph.update_traffic(u, v, factor)
            if self.current_path:
                self.find_shortest_path()
            else:
                self.draw_map(preserve_view=True)
        except Exception as exc:
            messagebox.showwarning("Khong the cap nhat", str(exc))

    def add_or_update_vertex(self):
        parts = [p.strip() for p in self.ent_vertex.get().split(",")]
        if len(parts) != 4:
            messagebox.showwarning("Sai dinh dang", "Nhap dung mau: ID, Ten dia diem, X, Y")
            return
        try:
            vid, name, x, y = parts[0], parts[1], float(parts[2]), float(parts[3])
            self.graph.add_vertex(vid, name, x, y)
            self.ent_vertex.delete(0, tk.END)
            self._refresh_all()
        except ValueError:
            messagebox.showwarning("Loi du lieu", "Toa do X va Y phai la so.")

    def delete_vertex(self):
        vid = self.ent_vertex.get().split(",")[0].strip()
        if not vid or vid not in self.graph.vertices:
            messagebox.showwarning("Loi", "Nhap ID dinh can xoa vao o tren.")
            return
        self.graph.remove_vertex(vid)
        self.current_path = []
        self.ent_vertex.delete(0, tk.END)
        self._refresh_all()

    def add_or_update_edge(self):
        parts = [p.strip() for p in self.ent_edge.get().split(",")]
        if len(parts) != 3:
            messagebox.showwarning("Sai dinh dang", "Nhap dung mau: ID1, ID2, Khoang cach")
            return
        try:
            u, v, dist = parts[0], parts[1], float(parts[2])
            if dist <= 0:
                raise ValueError("Khoang cach phai > 0")
            self.graph.add_edge(u, v, dist)
            self.ent_edge.delete(0, tk.END)
            self.draw_map(preserve_view=True)
        except Exception as exc:
            messagebox.showwarning("Loi du lieu", str(exc))

    def delete_edge(self):
        parts = [p.strip() for p in self.ent_edge.get().split(",")]
        if len(parts) < 2:
            messagebox.showwarning("Sai dinh dang", "Nhap ID1, ID2 can xoa vao o tren.")
            return
        self.graph.remove_edge(parts[0], parts[1])
        self.current_path = []
        self.ent_edge.delete(0, tk.END)
        self.draw_map(preserve_view=True)

    # --- Ve ban do tran khung + Nhan sach ---
    def draw_map(self, preserve_view: bool = False):
        prev_xlim = self.ax.get_xlim() if preserve_view else None
        prev_ylim = self.ax.get_ylim() if preserve_view else None

        self.ax.clear()
        self.ax.set_aspect("auto")
        self.ax.set_facecolor("#eef2f6")
        self.ax.grid(True, linestyle=":", linewidth=0.6, color="#cbd5e1", alpha=0.75)

        if not self.graph.vertices:
            self.ax.text(0.5, 0.5, "Chua co du lieu ban do", ha="center", va="center", transform=self.ax.transAxes)
            self.canvas.draw()
            return

        pos = {vid: (v.y, v.x) for vid, v in self.graph.vertices.items()}
        seen_edges = set()
        path_edges = set()
        for i in range(len(self.current_path) - 1):
            a, b = self.current_path[i], self.current_path[i + 1]
            path_edges.add((a, b))
            path_edges.add((b, a))

        for u, edges in self.graph.adj_list.items():
            if u not in pos:
                continue
            ux, uy = pos[u]
            for e in edges:
                v = e.target
                if v not in pos:
                    continue
                pair = tuple(sorted((u, v)))
                if pair in seen_edges:
                    continue
                seen_edges.add(pair)

                vx, vy = pos[v]
                is_opt = (u, v) in path_edges
                congested = e.traffic_factor > 1.0

                if is_opt:
                    self.ax.plot([ux, vx], [uy, vy], color="#fecaca", linewidth=7.0, alpha=0.85, zorder=2)
                    self.ax.plot([ux, vx], [uy, vy], color="#dc2626", linewidth=3.5, alpha=1.0, zorder=3)
                elif congested:
                    self.ax.plot([ux, vx], [uy, vy], color="#f97316", linewidth=2.4, linestyle="--", alpha=0.95, zorder=2)
                else:
                    self.ax.plot([ux, vx], [uy, vy], color="#94a3b8", linewidth=1.8, alpha=0.85, zorder=1)

                if self.show_edge_labels.get():
                    mx, my = (ux + vx) * 0.5, (uy + vy) * 0.5
                    lbl = f"{e.weight:.0f}m (x{e.traffic_factor})" if congested else f"{e.weight:.0f}m"
                    self.ax.text(
                        mx, my, lbl,
                        fontsize=6.8, color="#475569", ha="center", va="center",
                        bbox=dict(boxstyle="round,pad=0.12", fc="#ffffff", ec="none", alpha=0.8),
                        zorder=4,
                    )

        path_set = set(self.current_path)
        xs, ys, sizes, colors, edgecolors = [], [], [], [], []
        for vid, v in self.graph.vertices.items():
            px, py = pos[vid]
            badge, color, border_color = self._get_place_style(vid, v.name)
            is_key = bool(self.current_path and (vid == self.current_path[0] or vid == self.current_path[-1]))

            xs.append(px)
            ys.append(py)
            sizes.append(480 if is_key else (360 if vid in path_set else 290))
            colors.append(color)
            edgecolors.append(border_color)

            self.ax.text(
                px, py, vid,
                ha="center", va="center", color="white", fontsize=8, fontweight="bold", zorder=6,
            )

            if self.show_node_names.get():
                self.ax.annotate(
                    f"{badge} {v.name}",
                    xy=(px, py),
                    xytext=(0, 10),
                    textcoords="offset points",
                    ha="center", va="bottom",
                    fontsize=7.3,
                    fontweight="bold" if vid in path_set else "normal",
                    color="#0f172a",
                    zorder=7,
                )

        self.ax.scatter(xs, ys, s=sizes, c=colors, edgecolors=edgecolors, linewidths=1.8, zorder=5)

        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        pad_x = max((max_x - min_x) * 0.05, 0.002)
        pad_y = max((max_y - min_y) * 0.06, 0.002)

        self.ax.set_title(
            "Ban Do Giao Thong Q7 - Q8  |  Do: Duong toi uu   Cam dut: Tac duong   [DI] Di   [DEN] Den",
            fontsize=9.5, fontweight="bold", color="#0f172a", pad=6,
        )
        self.ax.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)
        for spine in self.ax.spines.values():
            spine.set_edgecolor("#cbd5e1")

        if preserve_view and prev_xlim and prev_ylim:
            self.ax.set_xlim(prev_xlim)
            self.ax.set_ylim(prev_ylim)
        else:
            self.ax.set_xlim(min_x - pad_x, max_x + pad_x)
            self.ax.set_ylim(min_y - pad_y, max_y + pad_y)
            self._base_xlim = self.ax.get_xlim()
            self._base_ylim = self.ax.get_ylim()

        self.canvas.draw()


if __name__ == "__main__":
    root = tk.Tk()
    app = MiniMapsApp(root)
    root.mainloop()