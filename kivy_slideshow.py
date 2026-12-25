import json
import os
from PIL import Image
from PIL.ExifTags import TAGS
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.slider import Slider
from kivy.uix.switch import Switch
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.properties import StringProperty

# Define the KV layout
KV = """
<SlideshowWidget>:
    orientation: 'horizontal'
    canvas.before:
        Color:
            rgba: 0.1, 0.1, 0.1, 1
        Rectangle:
            pos: self.pos
            size: self.size

    # Sidebar
    BoxLayout:
        orientation: 'vertical'
        size_hint_x: 0.3
        padding: 10
        spacing: 10
        canvas.before:
            Color:
                rgba: 0.15, 0.15, 0.15, 1
            Rectangle:
                pos: self.pos
                size: self.size

        Label:
            text: "Settings"
            font_size: '20sp'
            bold: True
            size_hint_y: None
            height: 50

        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: 120
            Label:
                text: "Folder:"
                font_size: '14sp'
            Label:
                id: folder_path_display
                text: root.current_folder if root.current_folder else "None"
                font_size: '12sp'
                halign: 'left'
                text_size: self.size
                valign: 'middle'
            Button:
                text: "Select Folder"
                size_hint_y: None
                height: 40
                on_release: root.select_folder()

        Label:
            text: "Controls:"
            font_size: '14sp'
            bold: True
            size_hint_y: None
            height: 30
        Label:
            text: "Arrows: Prev/Next | Space: Next"
            font_size: '12sp'
            size_hint_y: None
            height: 40

        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: 120
            spacing: 5
            Label:
                text: "Slideshow:"
                font_size: '14sp'
                bold: True
            BoxLayout:
                size_hint_y: None
                height: 40
                Label:
                    text: "Auto Play"
                    halign: 'left'
                    text_size: self.size
                Switch:
                    active: False
                    on_active: root.toggle_slideshow(self.active)
            BoxLayout:
                orientation: 'vertical'
                Label:
                    text: "Interval (s):"
                    font_size: '14sp'
                Slider:
                    min: 1
                    max: 120
                    value: 30
                    on_value: root.update_delay(self.value)
                Label:
                    id: delay_value_label
                    text: "30 s"
                    font_size: '12sp'

        Label:
            text: "Metadata:"
            font_size: '14sp'
            bold: True
            size_hint_y: None
            height: 30
        
        BoxLayout:
            orientation: 'vertical'
            spacing: 2
            Label:
                id: size_label
                text: "-"
            Label:
                id: model_label
                text: "-"
            Label:
                id: aperture_label
                text: "-"
            Label:
                id: focal_length_label
                text: "-"
            Label:
                id: iso_label
                text: "-"

    # Main Content Area
    BoxLayout:
        orientation: 'vertical'
        padding: 10
        spacing: 10
        
        Image:
            id: main_image
            source: ''
            allow_stretch: True
            keep_ratio: True
            pos_hint: {'center_x': 0.5, 'center_y': 0.5}
            size_hint: (1, 0.85)
        
        Label:
            id: status_label
            text: "No images loaded"
            size_hint_y: None
            height: 40
            font_size: '18sp'

        BoxLayout:
            size_hint_y: None
            height: 60
            spacing: 20
            Button:
                text: "< Previous"
                on_release: root.change_image(-1)
            Button:
                text: "Next >"
                on_release: root.change_image(1)
"""

Builder.load_string(KV)

CONFIG_FILE = "config.json"

