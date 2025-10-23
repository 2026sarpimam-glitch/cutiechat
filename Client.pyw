import socket #שרת
from Crypto.Protocol.KDF import PBKDF2 #הצפנה
from Crypto.Cipher import AES #הצפנה
from Crypto.Util.Padding import pad, unpad #הצפנה
import os #רנדום
import tkinter
from tkinter import scrolledtext #טקסט בצ'אט
import threading


#שולח לשרת הודעה שהלקוח התחבר עם השם שלו בעזרת הצפנה
def connect_server():
    this_cipher = AES.new(key, AES.MODE_CBC, iv=os.urandom(16))
    encrypted = this_cipher.encrypt(pad(("connect" + name_entry.get()).encode(), AES.block_size))
    client.send((this_cipher.iv + encrypted))

#שולח הודעה מהלקוח בעזרת הצפנה
def send_message():
    if message_box.get()!="" :
        this_cipher = AES.new(key, AES.MODE_CBC, iv=os.urandom(16))
        encrypted = this_cipher.encrypt(pad(("new_message" + message_box.get()).encode(), AES.block_size))
        client.send((this_cipher.iv + encrypted))
        message_box.delete(0,'end')

#מפעיל פעולות שמחברות את הלקוח לשרת ומעבירות אותו למסך של הצ'אט
def enter_name():
    connect_server()
    login.destroy()
    home.deiconify()

#מוריד את ההצפנה על הודעה שמתקבלת
def decode_message(original_encrypted):
    iv = original_encrypted[0:16]
    this_cipher = AES.new(key,AES.MODE_CBC,iv = iv)
    encrypted = original_encrypted[16:]
    decrypted = unpad(this_cipher.decrypt(encrypted),AES.block_size).decode()
    return decrypted

#מרכיב הודעה שתופיעה במסך ומעדכן את המערך עם ההודעה
def update_message(message):
    text = decode_message(message)
    original_message = text[1:text.rfind('"')]
    sender = text[text.rfind('"')+1:]
    message_update[0] = True
    message_update[1] = sender + ": " + original_message

#מזהה מתי נשלחה הודעה חדשה ומפעיל פעולה שתעדכן את ההודעה
def listen_messages():
    while True:
        text = client.recv(1024)
        if text != "":
            update_message(text)
            text = ""

#מזהה מתי התקבלה הודעה חדשה ומוסיף אותה למסך
def add_message():
    if message_update[0] == True:
        messages_area.config(state='normal')
        if messages_area.get("1.0", tkinter.END) == "":
            messages_area.insert(tkinter.INSERT, message_update[1])
        else:
            messages_area.insert(tkinter.INSERT, '\n' + message_update[1])
        messages_area.config(state='disabled')
        message_update[0] = False
    home.after(10,add_message)



client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(('localhost', 5678))

salt = b"\xa4<\x99\xb07'\xd6z\xfb\xb1\xfa\xc6\xac\xf0X\xf7\xbe\xf7\xab\xc4 \x84\xe1t\xa74\x0c\xc0\x9e\xf6!w"
password = "jYYOMLsrTt"
key = PBKDF2(password, salt, 16)

login = tkinter.Tk()
login.title("Barbie Chat")
login.geometry("350x350")
login.config(bg="#f7b7df")
login.resizable(False,False)
name_title = tkinter.Label(login,text = "Enter your cutie\nnickname please!", font=("Calibri", 19),bg="#f7b7df")
name_title.pack(padx=0,pady=50)
name_entry = tkinter.Entry(login,width=25,font="Arial,15",bg="#f7b7df")
name_entry.pack(padx=0,pady=25)
heart = tkinter.PhotoImage(file="heart.png")
name_button = tkinter.Button(login,command=enter_name,bg="#f7b7df",image = heart,bd=0)
name_button.pack(padx=0,pady=25)
login.iconbitmap("logo.ico")

home = tkinter.Tk()
home.title("Barbie Chat")
home.config(bg="#fc7ccb")
home.geometry('600x600')
home.resizable(False,False)
home.iconbitmap("logo.ico")

barbie_top = tkinter.Frame(home,width = 600, height=100,bg="#fc7ccb")
barbie_top.pack_propagate(False)
text = tkinter.Label(barbie_top,text="Barbie Chat",font=("Brush Script MT", 30),fg="white",bg="#fc7ccb")
text.pack(pady=20)
barbie_top.pack()

middle_window = tkinter.Frame(home,width = 600, height=450,bg="#fcc2e6")
middle_window.pack_propagate(False)
messages_window = tkinter.Frame(middle_window,width = 550,height=450)
messages_window.pack_propagate(False)
messages_area = tkinter.scrolledtext.ScrolledText(messages_window,width=550,height=450,bg="#fcc2e6",font=("Calibri", 17),bd=0,)
messages_area.config(state='disabled')
messages_area.pack()
messages_window.pack(side="right")
middle_window.pack()

buttom_window = tkinter.Frame(home,width = 100, height = 50, bg = "#fc7ccb")
buttom_window.pack_propagate(False)
message_box_window = tkinter.Frame(home,width=500,height=50,bg="#fc7ccb")
message_box_window.pack_propagate(False)
message_box = tkinter.Entry(message_box_window,width=45,font="Calibri,78",bg="#fc7ccb")
send_button = tkinter.Button(buttom_window,text="Send",command=send_message,width=100,height=50,bg="#fc7ccb")
message_box.pack()
message_box_window.pack(side="left")
send_button.pack(side="right")
buttom_window.pack()
home.withdraw()

message_update = [False,""]

threading.Thread(target=listen_messages).start()
home.after(10,add_message)
login.mainloop()