import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image, ImageTk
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

        self.title("Modern Slideshow Viewer")
        self.geometry("1000x700")

        # State variables
        self.image_list = []
        self.counter = 0
        self.current_folder = self.load_config()
        self.is_slideshow_active = False
        self.delay_ms = 3000

        # Layout Configuration
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar (Settings) ---
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="Settings", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 40))

        self.folder_label = ctk.CTkLabel(self.sidebar, text="Folder:", font=ctk.CTkFont(size=14))
        self.folder_label.grid(row=1, column=0, padx=20, pady=(10, 5))

        self.folder_path_display = ctk.CTkLabel(self.sidebar, text=self.current_folder if self.current_folder else "None", 
                                                  font=ctk.CTkFont(size=12), wraplength=150, justify="left")
        self.folder_path_display.grid(row=2, column=0, padx=20, pady=(0, 10))

        self.select_btn = ctk.CTkButton(self.sidebar, text="Select Folder", command=self.select_folder)
        self.select_btn.grid(row=3, column=0, padx=20, pady=20)

        self.info_label = ctk.CTkLabel(self.sidebar, text="Controls:", font=ctk.CTkFont(size=14, weight="bold"))
        self.info_label.grid(row=4, column=0, padx=20, pady=(30, 5))
        
        self.controls_text = "Arrows: Prev/Next\nSpace: Next"
        self.controls_label = ctk.CTkLabel(self.sidebar, text=self.controls_text, font=ctk.CTkFont(size=12))
        self.controls_label.grid(row=5, column=0, padx=20, pady=5)

        # --- Slideshow Controls ---
        self.slideshow_label = ctk.CTkLabel(self.sidebar, text="Slideshow:", font=ctk.CTkFont(size=14, weight="bold"))
        self.slideshow_label.grid(row=6, column=0, padx=20, pady=(20, 5))

        self.slideshow_switch = ctk.CTkSwitch(self.sidebar, text="Auto Play", command=self.toggle_slideshow)
        self.slideshow_switch.grid(row=7, column=0, padx=20, pady=5)
        # The switch is off by default, so no need for .set()

        self.delay_label = ctk.CTkLabel(self.sidebar, text="Interval (ms):", font=ctk.CTkFont(size=14))
        self.delay_label.grid(row=8, column=0, padx=20, pady=(10, 0))

        self.delay_slider = ctk.CTkSlider(self.sidebar, from_=500, to=10000, number_of_steps=20, command=self.update_delay)
        self.delay_slider.set(3000)
        self.delay_slider.grid(row=9, column=0, padx=20, pady=10)

        self.delay_value_label = ctk.CTkLabel(self.sidebar, text="3000 ms", font=ctk.CTkFont(size=12))
        self.delay_value_label.grid(row=10, column=0, padx=20, pady=(0, 10))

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

    def toggle_slideshow(self):
        self.is_slideshow_active = self.slideshow_switch.get()
        if self.is_slideshow_active:
            self.run_auto_slideshow()
        else:
            self.stop_auto_slideshow()

    def update_delay(self, value):
        self.delay_ms = int(value)
        self.delay_value_label.configure(text=f"{self.delay_ms} ms")

    def run_auto_slideshow(self):
        if self.is_slideshow_active and self.image_list:
            self.change_image(1)
            self.after(self.delay_ms, self.run_auto_slideshow)

    def stop_auto_slideshow(self):
        # In tkinter, there isn't a direct way to "stop" an 'after' without keeping track of the ID
        # However, if we just check self.is_slideshow_active in run_auto_slideshow, it works.
        pass

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    data = json.load(f)
                    return data.get("last_folder", "")
            except Exception as e:
                print(f"Warning: Could not read config file: {e}")
        return ""

    def save_config(self, path):
        try:
            with open(CONFIG_FILE, "w") as f:
                json.dump({"last_folder": path}, f)
        except PermissionError:
            messagebox.showwarning("Permission Denied", 
                                   f"Could not save the selected folder to {CONFIG_FILE}.\n"
                                   "The application will continue to run, but won't remember this folder next time.")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred while saving config: {e}")

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.current_folder = folder
            self.save_config(folder)
            self.folder_path_display.configure(text=folder)
            self.load_images_from_folder()

    def load_images_from_folder(self):
        self.image_list = []
        if not self.current_folder or not os.path.exists(self.current_folder):
            self.status_label.configure(text="Please select a valid folder.")
            return

        valid_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.bmp')
        files = sorted([f for f in os.listdir(self.current_folder) if f.lower().endswith(valid_extensions)])
        
        for file in files:
            path = os.path.join(self.current_folder, file)
            try:
                img = Image.open(path)
                self.image_list.append(img)
            except Exception as e:
                print(f"Error loading {file}: {e}")

        if self.image_list:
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
        
        # If the image is smaller than the window, scale it up. 
        # If it's larger, scale it down.
        new_size = (max(1, int(img_w * scale)), max(1, int(img_h * scale)))
        
        # Use resize instead of thumbnail to allow upscaling
        img_copy = img.copy()
        img_copy = img_copy.resize(new_size, Image.Resampling.LANCZOS)
        
        self.tk_img = ImageTk.PhotoImage(img_copy)
        self.image_label.configure(image=self.tk_img)
        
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

if __name__ == "__main__":
    app = SlideshowApp()
    app.mainloop()
