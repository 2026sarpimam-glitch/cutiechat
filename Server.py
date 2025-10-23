import socket #שרת
from Crypto.Protocol.KDF import PBKDF2 #הצפנה
from Crypto.Cipher import AES #הצפנה
from Crypto.Util.Padding import pad, unpad #הצפנה
import os #רנדום
import threading

#מוריד את ההצפנה על הודעה שמתקבלת
def decodeMsg(original_encrypted):
    iv = original_encrypted[0:16]
    this_cipher = AES.new(key,AES.MODE_CBC,iv = iv)
    encrypted = original_encrypted[16:]
    decrypted = unpad(this_cipher.decrypt(encrypted),AES.block_size).decode()
    return decrypted

#מוסיף את שם הלקוח וכתובתו למערך
def manage_person(name,this_address):
    name_list.append(name)
    address_list.append(this_address)

#מוצא שם של לקוח במערך
def find_name(this_address):
    if address_list.index(this_address) != -1:
        return name_list[address_list.index(this_address)]
    return ""

#שולח לכל הלקוחות שיש הודעה חדשה
def update_message(message,address) :
    this_cipher = AES.new(key, AES.MODE_CBC, iv=os.urandom(16))
    encrypted = this_cipher.encrypt(pad(('"' + message + '"' + find_name(address)).encode(), AES.block_size))
    for this_client in clients_list:
        this_client.send(this_cipher.iv + encrypted)

#מחכה ומקבל הודעות מלקוחות
def connect_client(client,address) :
    while True:
        input = decodeMsg(client.recv(1024))
        if input[0:7] == 'connect':
            manage_person(input[7:], address)
        if input[0:11] == 'new_message':
            update_message(input[11:], address)


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(('localhost', 5678))
server.listen()


salt = b"\xa4<\x99\xb07'\xd6z\xfb\xb1\xfa\xc6\xac\xf0X\xf7\xbe\xf7\xab\xc4 \x84\xe1t\xa74\x0c\xc0\x9e\xf6!w"
password = "jYYOMLsrTt"
key = PBKDF2(password, salt, 16)


name_list = []
address_list = []
clients_list = []

while True:
    client, address = server.accept()
    clients_list.append(client)
    threading.Thread(target=connect_client,args=(client,address)).start()