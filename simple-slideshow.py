import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image
from PIL.ExifTags import TAGS
from customtkinter import CTkImage
import json
import os

# Set the appearance and color theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")

class SlideshowApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Simple Slideshow Viewer")
        self.config = self.load_config()
        self.current_folder = self.config.get("last_folder", "")
        self.geometry(self.config.get("geometry", "1000x700"))

        # State variables
        self.image_list = []
        self.counter = self.config.get("last_image_index", 0)
        self.is_slideshow_active = False
        self.delay_ms = 10000

        # Layout Configuration
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar (Settings) ---
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.sidebar.grid_columnconfigure(0, weight=1)
        self.sidebar.grid_columnconfigure(1, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar, text="Settings", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, columnspan=2, padx=20, pady=(30, 30))

        # Folder Section
        self.folder_label = ctk.CTkLabel(self.sidebar, text="Folder:", font=ctk.CTkFont(size=13, weight="bold"))
        self.folder_label.grid(row=1, column=0, padx=20, pady=(10, 0), sticky="w")

        self.folder_path_display = ctk.CTkLabel(self.sidebar, text=self.current_folder if self.current_folder else "None", 
                                                  font=ctk.CTkFont(size=11), wraplength=200, justify="left")
        self.folder_path_display.grid(row=2, column=0, columnspan=2, padx=20, pady=(0, 10), sticky="w")

        self.select_btn = ctk.CTkButton(self.sidebar, text="Select Folder", command=self.select_folder)
        self.select_btn.grid(row=3, column=0, columnspan=2, padx=20, pady=(0, 20))

        # Controls Section
        self.info_label = ctk.CTkLabel(self.sidebar, text="Controls:", font=ctk.CTkFont(size=14, weight="bold"))
        self.info_label.grid(row=4, column=0, columnspan=2, padx=20, pady=(0, 5), sticky="w")
        
        self.controls_text = "Arrows: Prev/Next\nSpace: Next"
        self.controls_label = ctk.CTkLabel(self.sidebar, text=self.controls_text, font=ctk.CTkFont(size=12))
        self.controls_label.grid(row=5, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="w")

        # Slideshow Section
        self.slideshow_label = ctk.CTkLabel(self.sidebar, text="Slideshow:", font=ctk.CTkFont(size=14, weight="bold"))
        self.slideshow_label.grid(row=6, column=0, columnspan=2, padx=20, pady=(10, 5), sticky="w")

        self.slideshow_switch = ctk.CTkSwitch(self.sidebar, text="Auto Play", command=self.toggle_slideshow)
        self.slideshow_switch.grid(row=7, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="w")

        self.delay_label = ctk.CTkLabel(self.sidebar, text="Interval (s):", font=ctk.CTkFont(size=13))
        self.delay_label.grid(row=8, column=0, padx=20, pady=(5, 0), sticky="w")

        self.delay_slider = ctk.CTkSlider(self.sidebar, from_=1, to=120, number_of_steps=120, command=self.update_delay)
        self.delay_slider.grid(row=9, column=0,columnspan=2, padx=10, pady=(5, 0), sticky="e")

        self.delay_value_label = ctk.CTkLabel(self.sidebar, text="10 s", font=ctk.CTkFont(size=12))
        self.delay_value_label.grid(row=10, column=1, padx=20, pady=(0, 20), sticky="e")

        # Metadata Section
        self.meta_label = ctk.CTkLabel(self.sidebar, text="Metadata:", font=ctk.CTkFont(size=14, weight="bold"))
        self.meta_label.grid(row=11, column=0, columnspan=2, padx=20, pady=(20, 5), sticky="w")

        self.size_label = ctk.CTkLabel(self.sidebar, text="-", font=ctk.CTkFont(size=12))
        self.size_label.grid(row=12, column=0, padx=20, pady=2, sticky="w")

        self.model_label = ctk.CTkLabel(self.sidebar, text="-", font=ctk.CTkFont(size=12))
        self.model_label.grid(row=12, column=1, padx=20, pady=2, sticky="w")

        self.aperture_label = ctk.CTkLabel(self.sidebar, text="-", font=ctk.CTkFont(size=12))
        self.aperture_label.grid(row=13, column=1, padx=20, pady=2, sticky="w")

        self.focal_length_label = ctk.CTkLabel(self.sidebar, text="-", font=ctk.CTkFont(size=12))
        self.focal_length_label.grid(row=13, column=0, padx=20, pady=2, sticky="w")

        self.iso_label = ctk.CTkLabel(self.sidebar, text="-", font=ctk.CTkFont(size=12))
        self.iso_label.grid(row=14, column=0, padx=20, pady=(5, 20), sticky="w")

        self.file_info_label = ctk.CTkLabel(self.sidebar, text="-", font=ctk.CTkFont(size=12))
        self.file_info_label.grid(row=14, column=1, padx=20, pady=(5, 20), sticky="w")

        # --- Main Content Area ---
        self.main_content = ctk.CTkFrame(self, corner_radius=10)
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        # Image display
        self.image_label = ctk.CTkLabel(self.main_content, text="", text_color="white", fg_color="black")
        self.image_label.pack(expand=True, fill="both", padx=10, pady=10)
        
        # Bind resize event to update image
        self.image_label.bind("<Configure>", lambda e: self.display_image())

        # Bottom Info
        self.status_label = ctk.CTkLabel(self.main_content, text="No images loaded", font=ctk.CTkFont(size=16), text_color="white")
        self.status_label.pack(pady=10)

        # Navigation Buttons
        self.nav_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.nav_frame.pack(pady=10)

        self.prev_btn = ctk.CTkButton(self.nav_frame, text="< Previous", command=lambda: self.change_image(-1))
        self.prev_btn.grid(row=0, column=0, padx=10)

        self.next_btn = ctk.CTkButton(self.nav_frame, text="Next >", command=lambda: self.change_image(1))
        self.next_btn.grid(row=0, column=1, padx=10)

        # Bindings
        self.bind_keys()

        # Initial Load
        self.load_images_from_folder()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def toggle_slideshow(self):
        self.is_slideshow_active = self.slideshow_switch.get()
        if self.is_slideshow_active:
            self.run_auto_slideshow()
        else:
            self.stop_auto_slideshow()

    def update_delay(self, value):
        self.delay_ms = int(value) * 1000
        self.delay_value_label.configure(text=f"{int(value)} s")

    def run_auto_slideshow(self):
        if self.is_slideshow_active and self.image_list:
            self.change_image(1)
            self.after(self.delay_ms, self.run_auto_slideshow)

    def stop_auto_slideshow(self):
        pass

    def load_config(self):
        config_data = {"last_folder": "", "geometry": "1000x700", "last_image_index": 0}
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    config_data.update(json.load(f))
            except Exception as e:
                print(f"Warning: Could not read config file: {e}")
        return config_data

    def save_config(self, path, geometry="", last_image_index=0):
        try:
            with open(CONFIG_FILE, "w") as f:
                json.dump({"last_folder": path, "geometry": geometry, "last_image_index": last_image_index}, f)
        except PermissionError:
            messagebox.showwarning("Permission Denied", 
                                   f"Could not save settings to {CONFIG_FILE}.\n"
                                   "The application will continue to run, but won't remember these settings next time.")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred while saving config: {e}")

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.current_folder = folder
            self.config["last_folder"] = folder
            self.save_config(folder, self.geometry())
            self.folder_path_display.configure(text=folder)
            self.load_images_from_folder()

    def load_images_from_folder(self):
        self.image_list = []
        self.image_paths = []
        if not self.current_folder or not os.path.exists(self.current_folder):
            self.status_label.configure(text="Please select a valid folder.")
            return

        valid_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.bmp')
        
        # List of folders to scan: the main folder and its immediate subfolders
        folders_to_scan = [self.current_folder]
        
        # Add immediate subfolders
        try:
            for entry in os.scandir(self.current_folder):
                if entry.is_dir():
                    folders_to_scan.append(entry.path)
        except Exception as e:
            print(f"Error scanning subfolders: {e}")

        # Collect all valid files from these folders
        all_files = []
        for folder in folders_to_scan:
            try:
                for entry in os.scandir(folder):
                    if entry.is_file() and entry.name.lower().endswith(valid_extensions):
                        all_files.append(entry.path)
            except Exception as e:
                print(f"Error scanning folder {folder}: {e}")

        # Sort files by path to maintain a somewhat consistent order
        all_files.sort()

        for path in all_files:
            try:
                img = Image.open(path)
                self.image_list.append(img)
                self.image_paths.append(path)
            except Exception as e:
                print(f"Error loading {path}: {e}")

        if self.image_list:
            # Check if we should resume from the last image
            # We resume if the folder hasn't changed and the index is valid
            saved_idx = self.config.get("last_image_index", 0)
            if self.current_folder == self.config.get("last_folder", "") and 0 <= saved_idx < len(self.image_list):
                self.counter = saved_idx
            else:
                self.counter = 0
            
            self.display_image()
            if self.is_slideshow_active:
                self.run_auto_slideshow()
        else:
            self.status_label.configure(text="No images found in this folder.")

    def display_image(self):
        if not self.image_list:
            return

        img = self.image_list[self.counter]
        path = self.image_paths[self.counter]
        
        # Get current dimensions of the image label
        win_w = self.image_label.winfo_width()
        win_h = self.image_label.winfo_height()
        
        # Fallback to a sensible default if not yet rendered
        if win_w <= 1 or win_h <= 1:
            win_w, win_h = 800, 500

        img_w, img_h = img.size
        
        # Calculate scale factor to fit image within the window dimensions
        # while maintaining aspect ratio
        scale = min(win_w / img_w, win_h / img_h)
        
        # Calculate new size
        new_size = (max(1, int(img_w * scale)), max(1, int(img_h * scale)))
        
        try:
            # Resize using PIL
            img_resized = img.resize(new_size, Image.Resampling.LANCZOS)
            
            # Use CTkImage for proper HighDPI scaling
            self.tk_img = CTkImage(light_image=img_resized, dark_image=img_resized, size=new_size)
        except MemoryError:
            self.status_label.configure(text="Error: Image too large to display.", text_color="red")
            # Fallback to a small version if possible, or just don't update the image
            self.tk_img = None
            return
        except Exception as e:
            self.status_label.configure(text=f"Error loading image: {e}", text_color="red")
            return
        
        self.image_label.configure(image=self.tk_img)
        
        # Update Metadata Labels
        if self.image_list:
            img = self.image_list[self.counter]
            try:
                exif_data = img._getexif()
                if exif_data:
                    exif = {TAGS.get(k, k): str(v) for k, v in exif_data.items() if k in TAGS}
                    self.size_label.configure(text=f"{img.width}x{img.height}")
                    self.model_label.configure(text=exif.get("Model", "N/A"))
                    self.aperture_label.configure(text=f"f/{exif.get('FNumber', 'N/A')}")
                    self.focal_length_label.configure(text=f"{exif.get('FocalLength', 'N/A')} mm")
                    self.iso_label.configure(text=f"ISO {exif.get('ISOSpeedRatings', 'N/A')}")
                    file_ext = os.path.splitext(path)[1].replace('.', '')
                    file_size = os.path.getsize(path) / (1024 * 1024)
                    self.file_info_label.configure(text=f"{file_ext} ({file_size:.1f} MB)")
                else:
                    self.size_label.configure(text=f"{img.width}x{img.height}")
                    self.model_label.configure(text="No EXIF")
                    self.aperture_label.configure(text="-")
                    self.focal_length_label.configure(text="-")
                    self.iso_label.configure(text="-")
                    self.file_info_label.configure(text="No Info")
            except Exception:
                pass

        self.status_label.configure(
            text=f"Image {self.counter + 1} of {len(self.image_list)}"
        )

    def change_image(self, delta):
        if not self.image_list:
            return
        
        self.counter += delta
        
        if self.counter >= len(self.image_list):
            self.counter = 0
        elif self.counter < 0:
            self.counter = len(self.image_list) - 1
            
        self.display_image()

    def bind_keys(self):
        self.bind("<Left>", lambda e: self.change_image(-1))
        self.bind("<Right>", lambda e: self.change_image(1))
        self.bind("<space>", lambda e: self.change_image(1))

    def on_close(self):
        self.save_config(self.current_folder, self.geometry(), self.counter)
        self.destroy()

