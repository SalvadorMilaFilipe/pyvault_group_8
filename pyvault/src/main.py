import time
import json
import seguranceHelper as security
from gestorThreads import TemporizadorBloqueio as blocktimer, limpar_ecra as clear
from pathlib import Path
logged = False
loggeduser = None
failed_attempts = 0
timer = blocktimer()

path = Path("src") / "cofre.json"
"""
            dados = {
                "utilizadores": {
                  "ana_silva": {
                    "hash_password": "a4f8b92c1e...",
                    "salt": "9e8d7c6b...",
                    "notas": [
                        {
                    "titulo": "ashjw445567",
                    "conteudo_cifrado": "gAAAAABlX9..."
                    }
                            ]
                        }
                      }
                    }
 """

def load_data():
    try:
        with open(path, "r") as f:
            data = json.load(f)
            return data
    except FileNotFoundError:
        clear()
        print("File not found!")
        return {"users": []}

def record_data(data):
    with open(path, "w") as f:
        json.dump(data, f, indent=4)

def register_user(data):
    clear()
    new_name = input("Username: ")
    if  new_name in [user["username"] for user in data["data"]]: #se o novo nome estiver em algum username da lista de users, verificando com for cada user dentro da lista de users
        clear()
        print("Username is already taken!")
        time.sleep(1)
    else:
        new_pass = security.pedir_password_com_asteriscos()#escreve a password com pontinhos

        hashed_password = security.criar_hash_password(new_pass) #hashing das passwordS
        x ={ #dicionário temporário com os data do novo utilizador
            "username": new_name,
            "password": hashed_password,
            "notes": []
        }
        data["data"].append(x) #adiciona o dicionário x á lista de users dentro do dicionário data
        record_data(data) #chama a função record_data para gravar os dados no ficheiro json   
        clear()
        print("User created successfully!")
        time.sleep(1.75)

def user_auth(data, block):
    global logged, loggeduser, failed_attempts
    doesUsernameExist = False
    if block:
        clear()
        print("Access blocked!")
        time.sleep(1)
    if not block:
        clear()
        log_user = input("Username: ")
        for user in data["data"]:
            if user["username"] == log_user:
                doesUsernameExist = True
        if doesUsernameExist:
            log_pass = security.pedir_password_com_asteriscos()
            for user in data["data"]:
                if user["username"] == log_user:
                    hashed_password = user["password"]
            if security.verificar_password(log_pass, hashed_password[0], hashed_password[1]):
                clear()
                print("Login successful!")
                failed_attempts = 0
                logged = True
                loggeduser = log_user
                time.sleep(1.5)
            else:
                clear()
                print("Username or password is incorret!")
                failed_attempts += 1
                time.sleep(1.25)
        else:
            clear()
            print("Username doesn't exist!")
            time.sleep(1.25)
    if failed_attempts == 3:
        timer.iniciar_bloqueio()
        failed_attempts = 0

def add_note(data, username, password):
    clear()
    title = input("Note Title: ")
    content = input("Note Content: ")
    texto_cifrado = security.cifrar_texto(content, password[0], password[1]) #cifra do conteúdo da nota                                                           
    x = {
        "title": title,
        "text": texto_cifrado 
    }

    for user in data["data"]:
        if user["username"] == username:
            user["notes"].append(x) #adicionar nota (x) ao json
    record_data(data) #gravação do json atualizado
    #user["notes"] bloco de acesso às notas de user
    print("Note saved")
    time.sleep(1.3)

def list_notes(data, username, password):
    for user in data["data"]:
        if user["username"] == username:
            if len(user["notes"]) > 0:
                print("Your Notes:")
                for i in range(0, len(user["notes"])):
                    note = user["notes"][i]
                    print(f"{i + 1}. {note["title"]}")
                print()
                e = int(input("Select a note to decipher (number): "))
                clear()
                if e > 0 and e < len(user["notes"])+1:
                    note = user["notes"][e - 1]["text"]
                    texto_decifrado = security.decifrar_texto(note, password[0], password[1])
                    print(user["notes"][e-1]["title"], "\n\n",texto_decifrado, "\n", sep="") #sep="" para não adicionar uma nova linha no final
                    _ = input("Return...")
                else:
                    print("Invalid input!")
                    time.sleep(1)
            else:
                print("No notes found.")
    time.sleep(1)

data = load_data()
def vault_menu():
    global logged
    while logged:
        clear()
        print("========================================\n PYVAULT: CLI DIGITAL VAULT\n========================================") 
        print("--- VAULT MENU (Authorised Area) ---\n 1. Create New Secret Note\n 2. List and Decipher Notes\n 3. Log out")
        match input("Select an option: "):
            case "1":
                clear()
                for user in data["data"]:
                    if user["username"] == loggeduser:
                        add_note(data, loggeduser, user["password"])
            case "2":
                clear()
                for user in data["data"]:
                    if user["username"] == loggeduser:
                        list_notes(data, loggeduser, user["password"])
            case "3":
                logged = False
                clear()
                print("Logging out...")
                time.sleep(1)
            case _:
                clear()
                print("Invalid input!")
                time.sleep(1)

def main_menu():
    while True:
        clear()
        print("========================================\n PYVAULT: CLI Digital VAULT\n========================================")
        print("--- MAIN MENU ---\n 1. Register User \n 2. Log In \n 0. Exit Program")
        match input("Select an option: "):
            case "1":
                register_user(data)
            case "2":
                user_auth(data, timer.bloqueado)
                if logged == True:
                    vault_menu()
            case "0":
                clear()
                print("Exiting program...")
                time.sleep(1)
                break
            case _:
                clear()
                print("Invalid input!")
                time.sleep(1)
            
main_menu()

#username no list_notes e add_notes
#por block timer usando as funçoes do gestorThreads ig