class SlideshowWidget(BoxLayout):
    current_folder = StringProperty("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.image_list = [] # List of (path, PIL_image_object)
        self.counter = 0
        self.is_slideshow_active = False
        self.delay_ms = 3000
        self.auto_play_event = None
        self.config = self.load_config()
        
        self.current_folder = self.config.get("last_folder", "")
        
        # Schedule image loading to run once KV is fully parsed and IDs are ready
        Clock.schedule_once(self.load_images_from_folder)

    def load_config(self):
        config_data = {"last_folder": "", "geometry": "1000x700"}
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    config_data.update(json.load(f))
            except:
                pass
        return config_data

    def save_config(self, path):
        try:
            with open(CONFIG_FILE, "w") as f:
                json.dump({"last_folder": path}, f)
        except:
            pass

    def select_folder(self):
        # Simple mock as Kivy file chooser is a separate widget
        print("Folder selection via native dialog is not directly available in standard Kivy.")
        if hasattr(self.ids, 'status_label'):
            self.ids.status_label.text = "Select folder via configuration or use FileChooser widget."

    def load_images_from_folder(self, dt=None):
        self.image_list = []
        if not self.current_folder or not os.path.exists(self.current_folder):
            if hasattr(self.ids, 'status_label'):
                self.ids.status_label.text = "Please select a valid folder."
            return

        valid_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.bmp')
        folders_to_scan = [self.current_folder]
        
        try:
            for entry in os.scandir(self.current_folder):
                if entry.is_dir():
                    folders_to_scan.append(entry.path)
        except:
            pass

        all_files = []
        for folder in folders_to_scan:
            try:
                for entry in os.scandir(folder):
                    if entry.is_file() and entry.name.lower().endswith(valid_extensions):
                        all_files.append(entry.path)
            except:
                pass

        all_files.sort()

        for path in all_files:
            try:
                img = Image.open(path)
                # We keep the PIL object for metadata, but Kivy will use the path
                self.image_list.append((path, img))
            except:
                pass

        if self.image_list:
            self.counter = 0
            self.display_image()
            if self.is_slideshow_active:
                self.run_auto_slideshow()
        else:
            if hasattr(self.ids, 'status_label'):
                self.ids.status_label.text = "No images found in this folder."

    def display_image(self):
        if not self.image_list:
            return

        path, img = self.image_list[self.counter]
        
        # Update Kivy Image widget source
        self.ids.main_image.source = path
        
        # Update Metadata Labels
        try:
            exif_data = img._getexif()
            if exif_data:
                exif = {TAGS.get(k, k): str(v) for k, v in exif_data.items() if k in TAGS}
                self.ids.size_label.text = f"{img.width}x{img.height}"
                self.ids.model_label.text = exif.get("Model", "No Model")
                self.ids.aperture_label.text = f"f/{exif.get('FNumber', 'N/A')}"
                self.ids.focal_length_label.text = f"{exif.get('FocalLength', 'N/A')} mm"
                self.ids.iso_label.text = f"ISO {exif.get('ISOSpeedRatings', 'N/A')}"
            else:
                self.ids.size_label.text = f"{img.width}x{img.height}"
                self.ids.model_label.text = "No EXIF"
                self.ids.aperture_label.text = "-"
                self.ids.focal_length_label.text = "-"
                self.ids.iso_label.text = "-"
        except:
            pass

        self.ids.status_label.text = f"Image {self.counter + 1} of {len(self.image_list)}"

    def change_image(self, delta):
        if not self.image_list:
            return
        
        self.counter += delta
        if self.counter >= len(self.image_list):
            self.counter = 0
        elif self.counter < 0:
            self.counter = len(self.image_list) - 1
            
        self.display_image()

    def toggle_slideshow(self, active):
        self.is_slideshow_active = active
        if self.is_slideshow_active:
            self.run_auto_slideshow()
        else:
            if self.auto_play_event:
                Clock.unschedule(self.auto_play_event)

    def run_auto_slideshow(self):
        if self.is_slideshow_active and self.image_list:
            self.change_image(1)
            self.auto_play_event = Clock.schedule_interval(lambda dt: self.change_image(1), self.delay_ms / 1000)
        else:
            if self.auto_play_event:
                Clock.unschedule(self.auto_play_event)

    def update_delay(self, value):
        self.delay_ms = int(value) * 1000
        self.ids.delay_value_label.text = f"{int(value)} s"
        if self.is_slideshow_active and self.auto_play_event:
            Clock.unschedule(self.auto_play_event)
            self.run_auto_slideshow()

    def on_key_down(self, instance, key, *args):
        if key == 273: # Left
            self.change_image(-1)
        elif key == 274: # Right
            self.change_image(1)
        elif key == 32: # Space
            self.change_image(1)

class SlideshowApp(App):
    def build(self):
        return SlideshowWidget()

if __name__ == "__main__":
    SlideshowApp().run()