if __name__ == "__main__":
    app = SlideshowApp()
    app.mainloop()
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image
from PIL.ExifTags import TAGS
from customtkinter import CTkImage
import json
import os

# Set the appearance and color theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")

class SlideshowApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Simple Slideshow Viewer")
        self.config = self.load_config()
        self.current_folder = self.config.get("last_folder", "")
        self.geometry(self.config.get("geometry", "1000x700"))

        # State variables
        self.image_list = []
        self.counter = self.config.get("last_image_index", 0)
        self.is_slideshow_active = False
        self.delay_ms = 10000

        # Layout Configuration
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar (Settings) ---
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.sidebar.grid_columnconfigure(0, weight=1)
        self.sidebar.grid_columnconfigure(1, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar, text="Settings", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, columnspan=2, padx=20, pady=(30, 30))

        # Folder Section
        self.folder_label = ctk.CTkLabel(self.sidebar, text="Folder:", font=ctk.CTkFont(size=13, weight="bold"))
        self.folder_label.grid(row=1, column=0, padx=20, pady=(10, 0), sticky="w")

        self.folder_path_display = ctk.CTkLabel(self.sidebar, text=self.current_folder if self.current_folder else "None", 
                                                  font=ctk.CTkFont(size=11), wraplength=200, justify="left")
        self.folder_path_display.grid(row=2, column=0, columnspan=2, padx=20, pady=(0, 10), sticky="w")

        self.select_btn = ctk.CTkButton(self.sidebar, text="Select Folder", command=self.select_folder)
        self.select_btn.grid(row=3, column=0, columnspan=2, padx=20, pady=(0, 20))

        # Controls Section
        self.info_label = ctk.CTkLabel(self.sidebar, text="Controls:", font=ctk.CTkFont(size=14, weight="bold"))
        self.info_label.grid(row=4, column=0, columnspan=2, padx=20, pady=(0, 5), sticky="w")
        
        self.controls_text = "Arrows: Prev/Next\nSpace: Next"
        self.controls_label = ctk.CTkLabel(self.sidebar, text=self.controls_text, font=ctk.CTkFont(size=12))
        self.controls_label.grid(row=5, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="w")

        # Slideshow Section
        self.slideshow_label = ctk.CTkLabel(self.sidebar, text="Slideshow:", font=ctk.CTkFont(size=14, weight="bold"))
        self.slideshow_label.grid(row=6, column=0, columnspan=2, padx=20, pady=(10, 5), sticky="w")

        self.slideshow_switch = ctk.CTkSwitch(self.sidebar, text="Auto Play", command=self.toggle_slideshow)
        self.slideshow_switch.grid(row=7, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="w")

        self.delay_label = ctk.CTkLabel(self.sidebar, text="Interval (s):", font=ctk.CTkFont(size=13))
        self.delay_label.grid(row=8, column=0, padx=20, pady=(5, 0), sticky="w")

        self.delay_slider = ctk.CTkSlider(self.sidebar, from_=1, to=120, number_of_steps=120, command=self.update_delay)
        self.delay_slider.grid(row=9, column=0,columnspan=2, padx=10, pady=(5, 0), sticky="e")

        self.delay_value_label = ctk.CTkLabel(self.sidebar, text="10 s", font=ctk.CTkFont(size=12))
        self.delay_value_label.grid(row=10, column=1, padx=20, pady=(0, 20), sticky="e")

        # Metadata Section
        self.meta_label = ctk.CTkLabel(self.sidebar, text="Metadata:", font=ctk.CTkFont(size=14, weight="bold"))
        self.meta_label.grid(row=11, column=0, columnspan=2, padx=20, pady=(20, 5), sticky="w")

        self.size_label = ctk.CTkLabel(self.sidebar, text="-", font=ctk.CTkFont(size=12))
        self.size_label.grid(row=12, column=0, padx=20, pady=2, sticky="w")

        self.model_label = ctk.CTkLabel(self.sidebar, text="-", font=ctk.CTkFont(size=12))
        self.model_label.grid(row=12, column=1, padx=20, pady=2, sticky="w")

        self.aperture_label = ctk.CTkLabel(self.sidebar, text="-", font=ctk.CTkFont(size=12))
        self.aperture_label.grid(row=13, column=1, padx=20, pady=2, sticky="w")

        self.focal_length_label = ctk.CTkLabel(self.sidebar, text="-", font=ctk.CTkFont(size=12))
        self.focal_length_label.grid(row=13, column=0, padx=20, pady=2, sticky="w")

        self.iso_label = ctk.CTkLabel(self.sidebar, text="-", font=ctk.CTkFont(size=12))
        self.iso_label.grid(row=14, column=0, padx=20, pady=(5, 20), sticky="w")

        self.file_info_label = ctk.CTkLabel(self.sidebar, text="-", font=ctk.CTkFont(size=12))
        self.file_info_label.grid(row=14, column=1, padx=20, pady=(5, 20), sticky="w")

        # --- Main Content Area ---
        self.main_content = ctk.CTkFrame(self, corner_radius=10)
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        # Image display
        self.image_label = ctk.CTkLabel(self.main_content, text="", text_color="white", fg_color="black")
        self.image_label.pack(expand=True, fill="both", padx=10, pady=10)
        
        # Bind resize event to update image
        self.image_label.bind("<Configure>", lambda e: self.display_image())

        # Bottom Info
        self.status_label = ctk.CTkLabel(self.main_content, text="No images loaded", font=ctk.CTkFont(size=16), text_color="white")
        self.status_label.pack(pady=10)

        # Navigation Buttons
        self.nav_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.nav_frame.pack(pady=10)

        self.prev_btn = ctk.CTkButton(self.nav_frame, text="< Previous", command=lambda: self.change_image(-1))
        self.prev_btn.grid(row=0, column=0, padx=10)

        self.next_btn = ctk.CTkButton(self.nav_frame, text="Next >", command=lambda: self.change_image(1))
        self.next_btn.grid(row=0, column=1, padx=10)

        # Bindings
        self.bind_keys()

        # Initial Load
        self.load_images_from_folder()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def toggle_slideshow(self):
        self.is_slideshow_active = self.slideshow_switch.get()
        if self.is_slideshow_active:
            self.run_auto_slideshow()
        else:
            self.stop_auto_slideshow()

    def update_delay(self, value):
        self.delay_ms = int(value) * 1000
        self.delay_value_label.configure(text=f"{int(value)} s")

    def run_auto_slideshow(self):
        if self.is_slideshow_active and self.image_list:
            self.change_image(1)
            self.after(self.delay_ms, self.run_auto_slideshow)

    def stop_auto_slideshow(self):
        pass

    def load_config(self):
        config_data = {"last_folder": "", "geometry": "1000x700", "last_image_index": 0}
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    config_data.update(json.load(f))
            except Exception as e:
                print(f"Warning: Could not read config file: {e}")
        return config_data

    def save_config(self, path, geometry="", last_image_index=0):
        try:
            with open(CONFIG_FILE, "w") as f:
                json.dump({"last_folder": path, "geometry": geometry, "last_image_index": last_image_index}, f)
        except PermissionError:
            messagebox.showwarning("Permission Denied", 
                                   f"Could not save settings to {CONFIG_FILE}.\n"
                                   "The application will continue to run, but won't remember these settings next time.")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred while saving config: {e}")

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.current_folder = folder
            self.config["last_folder"] = folder
            self.save_config(folder, self.geometry())
            self.folder_path_display.configure(text=folder)
            self.load_images_from_folder()

    def load_images_from_folder(self):
        self.image_list = []
        self.image_paths = []
        if not self.current_folder or not os.path.exists(self.current_folder):
            self.status_label.configure(text="Please select a valid folder.")
            return

        valid_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.bmp')
        
        # List of folders to scan: the main folder and its immediate subfolders
        folders_to_scan = [self.current_folder]
        
        # Add immediate subfolders
        try:
            for entry in os.scandir(self.current_folder):
                if entry.is_dir():
                    folders_to_scan.append(entry.path)
        except Exception as e:
            print(f"Error scanning subfolders: {e}")

        # Collect all valid files from these folders
        all_files = []
        for folder in folders_to_scan:
            try:
                for entry in os.scandir(folder):
                    if entry.is_file() and entry.name.lower().endswith(valid_extensions):
                        all_files.append(entry.path)
            except Exception as e:
                print(f"Error scanning folder {folder}: {e}")

        # Sort files by path to maintain a somewhat consistent order
        all_files.sort()

        for path in all_files:
            try:
                img = Image.open(path)
                self.image_list.append(img)
                self.image_paths.append(path)
            except Exception as e:
                print(f"Error loading {path}: {e}")

        if self.image_list:
            # Check if we should resume from the last image
            # We resume if the folder hasn't changed and the index is valid
            saved_idx = self.config.get("last_image_index", 0)
            if self.current_folder == self.config.get("last_folder", "") and 0 <= saved_idx < len(self.image_list):
                self.counter = saved_idx
            else:
                self.counter = 0
            
            self.display_image()
            if self.is_slideshow_active:
                self.run_auto_slideshow()
        else:
            self.status_label.configure(text="No images found in this folder.")

    def display_image(self):
        if not self.image_list:
            return

        img = self.image_list[self.counter]
        path = self.image_paths[self.counter]
        
        # Get current dimensions of the image label
        win_w = self.image_label.winfo_width()
        win_h = self.image_label.winfo_height()
        
        # Fallback to a sensible default if not yet rendered
        if win_w <= 1 or win_h <= 1:
            win_w, win_h = 800, 500

        img_w, img_h = img.size
        
        # Calculate scale factor to fit image within the window dimensions
        # while maintaining aspect ratio
        scale = min(win_w / img_w, win_h / img_h)
        
        # Calculate new size
        new_size = (max(1, int(img_w * scale)), max(1, int(img_h * scale)))
        
        try:
            # Resize using PIL
            img_resized = img.resize(new_size, Image.Resampling.LANCZOS)
            
            # Use CTkImage for proper HighDPI scaling
            self.tk_img = CTkImage(light_image=img_resized, dark_image=img_resized, size=new_size)
        except MemoryError:
            self.status_label.configure(text="Error: Image too large to display.", text_color="red")
            # Fallback to a small version if possible, or just don't update the image
            self.tk_img = None
            return
        except Exception as e:
            self.status_label.configure(text=f"Error loading image: {e}", text_color="red")
            return
        
        self.image_label.configure(image=self.tk_img)
        
        # Update Metadata Labels
        if self.image_list:
            img = self.image_list[self.counter]
            try:
                exif_data = img._getexif()
                if exif_data:
                    exif = {TAGS.get(k, k): str(v) for k, v in exif_data.items() if k in TAGS}
                    self.size_label.configure(text=f"{img.width}x{img.height}")
                    self.model_label.configure(text=exif.get("Model", "N/A"))
                    self.aperture_label.configure(text=f"f/{exif.get('FNumber', 'N/A')}")
                    self.focal_length_label.configure(text=f"{exif.get('FocalLength', 'N/A')} mm")
                    self.iso_label.configure(text=f"ISO {exif.get('ISOSpeedRatings', 'N/A')}")
                    file_ext = os.path.splitext(path)[1].replace('.', '')
                    file_size = os.path.getsize(path) / (1024 * 1024)
                    self.file_info_label.configure(text=f"{file_ext} ({file_size:.1f} MB)")
                else:
                    self.size_label.configure(text=f"{img.width}x{img.height}")
                    self.model_label.configure(text="No EXIF")
                    self.aperture_label.configure(text="-")
                    self.focal_length_label.configure(text="-")
                    self.iso_label.configure(text="-")
                    self.file_info_label.configure(text="No Info")
            except Exception:
                pass

        self.status_label.configure(
            text=f"Image {self.counter + 1} of {len(self.image_list)}"
        )

    def change_image(self, delta):
        if not self.image_list:
            return
        
        self.counter += delta
        
        if self.counter >= len(self.image_list):
            self.counter = 0
        elif self.counter < 0:
            self.counter = len(self.image_list) - 1
            
        self.display_image()

    def bind_keys(self):
        self.bind("<Left>", lambda e: self.change_image(-1))
        self.bind("<Right>", lambda e: self.change_image(1))
        self.bind("<space>", lambda e: self.change_image(1))

    def on_close(self):
        self.save_config(self.current_folder, self.geometry(), self.counter)
        self.destroy()

if __name__ == "__main__":
    app = SlideshowApp()
    app.mainloop()
