from customtkinter import *
from tkinter import messagebox
from PIL import Image
from data.database import Database
from paths import *
import string
import secrets
import shutil
import datetime
import os
import pystray
import threading

set_appearance_mode("dark")
set_default_color_theme(resource_path("gui/custom_theme.json"))


def setup_tray(root):
    image = Image.open(resource_path("gui/icons/icon.ico"))

    def on_open(icon, item):
        root.after(0, lambda: (root.state("normal"), root.deiconify(), root.lift(), root.focus_force()))

    def on_exit(icon, item):
        icon.stop()
        root.after(0, root.destroy)

    menu = pystray.Menu(
        pystray.MenuItem("Open", on_open, default=True),
        pystray.MenuItem("Exit", on_exit),
    )

    icon = pystray.Icon("k-save", image, "K-Save", menu)
    threading.Thread(target=icon.run, daemon=True).start()
    return icon


class Root(CTk):
    def __init__(self):
        super().__init__()
        
        self.db = Database()
        
        self.title("K-Save")
        self.iconbitmap(resource_path("gui/icons/icon.ico"))
        self.geometry("800x600")
        self.resizable(False, False)
        self.configure(fg_color="#181818")
        self.protocol("WM_DELETE_WINDOW", self.withdraw)
        self.tray = setup_tray(self)
        
        self.big_frame = BigFrame(self, db=self.db)
        self.small_frame = SmallFrame(self, db=self.db, on_change=self.big_frame.refresh_records)
        
        self.rowconfigure(0, weight=20)
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        
        self.big_frame.grid(row=0, column=0, padx=7, sticky="nsew")
        self.small_frame.grid(row=1, column=0, padx=7, pady=7, sticky="nsew")


class BigFrame(CTkFrame):
    def __init__(self, master, db):
        super().__init__(master, border_width=0, fg_color="#181818")
        
        self.db = db
        
        self.search_icon = CTkImage(light_image=Image.open(resource_path("gui/icons/search.png")))
        
        self.search_bar_frame = CTkFrame(self)
        self.records_frame = CTkScrollableFrame(self)
        
        self.search_bar = CTkEntry(self.search_bar_frame, placeholder_text="Search by service...")
        self.search_button = CTkButton(self.search_bar_frame, text="", image=self.search_icon, fg_color="#3369CE", hover_color="#254F9C", 
                                       command=self.search)
        
        self.search_bar_frame.rowconfigure(0, weight=1)
        self.search_bar_frame.columnconfigure(0, weight=10)
        
        self.search_bar.grid(row=0, column=0, sticky="we", padx=10)
        self.search_button.grid(row=0, column=1, sticky="we", padx=10)
        
        self.rowconfigure(0, weight=1)
        self.rowconfigure(1, weight=10)
        self.columnconfigure(0, weight=1)
        
        self.search_bar_frame.grid(row=0, column=0, sticky="nsew", pady=7)
        self.records_frame.grid(row=1, column=0, sticky="nsew", pady=7)
        
        self.refresh_records()
        
    def refresh_records(self):
        for widget in self.records_frame.winfo_children():
            widget.destroy()
            
        for row in self.db.get_rows():
            self.show_record(row)
            
    def search(self):
        query = self.search_bar.get().strip()
        
        if not query:
            self.refresh_records()
            return
        
        for widget in self.records_frame.winfo_children():
            widget.destroy()
            
        for row in self.db.search_by_service(query):
            self.show_record(row)
            
    def show_record(self, row):
        row_id, service, login, password = row
        
        frame = CTkFrame(self.records_frame, border_width=0)
        frame.pack(fill="x", pady=5, padx=5)
        
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure((0, 1, 2), weight=1)
        frame.columnconfigure((3, 4), weight=0)
        
        copy_icon = CTkImage(light_image=Image.open(resource_path("gui/icons/copy.png")))
        delete_icon = CTkImage(light_image=Image.open(resource_path("gui/icons/trashcan.png")))
    
        CTkLabel(frame, text=service, anchor="center").grid(row=0, column=0)
        CTkLabel(frame, text=login, anchor="center").grid(row=0, column=1)
        CTkLabel(frame, text=password, anchor="center").grid(row=0, column=2)
        CTkButton(frame, text="", width=30, image=copy_icon, command=lambda p=password: self.copy_password(p)).grid(row=0, column=3)
        CTkButton(frame, text="", width=30, image=delete_icon, fg_color="#6e0000", hover_color="#500000", command=lambda i=row_id: self.delete(i)).grid(row=0, column=4, padx=5)

    def copy_password(self, password):
        self.clipboard_clear()
        self.clipboard_append(password)
        
    def delete(self, row_id):
        self.db.delete_row(row_id)
        self.refresh_records()
        
        
