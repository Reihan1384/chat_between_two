class User:
    def __init__(self, firstname, lastname, username, address):
        self.firstname = firstname
        self.lastname = lastname
        self.username = username
        self.ipaddress = address

    @classmethod
    def get_info(cls):
        firstname = input("Enter first name: ")
        lastname = input("Enter last name: ")
        username = input("Enter username: ")
        address = input("Enter ip address: ")
        return cls(firstname, lastname, username, address)

    def save_info(self):
        with open('user-infor.txt', 'w') as file:
            file.write(f"First name : {self.firstname}\n")
            file.write(f"Last name : {self.lastname}\n")
            file.write(f"Username : {self.username}\n")
            file.write(f"IP address : {self.ipaddress}\n")

    @classmethod
    def open_file(cls, filename='user-infor.txt'):
        with open(filename, 'r') as file:
            print(file.read())

    def __str__(self):
        return f"First name : {self.firstname}\nLast name : {self.lastname}\nUser name : {self.username}\nIP address : {self.ipaddress}\n"

    def edit_info(self):
        a = input("If you want to edit your information enter 1\nif you don't, Enter 2 : ")
        if a != "1":
            return
        t = 0
        while True:
            with open('user-infor.txt', 'r') as file:
                print(file.read())
            b = input(
                "Which one do you want to change?Enter its number\n1.first name, 2.last name, 3.username, 4.ip address: ")
            if b == '1':
                self.firstname = input("Enter new first name: ")
            elif b == '2':
                self.lastname = input("Enter new last name: ")
            elif b == '3':
                self.username = input("Enter new username: ")
            elif b == '4':
                self.ipaddress = input("Enter new ip address: ")
            else:
                print("Invalid input")

            self.save_info()
            c = input("If you want to edit another information enter 1\nIf you don't, Enter 2 : ")
            if c == "1":
                t += 1
            else:
                with open('user-infor.txt', 'r') as file:
                    print(file.read())
                break
user = User.get_info()
user.save_info()
print(user)
user.edit_info()

import socket
import threading
import time
saving = []
waiting_messages = []
history = time.strftime("%Y-%m-%d-%H-%M") + '.txt'
disconnect = threading.Event()
self_exit = threading.Event()
other_exit = threading.Event()


def send_msg(m,port,user,control_user_info):
        while True:
            try:
                msg = input('> ')
                if msg == 'save':
                    with open(history, 'a') as saved_chat:
                     for message in saving:
                         saved_chat.write(message + "\n")
                    print("chat saved successfully")
                elif msg == 'getinfo':
                    user_info = (
                        f"First name : {control_user_info.firstname}\n"
                        f"Last name : {control_user_info.lastname}\n"
                        f"User name : {control_user_info.username}\n"
                        f"IP address : {control_user_info.ipaddress}\n"
                        f"Port : {port}\n"
                    )
                    print(user_info)
                    local_user_info = (
                        f"First name : {user.firstname}\n"
                        f"Last name : {user.lastname}\n"
                        f"User name : {user.username}\n"
                        f"IP address : {user.ipaddress}\n"
                        f"Port : {port}\n"
                    )
                    m.sendall(local_user_info.encode())
                    continue
                elif msg == 'exit':
                    self_exit.set()
                    with open(history, 'a') as saved_chat:
                        saved_chat.write(msg + "\n")
                    try:
                        m.sendall((msg + "\n").encode())
                    except Exception:
                        pass
                    m.close()
                    print("You closed the connection")
                    disconnect.set()
                    break
                if disconnect.is_set():
                    waiting_messages.append(msg)
                    print("Connection lost. Waiting for reconnect...")
                else:
                    try:
                        sent_msg= f"{user.username} : {msg}\n"
                        m.sendall(sent_msg.encode())
                        saving.append(sent_msg)
                    except Exception as e:
                        print("Connection lost. Waiting for reconnect...")
                        waiting_messages.append(msg)
                        disconnect.set()
            except KeyboardInterrupt:
                disconnect.set()
                break
