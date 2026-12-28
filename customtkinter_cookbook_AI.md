# CustomTkinter (CTk) – Offline-Referenzhandbuch für Code-Generierung

## 1. Grundstruktur & Setup

CustomTkinter basiert auf `tkinter`, ersetzt aber Standard-Widgets durch moderne `CTk`-Pendants.

```python
import customtkinter as ctk

# Globales Erscheinungsbild ("System", "Dark", "Light")
ctk.set_appearance_mode("System")  
# Farbschema ("blue", "green", "dark-blue" oder Pfad zu .json)
ctk.set_default_color_theme("blue")  

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Meine App")
        self.geometry("600x400")

        # Grid-Konfiguration für Responsivität
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

if __name__ == "__main__":
    app = App()
    app.mainloop()
```

**Wichtige Regeln:**

* Immer `.configure(...)` statt `.config(...)` verwenden.
* Farben können als Hex-String (`"#1f538d"`) oder als Tupel für `(Light-Mode, Dark-Mode)` angegeben werden: `fg_color=("#ffffff", "#1a1a1a")`.
* `CTkFont` für Schriftarten nutzen: `font=ctk.CTkFont(family="Roboto", size=14, weight="bold")`.

---

## 2. Container & Fenster

| Widget                   | Beschreibung                           | Wichtige Parameter                                                             |
|:------------------------ |:-------------------------------------- |:------------------------------------------------------------------------------ |
| **`CTk`**                | Hauptfenster der Anwendung.            | `fg_color`                                                                     |
| **`CTkToplevel`**        | Sekundäres Fenster (Pop-up / Dialog).  | `fg_color` (Benötigt `.grab_set()` für modale Fenster)                         |
| **`CTkFrame`**           | Container zur Gruppierung von Widgets. | `width`, `height`, `corner_radius`, `border_width`, `fg_color`, `border_color` |
| **`CTkScrollableFrame`** | Frame mit automatischer Scrollbar.     | `orientation` (`"vertical"`, `"horizontal"`), `label_text`, `label_fg_color`   |
| **`CTkTabview`**         | Tab-Container für mehrere Ansichten.   | `width`, `height`, `segmented_button_fg_color`, `command`                      |

**Methoden für `CTkTabview`:**

* `tabview.add("Tab 1")` -> Fügt Tab hinzu.
* `tabview.tab("Tab 1")` -> Gibt den Frame des Tabs zurück (als `master` für Widgets nutzen).
* `tabview.set("Tab 1")` -> Wechselt aktiv zum Tab.

---

## 3. Interaktive Basis-Widgets

### `CTkButton` (Schaltfläche)

* **Parameter:** `text`, `command`, `width`, `height`, `corner_radius`, `fg_color`, `hover_color`, `text_color`, `image` (`CTkImage`), `compound` (`"left"`, `"right"`, `"top"`, `"bottom"`), `state` (`"normal"`, `"disabled"`).

### `CTkLabel` (Text & Bilder)

* **Parameter:** `text`, `image` (`CTkImage`), `compound`, `text_color`, `font`, `anchor` (`"w"`, `"e"`, `"center"`), `wraplength`.

### `CTkEntry` (Einzeiliges Textfeld)

* **Parameter:** `placeholder_text`, `textvariable`, `show` (z. B. `"*"` für Passwörter), `state`, `width`, `height`.
* **Methoden:** `.get()`, `.insert(0, "Text")`, `.delete(0, "end")`.

### `CTkTextbox` (Mehrzeiliges Textfeld)

* **Parameter:** `width`, `height`, `activate_scrollbars` (`True`/`False`), `wrap` (`"word"`, `"char"`, `"none"`).
* **Methoden:** `.get("0.0", "end")`, `.insert("0.0", "Text")`, `.delete("0.0", "end")`.

---

## 4. Auswahl- & Eingabe-Widgets

