import tkinter as tk
from tkinter import messagebox, simpledialog, filedialog, ttk
from PIL import Image, ImageTk
import json
import os
import threading
from image_generator import ImageGenerator

class ImageGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TOOL TẠO ẢNH AI (V1.0)")
        self.root.geometry("1400x900")
        self.root.configure(bg="#1e1e1e")
        
        self.current_project = None
        self.projects_dir = "projects"
        self.model_dir = "model"
        self.images_data = []
        self.image_api = ImageGenerator()
        self.is_processing = False
        self.selected_model_image = None
        
        if not os.path.exists(self.projects_dir):
            os.makedirs(self.projects_dir)
        if not os.path.exists(self.model_dir):
            os.makedirs(self.model_dir)
        
        self.create_ui()
        
    def create_ui(self):
        self.create_tabs()
        main_frame = tk.Frame(self.root, bg="#1e1e1e")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.create_left_panel(main_frame)
        self.create_right_panel(main_frame)
    
    def create_tabs(self):
        tab_frame = tk.Frame(self.root, bg="#1e1e1e")
        tab_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Tabs bên trái
        left_tabs = tk.Frame(tab_frame, bg="#1e1e1e")
        left_tabs.pack(side=tk.LEFT)
        for i, tab in enumerate(["Vận hành", "Cài đặt"]):
            tk.Button(left_tabs, text=tab, bg="#0d7dd9" if i == 0 else "#2d2d2d",
                     fg="white", font=("Arial", 10), padx=20, pady=5, relief=tk.FLAT).pack(side=tk.LEFT, padx=2)
        

        
    def create_left_panel(self, parent):
        left = tk.Frame(parent, bg="#2d2d2d", width=350)
        left.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 5))
        left.pack_propagate(False)
        
        self.add_label(left, "📁 Chọn Dự Án:")
        self.create_project_selector(left)
        self.create_settings(left)
        self.add_label(left, "📝 Prompts / Ý tưởng:")
        self.create_prompt_area(left)
        self.create_control_buttons(left)
        tk.Label(left, text="Tool Tạo Ảnh AI", bg="#2d2d2d", fg="white", font=("Arial", 8)).pack(pady=5)
    
    def add_label(self, parent, text):
        tk.Label(parent, text=text, bg="#2d2d2d", fg="white", font=("Arial", 10)).pack(anchor=tk.W, padx=10, pady=(10, 5))
    
    def create_project_selector(self, parent):
        frame = tk.Frame(parent, bg="#2d2d2d")
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Dropdown cho dự án
        self.project_var = tk.StringVar()
        self.project_dropdown = ttk.Combobox(frame, textvariable=self.project_var, font=("Arial", 10), state="readonly")
        self.project_dropdown.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.project_dropdown.bind('<<ComboboxSelected>>', self.on_project_select_dropdown)
        
        # Nút tạo mới và chọn thư mục
        btn_frame = tk.Frame(frame, bg="#2d2d2d")
        btn_frame.pack(side=tk.RIGHT, padx=(5, 0))
        tk.Button(btn_frame, text="📂", bg="#3498db", fg="white", font=("Arial", 10), command=self.browse_project, width=3).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="+", bg="#1a5490", fg="white", font=("Arial", 10), command=self.create_new_project, width=3).pack(side=tk.LEFT)
    
    def create_settings(self, parent):
        row = tk.Frame(parent, bg="#2d2d2d")
        row.pack(fill=tk.X, padx=10, pady=5)
        
        settings = [("Số ảnh:", "1"), ("Tỷ lệ:", "9:16"), ("Model:", "AI Generator")]
        for label, value in settings:
            col = tk.Frame(row, bg="#2d2d2d")
            col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)
            tk.Label(col, text=label, bg="#2d2d2d", fg="white", font=("Arial", 8)).pack()
            tk.Button(col, text=value, bg="#1a5490", fg="white", font=("Arial", 8)).pack(fill=tk.X)
        
        # Model image selector
        self.add_label(parent, "🖼️ Ảnh mẫu (Model):")
        model_frame = tk.Frame(parent, bg="#2d2d2d")
        model_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.model_preview = tk.Label(model_frame, text="Chưa chọn", bg="#1a5490", fg="white", width=18, height=5)
        self.model_preview.pack(side=tk.LEFT, padx=(0, 5))
        
        btn_frame = tk.Frame(model_frame, bg="#2d2d2d")
        btn_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tk.Button(btn_frame, text="Chọn ảnh", bg="#27ae60", fg="white", font=("Arial", 8), command=self.select_model_image).pack(fill=tk.X, pady=2)
        tk.Button(btn_frame, text="Xóa ảnh", bg="#e74c3c", fg="white", font=("Arial", 8), command=self.clear_model_image).pack(fill=tk.X, pady=2)
        
        # Load ảnh mặc định sau khi widget đã được tạo
        self.load_default_model_image()
    
    def create_prompt_area(self, parent):
        self.prompt_text = tk.Text(parent, bg="#1a5490", fg="white", font=("Arial", 9), height=4, wrap=tk.WORD)
        self.prompt_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.prompt_text.insert("1.0", "Một con mèo dễ thương đang ngồi trên bãi cỏ\nPhong cảnh núi non hùng vĩ lúc hoàng hôn")
    
    def create_control_buttons(self, parent):
        frame = tk.Frame(parent, bg="#2d2d2d")
        frame.pack(fill=tk.X, padx=10, pady=10)
        buttons = [("🖼️ Xem ảnh", "#1a5490", self.view_image), ("💾 Lưu", "#27ae60", self.save_project),
                  ("▶️ RUN ALL", "#0d7dd9", self.run_all), ("🗑️ Xóa", "#e74c3c", self.delete_images),
                  ("🗑️ XÓA ALL", "#c0392b", self.delete_all), ("⏹️ STOP", "#7f8c8d", self.stop_process),
                  ("▶️ START", "#27ae60", self.start_process)]
        for i, (text, color, cmd) in enumerate(buttons):
            tk.Button(frame, text=text, bg=color, fg="white", font=("Arial", 9, "bold"), command=cmd).grid(
                row=i//3, column=i%3, sticky="ew", padx=2, pady=2)
        for i in range(3):
            frame.columnconfigure(i, weight=1)
        
    def create_right_panel(self, parent):
        right = tk.Frame(parent, bg="#2d2d2d")
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.create_image_table(right)
        self.load_projects()
    
    def create_image_table(self, parent):
        table_frame = tk.Frame(parent, bg="#2d2d2d")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        canvas = tk.Canvas(table_frame, bg="#2d2d2d", yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=canvas.yview)
        
        self.image_list_frame = tk.Frame(canvas, bg="#2d2d2d")
        canvas.create_window((0, 0), window=self.image_list_frame, anchor=tk.NW)
        
        header_frame = tk.Frame(self.image_list_frame, bg="#1e1e1e")
        header_frame.pack(fill=tk.X, pady=(0, 5))
        for header, width in [("", 5), ("Preview", 20), ("Status", 15), ("Prompt", 50), ("Error", 15)]:
            tk.Label(header_frame, text=header, bg="#1e1e1e", fg="white", font=("Arial", 9, "bold"), width=width).pack(side=tk.LEFT, padx=2)
        
        self.image_list_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    
    def load_projects(self):
        if os.path.exists(self.projects_dir):
            projects = [d for d in os.listdir(self.projects_dir) if os.path.isdir(os.path.join(self.projects_dir, d))]
            self.project_dropdown['values'] = projects
            if projects and not self.current_project:
                self.project_dropdown.set(projects[0])
                self.current_project = projects[0]
                self.load_project_data()
    
    def on_project_select_dropdown(self, event):
        self.current_project = self.project_var.get()
        if self.current_project:
            self.load_project_data()
    
    def browse_project(self):
        folder = filedialog.askdirectory(
            initialdir=self.projects_dir,
            title="Chọn thư mục dự án"
        )
        if folder:
            project_name = os.path.basename(folder)
            self.current_project = project_name
            self.project_var.set(project_name)
            self.load_projects()
            self.load_project_data()
    
    def create_new_project(self):
        name = simpledialog.askstring("Tạo Dự Án Mới", "Nhập tên dự án:")
        if name:
            project_path = os.path.join(self.projects_dir, name)
            if not os.path.exists(project_path):
                os.makedirs(project_path)
                os.makedirs(os.path.join(project_path, "images"))
                self.load_projects()
                messagebox.showinfo("Thành công", f"Đã tạo dự án: {name}")
            else:
                messagebox.showwarning("Cảnh báo", "Dự án đã tồn tại!")
    
    def load_project_data(self):
        if not self.current_project:
            return
        
        project_file = os.path.join(self.projects_dir, self.current_project, "data.json")
        if os.path.exists(project_file):
            with open(project_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.prompt_text.delete("1.0", tk.END)
                self.prompt_text.insert("1.0", data.get("prompts", ""))
                self.images_data = data.get("images", [])
                self.update_image_list()
    
    def update_image_list(self):
        for widget in self.image_list_frame.winfo_children()[1:]:
            widget.destroy()
        
        for i, img_data in enumerate(self.images_data, 1):
            row = tk.Frame(self.image_list_frame, bg="#2d2d2d", pady=5)
            row.pack(fill=tk.X, pady=2)
            
            tk.Label(row, text=str(i), bg="#2d2d2d", fg="white", font=("Arial", 9), width=5).pack(side=tk.LEFT, padx=2)
            
            img_label = tk.Label(row, text="🖼️", bg="#1a5490", width=20, height=8)
            if img_data.get("image_path") and os.path.exists(img_data["image_path"]):
                try:
                    img = Image.open(img_data["image_path"])
                    img.thumbnail((150, 150))
                    photo = ImageTk.PhotoImage(img)
                    img_label.config(image=photo, text="")
                    img_label.image = photo
                except Exception as e:
                    print(f"Error loading image: {e}")
            img_label.pack(side=tk.LEFT, padx=2)
            
            status_text = img_data.get("status", "PENDING")
            status_color = {"SUCCESSFUL": "#00ff00", "PROCESSING": "#ffaa00", "FAILED": "#ff0000", "PENDING": "#888888"}.get(status_text, "#888888")
            tk.Label(row, text=status_text, bg="#2d2d2d", fg=status_color, font=("Arial", 9), width=15).pack(side=tk.LEFT, padx=2)
            
            prompt_text = img_data.get("prompt", "")[:60] + "..."
            tk.Label(row, text=prompt_text, bg="#2d2d2d", fg="white", font=("Arial", 8), width=50, anchor=tk.W).pack(side=tk.LEFT, padx=2)
            
            error_text = img_data.get("error", "")[:50] if img_data.get("error") else ""
            error_label = tk.Label(row, text=error_text, bg="#2d2d2d", fg="#ff6666", font=("Arial", 7), width=20, anchor=tk.W, wraplength=150)
            error_label.pack(side=tk.LEFT, padx=2)
            if img_data.get("error"):
                def show_error_detail(err):
                    # Tạo dialog hiển thị lỗi
                    error_dialog = tk.Toplevel(self.root)
                    error_dialog.title("Chi tiết lỗi")
                    error_dialog.geometry("500x300")
                    error_dialog.configure(bg="#2d2d2d")
                    
                    tk.Label(error_dialog, text="Chi tiết lỗi:", bg="#2d2d2d", fg="white", font=("Arial", 12, "bold")).pack(pady=10)
                    
                    # Text area hiển thị lỗi
                    text_frame = tk.Frame(error_dialog, bg="#2d2d2d")
                    text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
                    
                    error_text_area = tk.Text(text_frame, bg="#1a5490", fg="white", font=("Arial", 9), wrap=tk.WORD)
                    error_text_area.pack(fill=tk.BOTH, expand=True)
                    error_text_area.insert("1.0", err)
                    error_text_area.config(state=tk.NORMAL)  # Cho phép select và copy
                    
                    # Nút copy
                    def copy_error():
                        self.root.clipboard_clear()
                        self.root.clipboard_append(err)
                        messagebox.showinfo("Đã copy", "Nội dung lỗi đã được copy vào clipboard!")
                    
                    btn_frame = tk.Frame(error_dialog, bg="#2d2d2d")
                    btn_frame.pack(fill=tk.X, padx=10, pady=10)
                    tk.Button(btn_frame, text="📋 Copy", bg="#3498db", fg="white", font=("Arial", 10, "bold"), command=copy_error).pack(side=tk.LEFT, padx=5)
                    tk.Button(btn_frame, text="Đóng", bg="#e74c3c", fg="white", font=("Arial", 10, "bold"), command=error_dialog.destroy).pack(side=tk.LEFT, padx=5)
                
                error_label.bind("<Button-1>", lambda e, err=img_data.get("error"): show_error_detail(err))
    
    def save_project(self):
        if not self.current_project:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn dự án!")
            return
        
        data = {"prompts": self.prompt_text.get("1.0", tk.END).strip(), "images": self.images_data}
        project_file = os.path.join(self.projects_dir, self.current_project, "data.json")
        with open(project_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        messagebox.showinfo("Thành công", "Đã lưu dự án!")
    
    def view_image(self):
        messagebox.showinfo("Xem Ảnh", "Chức năng xem ảnh")
    
    def run_all(self):
        messagebox.showinfo("Run All", "Bắt đầu tạo tất cả ảnh...")
    
    def delete_images(self):
        if messagebox.askyesno("Xác nhận", "Xóa ảnh đã chọn?"):
            messagebox.showinfo("Xóa", "Đã xóa ảnh")
    
    def delete_all(self):
        if messagebox.askyesno("Xác nhận", "Xóa tất cả ảnh?"):
            self.images_data = []
            self.update_image_list()
    
    def stop_process(self):
        self.is_processing = False
        messagebox.showinfo("Stop", "Đã dừng tiến trình")
    
    def select_model_image(self):
        file_path = filedialog.askopenfilename(
            initialdir=self.model_dir,
            title="Chọn ảnh mẫu",
            filetypes=(("Image files", "*.jpg *.jpeg *.png"), ("All files", "*.*"))
        )
        if file_path:
            self.selected_model_image = file_path
            try:
                img = Image.open(file_path)
                display_width = 150
                display_height = 250
                
                img_ratio = img.width / img.height
                display_ratio = display_width / display_height
                
                if img_ratio > display_ratio:
                    new_width = display_width
                    new_height = int(display_width / img_ratio)
                else:
                    new_height = display_height
                    new_width = int(display_height * img_ratio)
                
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.model_preview.config(image=photo, text="", width=new_width, height=new_height)
                self.model_preview.image = photo
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể tải ảnh: {e}")
    
    def clear_model_image(self):
        self.selected_model_image = None
        self.model_preview.config(image="", text="Chưa chọn", width=18, height=5)
        self.model_preview.image = None
    
    def load_default_model_image(self):
        default_image = os.path.join(self.model_dir, "model.jpg")
        if os.path.exists(default_image):
            self.selected_model_image = default_image
            try:
                img = Image.open(default_image)
                display_width = 150
                display_height = 250
                img_ratio = img.width / img.height
                display_ratio = display_width / display_height
                if img_ratio > display_ratio:
                    new_width = display_width
                    new_height = int(display_width / img_ratio)
                else:
                    new_height = display_height
                    new_width = int(display_height * img_ratio)
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.model_preview.config(image=photo, text="", width=new_width, height=new_height)
                self.model_preview.image = photo
            except:
                pass
    

    
    def start_process(self):
        if not self.current_project:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn dự án!")
            return
        
        prompts = self.prompt_text.get("1.0", tk.END).strip()
        if not prompts:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập prompts!")
            return
        
        if self.is_processing:
            messagebox.showwarning("Cảnh báo", "Đang xử lý, vui lòng đợi!")
            return
        
        
        self.is_processing = True
        thread = threading.Thread(target=self.process_images, args=(prompts,))
        thread.daemon = True
        thread.start()
    
    def process_images(self, prompts):
        lines = [line.strip() for line in prompts.split('\n') if line.strip()]
        self.images_data = []
        
        for i, prompt in enumerate(lines):
            if not self.is_processing:
                break
            
            img_data = {"id": str(i + 1), "prompt": prompt, "status": "PROCESSING"}
            self.images_data.append(img_data)
            self.root.after(0, self.update_image_list)
            
            try:
                result = self.image_api.create_image(prompt, model_image=self.selected_model_image)
                
                image_path = os.path.join(self.projects_dir, self.current_project, "images", f"image_{i+1}.png")
                if self.image_api.download_image(result, image_path):
                    img_data["status"] = "SUCCESSFUL"
                    img_data["image_path"] = image_path
                else:
                    img_data["status"] = "FAILED"
                    img_data["error"] = "Không thể tải ảnh"
            except Exception as e:
                img_data["status"] = "FAILED"
                img_data["error"] = str(e)
            
            self.root.after(0, self.update_image_list)
        
        self.is_processing = False
        self.root.after(0, lambda: messagebox.showinfo("Hoàn thành", f"Đã xử lý {len(lines)} ảnh!"))

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageGeneratorApp(root)
    root.mainloop()