def receive_msg(m,user,control_user_info):
        sp = ""
        while not disconnect.is_set():
            try:
                data = m.recv(1024)
                if not data:
                    if not self_exit.is_set() and not other_exit.is_set():
                        print(f"connection closed by {control_user_info.username}")
                    disconnect.set()
                    m.close()
                    break
                received_message = data.decode()
                sp += received_message
                while '\n' in sp:
                    endLine = sp.find('\n')
                    line = sp[:endLine]
                    sp = sp[endLine+1:]
                    if line.startswith('First name :'):
                        control_user_info.firstname = line[13:].strip()
                        continue
                    elif line.startswith('Last name :'):
                        control_user_info.lastname = line[12:].strip()
                        continue
                    elif line.startswith('User name :'):
                        control_user_info.username = line[12:].strip()
                        continue
                    elif line.startswith('IP address :'):
                        control_user_info.ipaddress = line[13:].strip()
                        continue
                    elif line.startswith('Port :'):
                        port = line[6:].strip()
                        continue
                    elif line.strip() == 'exit':
                        other_exit.set()
                        if not self_exit.is_set():
                            if control_user_info.username:
                                print(f"connection closed by {control_user_info.username}")
                            else:
                                print("connection closed by the other user")
                            disconnect.set()
                            m.close()
                            break
                    else:
                        print(line)
                    saving.append(line)
            except (ConnectionResetError,ConnectionAbortedError,OSError):
                if not self_exit.is_set() and not other_exit.is_set():
                    print(f"connection closed by {control_user_info.username}")
                disconnect.set()
                break
            except Exception as e:
                print("an error occured",e)
                disconnect.set()
                break
def seprate_user_info(data2):
    control_user_info = User('', '', '', '')
    port = None
    for l in data2.splitlines():
        i = l.strip()
        if l.startswith(f"First name : "):
            control_user_info.firstname = l[13:].strip()
        if l.startswith(f"Last name : "):
            control_user_info.lastname = l[12:].strip()
        if l.startswith(f"User name : "):
            control_user_info.username = l[12:].strip()
        if l.startswith(f"IP address : "):
            control_user_info.ipaddress = l[13:].strip()
        if l.startswith(f"Port : "):
            port = int(l[6:].strip())
    return control_user_info,port
def listener(ip,port,user):
    listenerSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listenerSocket.bind((ip, port))
    listenerSocket.listen()
    listening, addr = listenerSocket.accept()
    disconnect.clear()
    info_in_listener = (
        f"First name : {user.firstname}\n"
        f"Last name : {user.lastname}\n"
        f"User name : {user.username}\n"
        f"IP address : {user.ipaddress}\n"
        f"Port : {port}\n"
    )
    listening.sendall(info_in_listener.encode())
    data2 = listening.recv(1024).decode()
    control_user_info, received_port = seprate_user_info(data2)
    threading.Thread(target=receive_msg, args=(listening,user,control_user_info)).start()
    threading.Thread(target=send_msg , args=(listening,port,user,control_user_info)).start()

def connector(ip,port,user):
    connectorSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    connectorSocket.connect((ip, port))
    disconnect.clear()
    info_in_connector = (
        f"First name : {user.firstname}\n"
        f"Last name : {user.lastname}\n"
        f"User name : {user.username}\n"
        f"IP address : {user.ipaddress}\n"
        f"Port : {port}\n"
    )
    connectorSocket.sendall(info_in_connector.encode())
    data2 = connectorSocket.recv(1024).decode()
    control_user_info, received_port = seprate_user_info(data2)
    threading.Thread(target=receive_msg, args=(connectorSocket,user,control_user_info)).start()
    threading.Thread(target=send_msg, args=(connectorSocket,port,user,control_user_info)).start()
def chat():
    ask = input('Enter 1 if you are listener,Enter 2 if you are connector: ')
    if ask == '1':
        ip = input('Enter your ip: ')
        port = int(input('Enter port: '))
        listener(ip,port,user)
    elif ask == '2':
        ip = input("Enter listener's ip: ")
        port = int(input('Enter port: '))
        connector(ip,port,user)
    else:
        print('Invalid number')

chat()