| Widget                   | Parameter                                                                                 | Methoden / Besonderheiten                             |
|:------------------------ |:----------------------------------------------------------------------------------------- |:----------------------------------------------------- |
| **`CTkCheckBox`**        | `text`, `command`, `variable`, `onvalue`, `offvalue`, `checkbox_width`, `checkbox_height` | `.get()`, `.select()`, `.deselect()`                  |
| **`CTkRadioButton`**     | `text`, `command`, `variable` (`IntVar`/`StringVar`), `value`                             | Alle Buttons einer Gruppe teilen dieselbe `variable`. |
| **`CTkSwitch`**          | `text`, `command`, `variable`, `onvalue`, `offvalue`, `switch_width`, `switch_height`     | `.get()`, `.select()`, `.deselect()`                  |
| **`CTkSlider`**          | `from_`, `to`, `number_of_steps`, `command`, `orientation`, `variable`                    | `.get()`, `.set(wert)`                                |
| **`CTkProgressBar`**     | `orientation`, `mode` (`"determinate"`, `"indeterminate"`), `determinate_speed`           | `.set(0.0 bis 1.0)`, `.start()`, `.stop()`            |
| **`CTkOptionMenu`**      | `values` (Liste von Strings), `command`, `variable`, `dynamic_resizing`                   | `.get()`, `.set("Wert")`, `.configure(values=...)`    |
| **`CTkComboBox`**        | `values` (Liste von Strings), `command`, `variable`, `dynamic_resizing`                   | `.get()`, `.set("Wert")`                              |
| **`CTkSegmentedButton`** | `values` (Liste), `command`, `variable`                                                   | `.get()`, `.set("Wert")`                              |

---

## 5. Dialoge & Bilder

### `CTkInputDialog` (Einfaches Eingabe-Pop-up)

```python
dialog = ctk.CTkInputDialog(text="Bitte Namen eingeben:", title="Eingabe")
eingabe = dialog.get_input() # Blockiert, bis Eingabe erfolgt oder geschlossen wird
```

### `CTkImage` (High-DPI-fähige Bilder)

Standard-`PhotoImage` skaliert nicht sauber. Immer `CTkImage` mit `PIL.Image` nutzen:

```python
from PIL import Image

mein_bild = ctk.CTkImage(
    light_image=Image.open("pfad/hell.png"),
    dark_image=Image.open("pfad/dunkel.png"),
    size=(24, 24)
)
button = ctk.CTkButton(app, text="Icon", image=mein_bild)
```

---

## 6. Häufige Fehlerquellen für LLMs vermeiden

1. **Kein `bg` oder `fg`:** CustomTkinter nutzt `fg_color` (Hintergrund des Widgets) und `text_color` (Schriftfarbe).
2. **Kein `ttk` mischen:** Keine `ttk.Style`-Objekte verwenden; Styling erfolgt direkt über Widget-Parameter oder JSON-Themes.
3. **ScrollableFrame-Layout:** Widgets innerhalb eines `CTkScrollableFrame` werden ganz normal mit `.pack()` oder `.grid()` platziert – der Frame selbst fungiert als `master`.

---

## 7. Architektur-Templates für komplexe Anwendungen

### Template A: Moderne App mit Sidebar-Navigation & dynamischem Content-Wechsel

Dieses Muster zeigt, wie mehrere Ansichten (Frames) verwaltet werden, ohne das Fenster neu aufzubauen.

```python
import customtkinter as ctk

class SidebarApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Dashboard App")
        self.geometry("800x500")

        # 1x2 Grid: Spalte 0 = Sidebar (fest), Spalte 1 = Hauptbereich (flexibel)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar ---
        self.sidebar = ctk.CTkFrame(self, width=180, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.sidebar.grid_columnconfigure(0, weight=1)
        self.sidebar.grid_rowconfigure(4, weight=1) # Platzhalter schiebt Theme-Switch nach unten

        self.logo = ctk.CTkLabel(self.sidebar, text="MEINE APP", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.btn_home = ctk.CTkButton(self.sidebar, text="Startseite", command=lambda: self.select_frame("home"))
        self.btn_home.grid(row=1, column=0, padx=20, pady=10)

        self.btn_settings = ctk.CTkButton(self.sidebar, text="Einstellungen", command=lambda: self.select_frame("settings"))
        self.btn_settings.grid(row=2, column=0, padx=20, pady=10)

        self.appearance_menu = ctk.CTkOptionMenu(
            self.sidebar, values=["System", "Dark", "Light"], command=ctk.set_appearance_mode
        )
        self.appearance_menu.grid(row=5, column=0, padx=20, pady=20)

        # --- Inhalts-Frames initialisieren ---
        self.frames = {}
        self.frames["home"] = self.create_home_frame()
        self.frames["settings"] = self.create_settings_frame()

        self.select_frame("home") # Standardansicht

    def create_home_frame(self):
        frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        ctk.CTkLabel(frame, text="Willkommen im Dashboard", font=ctk.CTkFont(size=24)).pack(pady=40)
        return frame

    def create_settings_frame(self):
        frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        ctk.CTkLabel(frame, text="Einstellungen", font=ctk.CTkFont(size=24)).pack(pady=20)
        ctk.CTkSwitch(frame, text="Benachrichtigungen aktivieren").pack(pady=10)
        return frame

    def select_frame(self, name):
        # Alle Frames ausblenden, gewählten einblenden
        for frame in self.frames.values():
            frame.grid_forget()
        self.frames[name].grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

if __name__ == "__main__":
    app = SidebarApp()
    app.mainloop()
```