class SmallFrame(CTkFrame):
    def __init__(self, master, db, on_change):
        super().__init__(master)
        
        self.on_change = on_change
        self.db = db
        
        self.generate_icon = CTkImage(light_image=Image.open(resource_path("gui/icons/magic.png")))
        self.add_icon = CTkImage(light_image=Image.open(resource_path("gui/icons/plus.png")))
        self.export_icon = CTkImage(light_image=Image.open(resource_path("gui/icons/export.png")))
        self.import_icon = CTkImage(light_image=Image.open(resource_path("gui/icons/import.png")))
        
        self.generate_button = CTkButton(self, text="Generate new", image=self.generate_icon, height=35, command=self.open_generation_window)
        self.add_button = CTkButton(self, text="Add new", image=self.add_icon, height=35, command=self.open_addition_window)
        self.export_button = CTkButton(self, text="Export data (as .db file)", image=self.export_icon,height=35, command=self.export)
        self.import_button = CTkButton(self, text="Import data", image=self.import_icon,height=35, command=self._import)
        
        self.rowconfigure(0, weight=1)
        self.columnconfigure((0, 1, 2, 3), weight=1)
        
        self.generate_button.grid(row=0, column=0, padx=5, pady=5, sticky="we")
        self.add_button.grid(row=0, column=1, padx=5, pady=5, sticky="we")
        self.export_button.grid(row=0, column=2, padx=5, pady=5, sticky="we")
        self.import_button.grid(row=0, column=3, padx=5, pady=5, sticky="we")
        
        self.toplevel_window = None
          
    def open_generation_window(self):
        if self.toplevel_window is None or not self.toplevel_window.winfo_exists():
            self.toplevel_window = GenerationWindow(self, db=self.db, on_change=self.on_change)
        else:
            self.toplevel_window.focus()
            self.toplevel_window.lift()
               
    def open_addition_window(self):
        if self.toplevel_window is None or not self.toplevel_window.winfo_exists():
            self.toplevel_window = AdditionWindow(self, db=self.db, on_change=self.on_change)
        else:
            self.toplevel_window.focus()
            self.toplevel_window.lift()
            
    def export(self):
        backups_dir = os.path.join(app_dir(), "backups")
        os.makedirs(backups_dir, exist_ok=True)
        name = datetime.datetime.now().strftime("%d.%m.%y_%H-%M") + ".db"

        shutil.copy2(self.db.path, os.path.join(backups_dir, name))
        messagebox.showinfo("Backup saved", f"Backup saved to: {os.path.join(backups_dir, name)}")
        
    def _import(self):
        name = filedialog.askopenfilename(filetypes=[("SQLite database", "*.db")])
        
        if not name:
            return
        
        shutil.copy2(name, self.db.path)
        self.on_change()

