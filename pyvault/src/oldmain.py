import time
import json
import seguranceHelper as security
from gestorThreads import TemporizadorBloqueio as blocktimer, limpar_ecra as clear
from pathlib import Path
logged = False
loggeduser = None

caminho = Path("src") / "cofre.json"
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

while True:

    if not logged: #Menu quando não há login
        print("========================================\n PYVAULT: CLI Digital VAULT\n========================================")
        print("--- MAIN MENU ---\n 1. Register User \n 2. Log In \n 0. Exit Program")

        temp = input("")

        if temp == "0": #Sair do programa
            print("Program ended")
            break
            #return "Program ended"

        elif temp == "1": #Registo de Utilizador
            f = open(caminho, "r") #abrir o ficheiro para leitura
            data = json.load(f) #carregar o ficheiro para a variável f
            #print(data) #verificar se o ficheiro foi carregado corretamente (para testes)
            new_name = input("Username: ")
            if  new_name in [user["username"] for user in data["data"]]: #se o novo nome estiver em algum username da lista de users, verificando com for cada user dentro da lista de users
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
                with open(caminho, "w") as f: #abrir json como f
                    json.dump(data, f, indent=4)
                print("User created successfully!")
                time.sleep(1)

        elif temp == "2": #Iniciar Sessão
            f = open(caminho, "r") #abrir o ficheiro para leitura
            data = json.load(f) #carregar o ficheiro para a variável f
            log_user = input("Username: ")
            for user in data["data"]:
                if user["username"] == log_user:
                    log_pass = security.pedir_password_com_asteriscos()
                    for user in data["data"]:
                        if user["username"] == log_user:
                            hashed_password = user["password"]
                    if security.verificar_password(log_pass, hashed_password[0], hashed_password[1]):
                        print("Login successful!")
                        logged = True
                        loggeduser = log_user
                        time.sleep(1)
                    else:
                        print("Username or password is incorret!")
                        time.sleep(0.5)
                else:
                    print("Username doesn't exist!")
                    time.sleep(0.5)
        
    elif logged: #Menu quando há login
        print("========================================\n PYVAULT: CLI DIGITAL VAULT\n========================================") 
        print("--- VAULT MENU (Authorised Area) ---\n 1. Create New Secret Note\n 2. List and Decipher Notes\n 3. Log out")

        temp = input("")

        if temp == "1": #Criar nova nota
            title = input("Note Title: ")
            content = input("Note Content: ")
            texto_cifrado = security.cifrar_texto(content, hashed_password[0], hashed_password[1]) #cifra do conteúdo da nota                                                           
            x = {
                "title": title,
                "text": texto_cifrado 
            }
            for user in data["data"]:
                if user["username"] == loggeduser:
                    user["notes"].append(x) #adicionar nota (x) ao json
            json.dump(data, open(caminho, "w"), indent=4) #guardar alterações no json
            #user["notes"] bloco de acesso às notas de user

            time.sleep(1)

        elif temp == "2": #Listar e decifrar notas
            for user in data["data"]:
                if user["username"] == loggeduser:
                    if len(user["notes"]) > 0:
                        print("Your Notes:")
                        for i in range(0, len(user["notes"])):
                            note = user["notes"][i]
                            print(f"{i + 1}. {note['title']}")
                        e = int(input("Select a note to decipher (number): "))
                        if e > 0 and e < len(user["notes"])+1:
                            note = user["notes"][e - 1]["text"]
                            texto_decifrado = security.decifrar_texto(note, hashed_password[0], hashed_password[1])
                            print(texto_decifrado)
                            print()
                            _ = input("Return...")
                        else:
                            print("Invalid input!")
                            time.sleep(1)
                    else:
                        print("No notes found.")
            time.sleep(1)

        elif temp == "3": #Terminar sessão
            logged = False
            loggeduser = None
            print("Logged out!")
            time.sleep(1)

        else: #Caso o utilizador não insira um valor válido
            print("Invalid option!")
            time.sleep(1)

    else: #Caso logged não seja um valor booleano, reinicia a variável (guardrail)
        logged = False  