### Template B: Zentrierte Login-Maske mit Validierung & Enter-Taste

Zeigt die Kombination aus `place()` für exakte Zentrierung, Passwort-Maskierung (`show="*"`) und Tastatur-Bindings.

```python
import customtkinter as ctk

class LoginApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Login")
        self.geometry("400x450")
        self.resizable(False, False)

        # Zentrierter Container
        self.card = ctk.CTkFrame(self, width=320, height=360, corner_radius=15)
        self.card.place(relx=0.5, rely=0.5, anchor="center")
        self.card.pack_propagate(False) # Verhindert Schrumpfen des Frames

        ctk.CTkLabel(self.card, text="Anmelden", font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(30, 20))

        self.user_entry = ctk.CTkEntry(self.card, placeholder_text="Benutzername", width=240, height=38)
        self.user_entry.pack(pady=10)

        self.pass_entry = ctk.CTkEntry(self.card, placeholder_text="Passwort", show="*", width=240, height=38)
        self.pass_entry.pack(pady=10)

        self.status_label = ctk.CTkLabel(self.card, text="", text_color="#e74c3c", font=ctk.CTkFont(size=12))
        self.status_label.pack(pady=(5, 0))

        self.login_btn = ctk.CTkButton(self.card, text="Einloggen", width=240, height=38, command=self.check_login)
        self.login_btn.pack(pady=20)

        # Enter-Taste an Login binden
        self.bind("<Return>", lambda event: self.check_login())

    def check_login(self):
        user = self.user_entry.get().strip()
        pw = self.pass_entry.get()

        if user == "admin" and pw == "1234":
            self.status_label.configure(text="Erfolgreich!", text_color="#2ecc71")
        else:
            self.status_label.configure(text="Falsche Zugangsdaten.", text_color="#e74c3c")
            self.pass_entry.delete(0, "end")

if __name__ == "__main__":
    app = LoginApp()
    app.mainloop()
```

### Template C: Asynchrone Aufgaben & Threading (GUI friert nicht ein)

import threading
import time
import customtkinter as ctk

class AsyncApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Hintergrund-Prozess")
        self.geometry("450x250")

        self.btn = ctk.CTkButton(self, text="KI-Generierung starten", command=self.start_task)
        self.btn.pack(pady=(40, 20))

        self.progress = ctk.CTkProgressBar(self, mode="indeterminate", width=300)
        self.progress.pack(pady=10)

        self.result_label = ctk.CTkLabel(self, text="Bereit.")
        self.result_label.pack(pady=20)

    def start_task(self):
        self.btn.configure(state="disabled")
        self.result_label.configure(text="Berechne...")
        self.progress.start()

        # Aufgabe in separatem Thread ausführen
        threading.Thread(target=self.background_worker, daemon=True).start()

    def background_worker(self):
        time.sleep(3) # Simuliert lange Berechnung / LLM-Inferenz
        ergebnis = "Antwort erfolgreich generiert!"
        # Sicheres GUI-Update zurück in den Main-Thread delegieren
        self.after(0, lambda: self.finish_task(ergebnis))

    def finish_task(self, text):
        self.progress.stop()
        self.progress.set(1.0)
        self.btn.configure(state="normal")
        self.result_label.configure(text=text)

