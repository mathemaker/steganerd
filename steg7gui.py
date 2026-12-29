#!/bin/python3
import customtkinter as ctk
from tkinter import filedialog
import steg7
import random
import os
#import pyperclip

eth_address = "0xD3CADf71d41E8dA31295AB8725842B958852e1D1"

def copy_address():
    root.clipboard_clear()
    root.update()
    root.clipboard_append(eth_address)
    root.update()
    pad.configure(text=message2)

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green")

def load_decoy():
    decoy_path = filedialog.askopenfilename(title="Cargar imagen",
                                            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.webp")])
    decoy_box.delete(0, "end")
    decoy_box.insert(0, str(decoy_path))

    if decoy_path:
        name = os.path.splitext(decoy_path)[0]+"2.png"
        make_box.delete(0, "end")
        make_box.insert(0, name)


def load_data():
    data_path = filedialog.askopenfilename(title="Cargar archivo secreto",
                                           filetypes=[("Todos los archivos", "*.*")])
    data_box.delete(0, "end")
    data_box.insert(0, str(data_path))

def load_recover():
    recover_path = filedialog.askopenfilename(title="Cargar imagen contenedora", filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.webp"), ("Todos los archivos", "*.*")])
    recover_box.delete(0, "end")
    recover_box.insert(0, str(recover_path))

def make_steg():
    global msg
    #hide.configure(text="Ocultando...")
    try:
        print("Intentando crear esteganograma")
        decoy_path = decoy_box.get()
        hidden_file = data_box.get()
        if os.path.isdir(os.path.dirname(hidden_file)):
            a=steg7.Steg(decoy_path, hidden_file)
            success = "¡Secreto guardado correctamente!"
        else:
            a=steg7.Steg(decoy_path, data=hidden_file.replace("\\n", "\n").encode("utf8"))
            success = "¡Texto secreto guardado correctamente!"
        #name = os.path.splitext(decoy_path)[0]+"2.png"
        #time.sleep(2)
        name = make_box.get()
        password = password_box.get()
        confirm = confirm_box.get()
        status.configure(text="Comprobando contraseñas...")
        root.update()
        if password == confirm:
            print("Contraseñas correctas")
            status.configure(text="Espera...")
            root.update()
            a.make(name, password=password)
            print("Esteganograma creado")
            status.configure(text=success)
        else:
            status.configure(text="Las contraseñas no coinciden. Intenta escribirlas bien")
    except FileNotFoundError: 
        status.configure(text="Parece que te olvidaste cargar algo. Intenta seleccionar archivos válidos")
    except ValueError:
        status.configure(text="El archivo secreto es demasiado grande. Pero tranquilo, puedes probar uno más pequeño")
    #hide.configure(text="¡Ocultar!")

def make_recover():
    global msg
    try:
        recover_path = recover_box.get()
        a=steg7.Steg(recover_path, None)
        #time.sleep(2)
        recover_status.configure(text="Espera...")
        root.update()
        password = password_recover_box.get()
        a.recover(password=password)
        success = "¡Secreto recuperado correctamente!" if password else "Secreto recuperado. (No usaste una contraseña, así que el resultado puede no ser el que esperabas)"
        recover_status.configure(text=success)
    except FileNotFoundError:
        recover_status.configure(text="Parece que no se encontró la imagen. Intenta buscar otra")
    except ValueError:
        recover_status.configure(text="Parece que la contraseña no es correcta")

def toggle_password():
    if password_box.cget("show") == "*" or confirm_box.cget("show") == "*":
        password_box.configure(show="")
        confirm_box.configure(show="")
        show_password.configure(text="Ocultar contraseña")
    else:
        password_box.configure(show="*")
        confirm_box.configure(show="*")
        show_password.configure(text="Ver contraseña")

def clear_hidden_file():
    if make_box.get():
        make_box.delete(0, "end")
    root.update()
    

R=2
FG, HOVER = "#00ffa2", "#0abb72"
FGC = "transparent"
BORDER = "#444444"
BORDER2 = "#0abb72" 

def highlight(entry, color=BORDER2):
    entry.configure(border_color=color)

message = f"Si quieres hacerme una donación, haz clic aquí"
message2 = f"Dirección de Ethereum copiada al portapapeles: {eth_address}"


root = ctk.CTk()


root.geometry("1100x670")
root.resizable(False, False)
root.title("Steganerd v0.7 (beta / inestable)")
root.configure(fg_color="#040404")
root.grid_columnconfigure(0,weight=1)
root.grid_rowconfigure(0,weight=1)


logo = ctk.CTkLabel(root,
                      bg_color="transparent",
                      text="Steganerd",
                      text_color="#00ffa2",
                      font=("Candara", 84, "bold"))

pad = ctk.CTkButton(root,
                      fg_color="transparent",
                      #text=random.choice(messages),
                      text=message,
                      text_color="#00ffa2",
                      font=("Courier New", 17),
                      corner_radius=12,
                      command = copy_address)



decoy_box = ctk.CTkEntry(root,
                       placeholder_text="Selecciona una imagen para guardar tu secreto en ella",
                       height=40,
                       width=850,
                       border_width=2,
                       font=("Candara", 20),
                       fg_color=FGC, 
                       border_color=BORDER,
                       corner_radius=16)

pick_decoy = ctk.CTkButton(root,
                     height=40,
                     width=160,
                     text="Seleccionar",
                     text_color="#000000",
                     fg_color = FG,
                     hover_color = HOVER,
                     font=("Verdana", 24),
                     command=load_decoy,
                     corner_radius = 20)

data_box = ctk.CTkEntry(root,
                       placeholder_text="Selecciona el archivo que deseas ocultar (o escribe texto aquí)",
                       height=40,
                       width=850,
                       border_width=2,
                       font=("Candara", 20),
                       fg_color=FGC, 
                       border_color=BORDER,
                       corner_radius=16)

pick_data = ctk.CTkButton(root,
                     height=40,
                     width=160,
                     text="Seleccionar",
                     text_color="#000000",
                     fg_color = FG,
                     hover_color = HOVER,
                     font=("Verdana", 24),
                     command=load_data,
                     corner_radius = 20)

make_box = ctk.CTkEntry(root,
                       placeholder_text="Escribe dónde deseas guardar el esteganograma",
                       height=40,
                       width=850,
                       border_width=2,
                       font=("Candara", 20),
                       fg_color=FGC, 
                       border_color=BORDER,
                       corner_radius=16)

clear_hidden = ctk.CTkButton(root,
                     height=40,
                     width=180,
                     text="Limpiar",
                     text_color="#000000",
                     fg_color = FG,
                     hover_color = HOVER,
                     font=("Verdana", 24),
                     command=clear_hidden_file,
                     corner_radius = 20)

password_box = ctk.CTkEntry(root,
                       placeholder_text="Usa una contraseña (opcional pero recomendable)",
                       height=30,
                       width=850,
                       border_width=2,
                       font=("Candara", 20),
                       show="*",
                       fg_color=FGC, 
                       border_color=BORDER,
                       corner_radius=16)

show_password = ctk.CTkButton(root,
                     height=30,
                     width=180,
                     text="Ver contraseña",
                     text_color="#000000",
                     fg_color = FG,
                     hover_color = HOVER,
                     font=("Verdana", 15),
                     command=toggle_password,
                     corner_radius = 10)

confirm_box = ctk.CTkEntry(root,
                       placeholder_text= "Escribe tu contraseña otra vez para confirmarla",
                       height=30,
                       width=850,
                       border_width=2,
                       font=("Candara", 20),
                       show="*",
                       fg_color=FGC, 
                       border_color=BORDER,
                       corner_radius=16)

hide = ctk.CTkButton(root,
                     height=40,
                     width=100,
                     text="¡Ocultar!",
                     text_color="#000000",
                     fg_color = FG,
                     hover_color = HOVER,
                     font=("Candara", 24),
                     command=make_steg,
                     corner_radius = 20)

status = ctk.CTkLabel(root,
                      bg_color="transparent",
                      text="",
                      text_color="#00ffff",
                      font=("Candara", 17))


recover_box = ctk.CTkEntry(root,
                       placeholder_text="Selecciona una imagen que ya contiene un secreto",
                       height=40,
                       width=850,
                       border_width=2,
                       font=("Candara", 20),
                       fg_color=FGC, 
                       border_color=BORDER,
                       corner_radius=16)

pick_recover = ctk.CTkButton(root,
                     height=40,
                     width=160,
                     text="Seleccionar",
                     text_color="#000000",
                     fg_color = FG,
                     hover_color = HOVER,
                     font=("Verdana", 24),
                     command=load_recover,
                     corner_radius = 20)

recover = ctk.CTkButton(root,
                     height=40,
                     width=100,
                     text="¡Recuperar!",
                     text_color="#000000",
                     fg_color = FG,
                     hover_color = HOVER,
                     font=("Candara", 24),
                     command=make_recover,
                     corner_radius = 20)

password_recover_box = ctk.CTkEntry(root,
                       placeholder_text="Escribe la contraseña original (si no usaste una, deja este campo vacío)",
                       height=30,
                       width=850,
                       border_width=2,
                       font=("Candara", 20),
                       show="*",
                       fg_color=FGC, 
                       border_color=BORDER,
                       corner_radius=16)

recover_status = ctk.CTkLabel(root,
                      bg_color="transparent",
                      text="",
                      text_color="#00ffff",
                      font=("Candara", 17))

logo.grid(row=0, column=0, pady=8, columnspan=2)
pad.grid(row=1, column=0, pady=8, columnspan=2)

decoy_box.grid(row=R+0, column=0, padx=20, pady=4, sticky="w")
pick_decoy.grid(row=R+0, column=1, padx=5, pady=4)

data_box.grid(row=R+1, column=0, padx=20, pady=4, sticky="w")
pick_data.grid(row=R+1, column=1, padx=5, pady=4)

make_box.grid(row=R+2, column=0, padx=20, pady=4, sticky="w")
clear_hidden.grid(row=R+2, column=1, padx=5, pady=4)

password_box.grid(row=R+3, column=0, padx=20, pady=4, sticky="w")
show_password.grid(row=R+4, column=1, padx=10, pady=4)

confirm_box.grid(row=R+4, column=0, padx=20, pady=4, sticky="w")

hide.grid(row=R+5, column=0, padx=10, pady=8, columnspan=2)
status.grid(row=R+6, column=0, pady=8, columnspan=2)

recover_box.grid(row=R+7, column=0, padx=20, pady=4, columnspan=2, sticky="w")
pick_recover.grid(row=R+7, column=1, padx=10, pady=4)

password_recover_box.grid(row=R+8, column=0, padx=20, pady=4, sticky="w")

recover.grid(row=R+9, column=0, padx=10, pady=8, columnspan=2)
recover_status.grid(row=R+10, column=0, pady=8, columnspan=2)

decoy_box.bind("<FocusIn>", lambda x: highlight(decoy_box))
data_box.bind("<FocusIn>", lambda x: highlight(data_box))
make_box.bind("<FocusIn>", lambda x: highlight(make_box))
password_box.bind("<FocusIn>", lambda x: highlight(password_box))
confirm_box.bind("<FocusIn>", lambda x: highlight(confirm_box))
recover_box.bind("<FocusIn>", lambda x: highlight(recover_box))
password_recover_box.bind("<FocusIn>", lambda x: highlight(password_recover_box))

decoy_box.bind("<FocusOut>", lambda x: highlight(decoy_box, BORDER))
data_box.bind("<FocusOut>", lambda x: highlight(data_box, BORDER))
make_box.bind("<FocusOut>", lambda x: highlight(make_box, BORDER))
password_box.bind("<FocusOut>", lambda x: highlight(password_box, BORDER))
confirm_box.bind("<FocusOut>", lambda x: highlight(confirm_box, BORDER))
recover_box.bind("<FocusOut>", lambda x: highlight(recover_box, BORDER))
password_recover_box.bind("<FocusOut>", lambda x: highlight(password_recover_box, BORDER))

root.mainloop()
