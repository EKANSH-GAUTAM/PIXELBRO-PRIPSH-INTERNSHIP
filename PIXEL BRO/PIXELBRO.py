import os
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
from io import BytesIO
import gc

# --- MASTER CONFIG ---
ctk.set_appearance_mode("Dark") 
ctk.set_default_color_theme("blue") 

class PixelBro(ctk.CTk):
    # --- 1. CORE LOGIC ENGINES ---
    def log(self, msg):
        try:
            if hasattr(self, 'log_box'):
                self.log_box.configure(state="normal")
                self.log_box.insert("end", f"[PIXEL_BRO_OS] > {msg}\n")
                self.log_box.see("end")
                self.log_box.configure(state="disabled")
        except: pass

    def reset_current(self):
        """Feature: Defaults all changes for the current selected asset only."""
        if not self.files or self.current_img is None: return
        self.r_slider.set(1.0); self.g_slider.set(1.0); self.b_slider.set(1.0)
        self.bright_slider.set(1.0); self.contrast_slider.set(1.0)
        self.wm_alpha_slider.set(160); self.wm_size_slider.set(8)
        self.pos_var.set("bottom_right")
        self.format_menu.set("JPEG"); self.q_slider.set(85)
        if self.current_idx in self.vault: del self.vault[self.current_idx]
        self.update_q(85); self.update_alpha(160)
        self.recalculate_size()
        self.log(f"ASSET {self.current_idx + 1} DEFAULTS RESTORED.")

    def clear_ws(self):
        self.files = []; self.current_img = None; self.current_idx = 0; self.vault = {}
        self.orig_display.configure(image="", text="[SOURCE RAW ASSET]")
        self.prev_display.configure(image="", text="[PRO RENDER PREVIEW]")
        self.in_data_lbl.configure(text="INPUT SOURCE DATA: 0 KB | 0x0")
        self.out_size_lbl.configure(text="RENDER ESTIMATE: 0 KB")
        self.reduction_lbl.configure(text="REDUCTION: 0% | INTEGRITY: 100%")
        self.nav_label.configure(text="IMAGE 0 / 0")
        self.log("WORKSPACE PURGED. SYSTEM READY.")

    def save_to_vault(self):
        if not self.files or self.current_img is None: return
        self.vault[self.current_idx] = {
            "r": self.r_slider.get(), "g": self.g_slider.get(), "b": self.b_slider.get(),
            "bright": self.bright_slider.get(), "contrast": self.contrast_slider.get(),
            "pos": self.pos_var.get(), "wm_txt": self.t_entry.get(),
            "wm_alpha": self.wm_alpha_slider.get(), "wm_size": self.wm_size_slider.get(),
            "w": self.w_entry.get(), "h": self.h_entry.get(), 
            "fmt": self.format_menu.get(), "q": self.q_slider.get(), "dpi": self.dpi_entry.get()
        }

    def recall_from_vault(self):
        if self.current_idx in self.vault:
            s = self.vault[self.current_idx]
            self.r_slider.set(s["r"]); self.g_slider.set(s["g"]); self.b_slider.set(s["b"])
            self.bright_slider.set(s["bright"]); self.contrast_slider.set(s["contrast"])
            self.pos_var.set(s["pos"]); self.t_entry.delete(0, "end"); self.t_entry.insert(0, s["wm_txt"])
            self.wm_alpha_slider.set(s["wm_alpha"]); self.wm_size_slider.set(s["wm_size"])
            self.w_entry.delete(0, "end"); self.w_entry.insert(0, s["w"])
            self.h_entry.delete(0, "end"); self.h_entry.insert(0, s["h"])
            self.format_menu.set(s["fmt"]); self.q_slider.set(s["q"])
            self.dpi_entry.delete(0, "end"); self.dpi_entry.insert(0, s["dpi"])
            self.update_q(s["q"]); self.update_alpha(s["wm_alpha"])

    def apply_social(self, choice):
        presets = {"Instagram Post": (1080, 1080), "Instagram Story": (1080, 1920), "YouTube Thumb": (1280, 720)}
        if choice in presets:
            w, h = presets[choice]
            self.w_entry.delete(0, "end"); self.w_entry.insert(0, str(w))
            self.h_entry.delete(0, "end"); self.h_entry.insert(0, str(h))
            self.recalculate_size()

    # --- 2. LOADING & NAVIGATION ---
    def pick_files(self):
        paths = filedialog.askopenfilenames(title="❖ SELECT ASSETS")
        if paths:
            self.files = list(paths); self.current_idx = 0; self.vault = {} 
            self.load_selected_index()
            self.log(f"BATCH LOADED: {len(self.files)} FILES READY.")

    def load_selected_index(self):
        if not self.files: return
        try:
            path = self.files[self.current_idx]
            with open(path, 'rb') as f: img_bytes = BytesIO(f.read())
            img = Image.open(img_bytes).convert("RGB")
            self.current_img = img; self.orig_w, self.orig_h = img.size
            self.nav_label.configure(text=f"IMAGE {self.current_idx + 1} / {len(self.files)}")
            self.in_data_lbl.configure(text=f"INPUT SOURCE DATA: {os.path.getsize(path)/1024:.1f} KB | {self.orig_w}x{self.orig_h}")
            src_p = img.copy(); src_p.thumbnail((800, 600))
            self.orig_display.configure(image=ctk.CTkImage(src_p, size=(600,400)), text="")
            if self.current_idx in self.vault: self.recall_from_vault()
            self.recalculate_size(); self.update_idletasks()
        except Exception as e: self.log(f"LOAD ERROR: {e}")

    def next_img(self):
        if self.files and self.current_idx < len(self.files) - 1:
            self.save_to_vault(); self.current_idx += 1; self.load_selected_index()

    def prev_img(self):
        if self.files and self.current_idx > 0:
            self.save_to_vault(); self.current_idx -= 1; self.load_selected_index()

    # --- 3. UI ARCHITECTURE ---
    def __init__(self):
        super().__init__()
        self.title("PIXEL BRO - Master Suite v25.5")
        self.geometry("1650x1000")
        self.configure(fg_color="#24292e") 
        self.files = []; self.current_img = None; self.current_idx = 0; self.vault = {}
        self.quality_var = ctk.StringVar(value="QUALITY INTENSITY: 85%")
        self.wm_alpha_var = ctk.StringVar(value="WATERMARK OPACITY: 60%")
        self.grid_columnconfigure(1, weight=1); self.grid_rowconfigure(0, weight=1)
        self.setup_sidebar(); self.setup_workspace(); self.setup_architect_panel()
        self.log("SYSTEM ONLINE. ALL MASTER LABELS RESTORED.")

    def setup_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=240, fg_color="#1b1f23")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        ctk.CTkLabel(self.sidebar, text="❖ PIXEL BRO", font=("Impact", 35), text_color="#00d2ff").pack(pady=40)
        ctk.CTkButton(self.sidebar, text="📂 (+) IMPORT ASSETS", fg_color="#2f363d", height=50, corner_radius=12, command=self.pick_files).pack(padx=20, pady=10, fill="x")
        ctk.CTkButton(self.sidebar, text="🔄 RESET CURRENT", fg_color="#3e444d", hover_color="#5a6370", height=45, corner_radius=12, command=self.reset_current).pack(padx=20, pady=10, fill="x")
        self.run_btn = ctk.CTkButton(self.sidebar, text="🚀 ENGAGE ENGINE", fg_color="#00d2ff", text_color="#000000", font=("Arial", 14, "bold"), height=60, corner_radius=12, command=self.start_thread).pack(padx=20, pady=15, fill="x")
        ctk.CTkButton(self.sidebar, text="🗑 CLEAR WORKSPACE", fg_color="#3e444d", height=45, corner_radius=12, command=self.clear_ws).pack(padx=20, pady=10, fill="x")
        self.open_folder_btn = ctk.CTkButton(self.sidebar, text="✅ VIEW OUTPUT", fg_color="#28a745", height=50, corner_radius=12, command=self.open_output)

    def setup_workspace(self):
        self.workspace = ctk.CTkFrame(self, fg_color="transparent"); self.workspace.grid(row=0, column=1, padx=25, pady=25, sticky="nsew")
        self.workspace.grid_rowconfigure(1, weight=1); self.workspace.grid_columnconfigure(0, weight=1)
        self.hud = ctk.CTkFrame(self.workspace, fg_color="#2f363d", height=90, corner_radius=20, border_width=1, border_color="#444d56"); self.hud.grid(row=0, column=0, sticky="ew", pady=(0, 25))
        self.in_data_lbl = ctk.CTkLabel(self.hud, text="INPUT SOURCE DATA", font=("Consolas", 12), text_color="#d1d5da"); self.in_data_lbl.pack(side="left", padx=25)
        self.out_size_lbl = ctk.CTkLabel(self.hud, text="RENDER ESTIMATE: 0 KB", font=("Arial", 18, "bold"), text_color="#00d2ff"); self.out_size_lbl.pack(side="left", expand=True)
        self.reduction_lbl = ctk.CTkLabel(self.hud, text="REDUCTION: 0% | INTEGRITY: 100%", font=("Arial", 11, "bold"), text_color="#28a745"); self.reduction_lbl.pack(side="right", padx=25)
        self.view_area = ctk.CTkFrame(self.workspace, fg_color="#1b1f23", corner_radius=25, border_width=1, border_color="#444d56"); self.view_area.grid(row=1, column=0, sticky="nsew")
        self.view_area.grid_columnconfigure((0,1), weight=1); self.view_area.grid_rowconfigure(0, weight=1)
        self.orig_display = ctk.CTkLabel(self.view_area, text="[SOURCE RAW ASSET]", text_color="#586069"); self.orig_display.grid(row=0, column=0, padx=15, pady=15)
        self.prev_display = ctk.CTkLabel(self.view_area, text="[PRO RENDER PREVIEW]", text_color="#586069"); self.prev_display.grid(row=0, column=1, padx=15, pady=15)
        self.nav_frame = ctk.CTkFrame(self.workspace, fg_color="transparent"); self.nav_frame.grid(row=2, column=0, pady=15)
        ctk.CTkButton(self.nav_frame, text="⏪ PREVIOUS", width=120, command=self.prev_img, fg_color="#2f363d").pack(side="left", padx=10)
        self.nav_label = ctk.CTkLabel(self.nav_frame, text="IMAGE 0 / 0", font=("Arial", 12, "bold")); self.nav_label.pack(side="left", padx=20)
        ctk.CTkButton(self.nav_frame, text="NEXT ⏩", width=120, command=self.next_img, fg_color="#2f363d").pack(side="left", padx=10)
        self.footer = ctk.CTkFrame(self, height=150, corner_radius=20, fg_color="#2f363d", border_width=1, border_color="#444d56"); self.footer.grid(row=1, column=0, columnspan=3, sticky="ew", padx=25, pady=(0, 25))
        self.log_box = ctk.CTkTextbox(self.footer, fg_color="transparent", text_color="#d1d5da", font=("Consolas", 12), state="disabled"); self.log_box.pack(fill="both", padx=20, pady=15)

    def setup_architect_panel(self):
        self.arch = ctk.CTkFrame(self, width=420, fg_color="#1b1f23"); self.arch.grid(row=0, column=2, sticky="nsew")
        self.mode_tabs = ctk.CTkTabview(self.arch, height=300, corner_radius=15, fg_color="#2f363d", segmented_button_selected_color="#00d2ff"); self.mode_tabs.pack(fill="x", padx=15, pady=15)
        t1 = self.mode_tabs.add("BY SIZE")
        df = ctk.CTkFrame(t1, fg_color="transparent"); df.pack(fill="x", pady=5)
        self.w_entry = self.add_labeled_entry(df, "Target Width (px)", "0", self.sync_height, "left"); self.h_entry = self.add_labeled_entry(df, "Target Height (px)", "0", self.sync_width, "right")
        self.link_var = ctk.BooleanVar(value=True); ctk.CTkCheckBox(t1, text="Link Aspect Ratio Proportions", variable=self.link_var, text_color="#ffffff").pack(pady=5)
        t2 = self.mode_tabs.add("SOCIAL"); self.social_menu = ctk.CTkComboBox(t2, values=["Instagram Post", "Instagram Story", "YouTube Thumb"], command=self.apply_social); self.social_menu.pack(fill="x", padx=25, pady=10)

        self.studio = ctk.CTkTabview(self.arch, corner_radius=15, fg_color="#2f363d", segmented_button_selected_color="#28a745"); self.studio.pack(fill="both", expand=True, padx=15, pady=5)
        v_tab = self.studio.add("VISUAL"); v = ctk.CTkScrollableFrame(v_tab, fg_color="transparent"); v.pack(fill="both", expand=True)
        ctk.CTkLabel(v, text="RGB INTENSITY ENGINE", font=("Arial", 11, "bold"), text_color="#00d2ff").pack(pady=5)
        self.r_slider = self.add_smooth_slider(v, "Red Channel Intensity", "#ef4444"); self.g_slider = self.add_smooth_slider(v, "Green Channel Intensity", "#28a745"); self.b_slider = self.add_smooth_slider(v, "Blue Channel Intensity", "#00d2ff")
        ctk.CTkLabel(v, text="GLOBAL IMAGE FILTERS", font=("Arial", 11, "bold"), text_color="#d1d5da").pack(pady=10)
        self.bright_slider = self.add_smooth_slider(v, "Global Brightness Level", "#ffffff"); self.contrast_slider = self.add_smooth_slider(v, "Dynamic Contrast Balance", "#ffffff")
        
        i_tab = self.studio.add("IDENTITY"); i = ctk.CTkScrollableFrame(i_tab, fg_color="transparent"); i.pack(fill="both", expand=True)
        ctk.CTkLabel(i, text="9-POINT POSITIONING GRID", font=("Arial", 11, "bold"), text_color="#00d2ff").pack(pady=5)
        self.pos_var = ctk.StringVar(value="bottom_right"); grid = ctk.CTkFrame(i, fg_color="transparent"); grid.pack()
        pos_list = [("top_left",0,0),("top_center",0,1),("top_right",0,2),("mid_left",1,0),("mid_center",1,1),("mid_right",1,2),("bottom_left",2,0),("bottom_center",2,1),("bottom_right",2,2)]
        for p, r, c in pos_list: ctk.CTkRadioButton(grid, text="", variable=self.pos_var, value=p, width=22, command=self.recalculate_size, fg_color="#00d2ff").grid(row=r, column=c, padx=6, pady=6)
        self.t_entry = ctk.CTkEntry(i, placeholder_text="© Your Branding"); self.t_entry.pack(fill="x", padx=25, pady=5); self.t_entry.bind("<KeyRelease>", lambda e: self.recalculate_size())
        ctk.CTkLabel(i, text="Watermark Scale (%)", font=("Arial", 10), text_color="#00d2ff").pack()
        self.wm_size_slider = ctk.CTkSlider(i, from_=1, to=50, height=22, button_color="#00d2ff", command=lambda x: self.recalculate_size()); self.wm_size_slider.set(8); self.wm_size_slider.pack(padx=25, pady=8, fill="x")
        self.wm_alpha_slider = self.add_smooth_slider(i, "Watermark Opacity", "#00d2ff", is_opacity=True); self.prefix_entry = ctk.CTkEntry(i); self.prefix_entry.insert(0, "PRO_"); self.prefix_entry.pack(fill="x", padx=25, pady=5)
        
        e_tab = self.studio.add("ENGINE"); e = ctk.CTkScrollableFrame(e_tab, fg_color="transparent"); e.pack(fill="both", expand=True)
        ctk.CTkLabel(e, text="EXPORT ENCODING PROTOCOL", font=("Arial", 11, "bold"), text_color="#00d2ff").pack(pady=10)
        self.format_menu = ctk.CTkComboBox(e, values=["JPEG", "PNG", "WEBP"]); self.format_menu.set("JPEG"); self.format_menu.pack(pady=5)
        ctk.CTkLabel(e, textvariable=self.quality_var, font=("Arial", 12, "bold"), text_color="#28a745").pack(pady=5)
        self.q_slider = self.add_smooth_slider(e, "Encoding Quality", "#28a745", is_quality=True)
        ctk.CTkLabel(e, text="TARGET PRINT RESOLUTION (DPI)", font=("Arial", 10), text_color="#d1d5da").pack(pady=5)
        self.dpi_entry = ctk.CTkEntry(e); self.dpi_entry.insert(0, "300"); self.dpi_entry.pack(pady=5, padx=25, fill="x")

    # --- 4. HELPERS & RENDERING ---
    def add_labeled_entry(self, master, lbl, val, callback, side):
        f = ctk.CTkFrame(master, fg_color="transparent"); f.pack(side=side, expand=True, fill="x", padx=5)
        ctk.CTkLabel(f, text=lbl, font=("Arial", 10), text_color="#d1d5da").pack(); e = ctk.CTkEntry(f); e.insert(0, val); e.bind("<KeyRelease>", callback); e.pack(fill="x"); return e

    def add_smooth_slider(self, master, txt, clr, is_quality=False, is_opacity=False):
        ctk.CTkLabel(master, text=txt, font=("Arial", 10), text_color=clr).pack()
        cmd = self.update_q if is_quality else (self.update_alpha if is_opacity else lambda x: self.recalculate_size())
        s = ctk.CTkSlider(master, from_=1 if is_quality else 0, to=100 if is_quality else (255 if is_opacity else 2.0), height=22, button_color=clr, command=cmd); s.set(85 if is_quality else (160 if is_opacity else 1.0)); s.pack(padx=25, pady=8, fill="x"); return s

    def update_q(self, val): self.quality_var.set(f"QUALITY INTENSITY: {int(val)}%"); self.recalculate_size()
    def update_alpha(self, val): self.wm_alpha_var.set(f"WATERMARK OPACITY: {int((val/255)*100)}%"); self.recalculate_size()

    def sync_height(self, e):
        if self.link_var.get() and self.current_img:
            try: nw = int(self.w_entry.get()); self.h_entry.delete(0, "end"); self.h_entry.insert(0, str(int((self.orig_h/self.orig_w)*nw)))
            except: pass
        self.recalculate_size()

    def sync_width(self, e):
        if self.link_var.get() and self.current_img:
            try: nh = int(self.h_entry.get()); self.w_entry.delete(0, "end"); self.w_entry.insert(0, str(int((self.orig_w/self.orig_h)*nh)))
            except: pass
        self.recalculate_size()

    def apply_pro_logic(self, img, s=None):
        try:
            r_v = s["r"] if s else self.r_slider.get(); g_v = s["g"] if s else self.g_slider.get(); b_v = s["b"] if s else self.b_slider.get()
            br_v = s["bright"] if s else self.bright_slider.get(); ct_v = s["contrast"] if s else self.contrast_slider.get()
            txt = s["wm_txt"] if s else self.t_entry.get(); alp = int(s["wm_alpha"]) if s else int(self.wm_alpha_slider.get()); pos = s["pos"] if s else self.pos_var.get()
            sz_pct = (s["wm_size"] if s else self.wm_size_slider.get()) / 100
            r, g, b = img.split(); r = r.point(lambda i: i * r_v); g = g.point(lambda i: i * g_v); b = b.point(lambda i: i * b_v); img = Image.merge("RGB", (r, g, b))
            img = ImageEnhance.Brightness(img).enhance(br_v); img = ImageEnhance.Contrast(img).enhance(ct_v)
            if txt:
                overlay = Image.new("RGBA", img.size, (0, 0, 0, 0)); draw = ImageDraw.Draw(overlay); f_s = int(img.height * sz_pct)
                try: font = ImageFont.truetype("arial.ttf", f_s)
                except: font = ImageFont.load_default()
                bbox = draw.textbbox((0,0), txt, font=font); m = int(img.width * 0.02)
                coords = {"top_left": (m, m), "top_center": (img.width//2, m), "top_right": (img.width-m, m), "mid_left": (m, img.height//2), "mid_center": (img.width//2, img.height//2), "mid_right": (img.width-m, img.height//2), "bottom_left": (m, img.height-m), "bottom_center": (img.width//2, img.height-m), "bottom_right": (img.width-m, img.height-m)}
                draw.text(coords.get(pos, (m, m)), txt, fill=(255,255,255, alp), font=font)
                img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
        except: pass
        return img

    def recalculate_size(self, *args):
        if self.current_img is None: return
        try:
            preview_img = self.current_img.copy(); preview_img.thumbnail((800, 600)); render_img = self.apply_pro_logic(preview_img)
            buf = BytesIO(); q_val = int(self.q_slider.get())
            render_img.save(buf, format="JPEG", quality=q_val); buf.seek(0); visible_img = Image.open(buf)
            self.prev_display.configure(image=ctk.CTkImage(visible_img, size=(600, 400)), text="")
            tw = int(self.w_entry.get()) if self.w_entry.get().isdigit() and int(self.w_entry.get()) > 0 else self.orig_w
            th = int(self.h_entry.get()) if self.h_entry.get().isdigit() and int(self.h_entry.get()) > 0 else self.orig_h
            est_out = (buf.tell() / (render_img.width * render_img.height)) * (tw * th); in_s = os.path.getsize(self.files[self.current_idx])
            self.out_size_lbl.configure(text=f"RENDER ESTIMATE: {est_out/1024:.1f} KB"); self.reduction_lbl.configure(text=f"REDUCTION: {int(max(0, (1 - (est_out / in_s)) * 100))}% | INTEGRITY: {int((tw/self.orig_w)*100)}%"); buf.close()
        except: pass

    # --- 5. BATCH ENGINE ---
    def start_thread(self): 
        self.save_to_vault(); threading.Thread(target=self.run_batch, daemon=True).start()

    def run_batch(self):
        if not self.files: return
        self.log("ENGAGING ENGINE... PROCESSING.")
        try:
            base_dir = os.path.dirname(self.files[0]); self.last_output_dir = os.path.join(base_dir, "BRO_VAULT_EXPORT"); os.makedirs(self.last_output_dir, exist_ok=True)
            q_v = int(self.q_slider.get()); fmt = self.format_menu.get().upper(); pre = self.prefix_entry.get(); dpi_v = int(self.dpi_entry.get()) if self.dpi_entry.get().isdigit() else 300
            for idx, f_path in enumerate(self.files):
                s = self.vault.get(idx, None); w = int(s["w"]) if (s and s["w"].isdigit() and int(s["w"]) > 0) else int(self.w_entry.get()); h = int(s["h"]) if (s and s["h"].isdigit() and int(s["h"]) > 0) else int(self.h_entry.get())
                with Image.open(f_path) as img:
                    if w > 0 and h > 0: img = img.convert("RGB").resize((w, h), Image.LANCZOS)
                    else: img = img.convert("RGB")
                    img = self.apply_pro_logic(img, s); save_name = f"{pre}{os.path.basename(f_path)}"; save_p = os.path.join(self.last_output_dir, save_name)
                    img.save(save_p, format=fmt, quality=q_v, dpi=(dpi_v, dpi_v))
                self.log(f"SAVED {idx+1}/{len(self.files)}: {save_name}"); gc.collect() 
            self.log("MISSION ACCOMPLISHED, BRO!"); self.after(0, lambda: self.show_completion_popup()); self.after(0, lambda: self.open_folder_btn.pack(padx=20, pady=10, fill="x"))
        except Exception as e: self.log(f"FATAL ENGINE ERROR: {str(e)}")

    def show_completion_popup(self):
        if messagebox.askyesno("MISSION ACCOMPLISHED", "Batch processing complete!\n\nWould you like to open the output folder now?"): self.open_output()

    def open_output(self): 
        if self.last_output_dir: os.startfile(self.last_output_dir)

if __name__ == "__main__":
    app = PixelBro()
    app.mainloop()