if __name__ == "__main__":
    app = AsyncApp()
    app.mainloop()
```

## 8. Layout Management im Detail

| Manager | Beste Verwendung | Wichtige Konzepte |
|:-------- |:----------------|:----------------|
| **`grid`** | Formulare, Dashboards, Tabellen | `row`, `column`, `sticky` ("nsew"), `padx`, `pady`, `weight` (für Responsivität). |
| **`pack`** | Einfache vertikale/horizontale Stapel | `side` ("top", "bottom", "left", "right"), `fill` ("x", "y", "both"), `expand=True`. |
| **`place`** | Absolute Positionierung, Overlays | `relx`, `rely` (0.0-1.0), `x`, `y`, `anchor` ("center", "se", etc.). |

**Beispiel für responsive Grid:**
```python
# Spalte 0 (Sidebar) fix, Spalte 1 (Inhalt) flexibel
app.grid_columnconfigure(1, weight=1)
app.grid_rowconfigure(0, weight=1)
```

---

## 9. Event Handling & Tastatur-Interaktion

Widgets können auf Benutzeraktionen reagieren.
- **Bedingte Klick-Events:** `command` Parameter bei Buttons.
- **Manuelle Bindings:** `.bind(Event, Funktion)`
- **Häufige Event-Strings:**
    - `<Button-1>`: Linker Mausklick
    - `<Enter>`: Enter-Taste
    - `<Escape>`: ESC-Taste
    - `<Control-c>`: Strg+C

**Beispiel für Tastatur-Shortcut:**
```python
self.btn.bind("<Control-s>", lambda e: self.save_data())
```

---

## 10. Dynamische Updates & Zustandsverwaltung

Anstatt Widgets zu löschen und neu zu erstellen, sollten Werte oder Visibility geändert werden.

```python
# Text dynamisch ändern
self.label.configure(text="Neuer Status")

# Sichtbarkeit umschalten
self.widget.grid_forget() # Ausblenden
self.widget.grid()        # Einblenden (an alter Stelle)

# Dynamische Liste für OptionMenu
self.option_menu.configure(values=["Option A", "Option B", "Option C"])
```

---

## 11. Eigene Widgets erstellen (Subclassing)

Vererben Sie von `CTkFrame`, um logische UI-Komponenten zu kapseln.

```python
class UserProfileCard(ctk.CTkFrame):
    def __init__(self, master, name, role):
        super().__init__(master)
        ctk.CTkLabel(self, text=name, font=ctk.CTkFont(weight="bold")).pack(pady=5)
        ctk.CTkLabel(self, text=role).pack()

# Nutzung:
profile = UserProfileCard(app, "Max Mustermann", "Admin")
profile.grid(row=0, column=0)
```

---

### Template C: Asynchrone Aufgaben & Threading (GUI friert nicht ein)

import threading
import time
import customtkinter as ctk

class AsyncApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Hintergrund-Prozess")
        self.geometry("450x250")

        self.btn = ctk.CTkButton(self, text="KI-Generierung starten", command=self.start_task)
        self.btn.pack(pady=(40, 20))

        self.progress = ctk.CTkProgressBar(self, mode="indeterminate", width=300)
        self.progress.pack(pady=10)

        self.result_label = ctk.CTkLabel(self, text="Bereit.")
        self.result_label.pack(pady=20)

    def start_task(self):
        self.btn.configure(state="disabled")
        self.result_label.configure(text="Berechne...")
        self.progress.start()

        # Aufgabe in separatem Thread ausführen
        threading.Thread(target=self.background_worker, daemon=True).start()

    def background_worker(self):
        time.sleep(3) # Simuliert lange Berechnung / LLM-Inferenz
        ergebnis = "Antwort erfolgreich generiert!"
        # Sicheres GUI-Update zurück in den Main-Thread delegieren
        self.after(0, lambda: self.finish_task(ergebnis))

    def finish_task(self, text):
        self.progress.stop()
        self.progress.set(1.0)
        self.btn.configure(state="normal")
        self.result_label.configure(text=text)

if __name__ == "__main__":
    app = AsyncApp()
    app.mainloop()
```