class GenerationWindow(CTkToplevel):
    def __init__(self, master, db, on_change, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        
        self.on_change = on_change
        self.db = db
        
        self.title("Generating new...")
        self.iconbitmap(resource_path("gui/icons/icon.ico"))
        self.geometry("250x275")
        self.resizable(False, False)
        
        self.entries_frame = CTkFrame(self)
        self.buttons_frame = CTkFrame(self)
        
        self.service = CTkEntry(self.entries_frame, placeholder_text="Enter service...")
        self.login = CTkEntry(self.entries_frame, placeholder_text="Enter login...")
        self.length = CTkEntry(self.entries_frame, placeholder_text="Enter length... (Integer only)")
        
        self.cancel_button = CTkButton(self.buttons_frame, text="Cancel", command=self.destroy)
        self.confirm_button = CTkButton(self.buttons_frame, text="Confirm", fg_color="#3369CE", hover_color="#254F9C", command=self.confirm)
        
        self.entries_frame.rowconfigure((0, 1, 2), weight=1)
        self.entries_frame.columnconfigure(0, weight=1)
        
        self.service.grid(row=0, column=0, padx=7, pady=7, sticky ="we")
        self.login.grid(row=1, column=0, padx=7, pady=7, sticky ="we")
        self.length.grid(row=2, column=0, padx=7, pady=7, sticky ="we")
        
        self.buttons_frame.rowconfigure(0, weight=1)
        self.buttons_frame.columnconfigure((0, 1), weight=1)
        
        self.cancel_button.grid(row=0, column=0, padx=7, pady=7, sticky="nsew")
        self.confirm_button.grid(row=0, column=1, padx=7, pady=7, sticky="nsew")
              
        self.rowconfigure(0, weight=5)
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        
        self.entries_frame.grid(row=0, column=0, padx=7, pady=7, sticky="nsew")
        self.buttons_frame.grid(row=1, column=0, padx=7, pady=7, sticky="nsew")
        
    def confirm(self):
        service = self.service.get().strip()
        login = self.login.get().strip()
        password = ""
        
        if not service or not login:
            return
        
        try:
            length = int(self.length.get().strip())
        except ValueError:
            return
        
        if length <= 0 or length > 64:
            return
        
        chars = string.ascii_letters + string.digits + "!@#$%^&*-_+=?"
        
        for i in range(length):
            password += secrets.choice(chars)
            
        self.db.add_new_row(service, login, password)
        self.on_change()
        self.destroy()
        
        
class AdditionWindow(CTkToplevel):
    def __init__(self, master, db, on_change, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        
        self.on_change = on_change 
        self.db = db
        
        self.title("Adding new...")
        self.iconbitmap(resource_path("gui/icons/icon.ico"))
        self.geometry("250x275")
        self.resizable(False, False)
        
        self.entries_frame = CTkFrame(self)
        self.buttons_frame = CTkFrame(self)
        
        self.service = CTkEntry(self.entries_frame, placeholder_text="Enter service...")
        self.login = CTkEntry(self.entries_frame, placeholder_text="Enter login...")
        self.password = CTkEntry(self.entries_frame, placeholder_text="Enter password...")
        
        self.cancel_button = CTkButton(self.buttons_frame, text="Cancel",  command=self.destroy)
        self.confirm_button = CTkButton(self.buttons_frame, text="Confirm",  fg_color="#3369CE", hover_color="#254F9C", command=self.confirm)
        
        self.entries_frame.rowconfigure((0, 1, 2), weight=1)
        self.entries_frame.columnconfigure(0, weight=1)
        
        self.service.grid(row=0, column=0, padx=7, pady=7, sticky ="we")
        self.login.grid(row=1, column=0, padx=7, pady=7, sticky ="we")
        self.password.grid(row=2, column=0, padx=7, pady=7, sticky ="we")
        
        self.buttons_frame.rowconfigure(0, weight=1)
        self.buttons_frame.columnconfigure((0, 1), weight=1)
        
        self.cancel_button.grid(row=0, column=0, padx=7, pady=7, sticky="nsew")
        self.confirm_button.grid(row=0, column=1, padx=7, pady=7, sticky="nsew")
              
        self.rowconfigure(0, weight=5)
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        
        self.entries_frame.grid(row=0, column=0, padx=7, pady=7, sticky="nsew")
        self.buttons_frame.grid(row=1, column=0, padx=7, pady=7, sticky="nsew")

    def confirm(self):
        service = self.service.get().strip()
        login = self.login.get().strip()
        password = self.password.get().strip()
        
        if not service or not login or not password:
            return
        
        self.db.add_new_row(service, login, password)
        self.on_change()
        self.destroy()
        