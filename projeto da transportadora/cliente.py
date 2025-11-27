import socket

HOST = "192.168.1.254"
PORT = 5000


def enviar(sock, msg):
    sock.sendall((msg + "\n").encode("utf-8"))
    data = sock.recv(4096)
    return data.decode("utf-8").strip() if data else ""


def menu_cliente(sock):
    while True:
        print("\n--- MENU CLIENTE ---")
        print("1 - Criar entrega")
        print("2 - Listar minhas entregas")
        print("0 - Logout")
        op = input("> ").strip()

        if op == "1":
            origem = input("Origem: ")
            destino = input("Destino: ")
            resp = enviar(sock, f"CRIAR_ENTREGA;{origem};{destino}")
            print("Servidor:", resp)

        elif op == "2":
            resp = enviar(sock, "LISTAR_ENTREGAS_CLIENTE")
            print("Servidor:", resp)

        elif op == "0":
            break
        else:
            print("Opção inválida.")


def menu_gestor(sock):
    while True:
        print("\n--- MENU GESTOR ---")
        print("1 - Listar todas entregas")
        print("2 - Atribuir entrega")
        print("3 - Atualizar estado")
        print("0 - Logout")
        op = input("> ").strip()

        if op == "1":
            print(enviar(sock, "LISTAR_TODAS_ENTREGAS"))

        elif op == "2":
            id_e = input("ID entrega: ")
            id_m = input("ID motorista: ")
            print(enviar(sock, f"ATRIBUIR_ENTREGA;{id_e};{id_m}"))

        elif op == "3":
            id_e = input("ID entrega: ")
            novo = input("Novo estado (PENDENTE/EM_TRANSPORTE/ENTREGUE): ")
            print(enviar(sock, f"ATUALIZAR_ESTADO;{id_e};{novo}"))

        elif op == "0":
            break
        else:
            print("Opção inválida.")


def menu_motorista(sock):
    while True:
        print("\n--- MENU MOTORISTA ---")
        print("1 - Listar entregas atribuídas")
        print("2 - Atualizar estado")
        print("0 - Logout")
        op = input("> ").strip()

        if op == "1":
            print(enviar(sock, "LISTAR_ENTREGAS_MOTORISTA"))

        elif op == "2":
            id_e = input("ID entrega: ")
            novo = input("Novo estado: ")
            print(enviar(sock, f"ATUALIZAR_ESTADO;{id_e};{novo}"))

        elif op == "0":
            break
        else:
            print("Opção inválida.")


def registar_cliente(sock):
    print("\n=== Registar CLIENTE ===")
    nome = input("Nome: ")
    nif = input("NIF: ")
    email = input("Email: ")
    tel = input("Telefone: ")
    senha = input("Senha: ")
    resp = enviar(sock, f"REGISTAR_CLIENTE;{nome};{nif};{email};{tel};{senha}")
    print("Servidor:", resp)


def registar_motorista(sock):
    print("\n=== Registar MOTORISTA ===")
    nome = input("Nome: ")
    nif = input("NIF: ")
    email = input("Email: ")
    tel = input("Telefone: ")
    senha = input("Senha: ")
    resp = enviar(sock, f"REGISTAR_MOTORISTA;{nome};{nif};{email};{tel};{senha}")
    print("Servidor:", resp)


def registar_gestor(sock):
    print("\n=== Registar GESTOR ===")
    nome = input("Nome: ")
    nif = input("NIF: ")
    email = input("Email: ")
    tel = input("Telefone: ")
    senha = input("Senha: ")
    resp = enviar(sock, f"REGISTAR_GESTOR;{nome};{nif};{email};{tel};{senha}")
    print("Servidor:", resp)


def fazer_login(sock):
    print("\n=== LOGIN ===")
    id_user = input("ID utilizador: ")
    senha = input("Senha: ")
    resp = enviar(sock, f"LOGIN;{id_user};{senha}")
    print("Servidor:", resp)

    if not resp.startswith("LOGIN_OK;"):
        print("Login falhou.")
        return None, None

    _, tipo, uid, nome = resp.split(";", 3)
    return tipo, nome


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((HOST, PORT))
    print("Conectado ao servidor.")

    while True:
        print("\n=== MENU INICIAL ===")
        print("1 - Login")
        print("2 - Registar Cliente")
        print("3 - Registar Motorista")
        print("4 - Registar Gestor")
        print("0 - Sair")
        op = input("> ").strip()

        if op == "1":
            tipo, nome = fazer_login(sock)
            if tipo is None:
                continue
            print(f"Bem-vindo, {nome} ({tipo})")

            if tipo == "Cliente":
                menu_cliente(sock)
            elif tipo == "Gestor":
                menu_gestor(sock)
            elif tipo == "Motorista":
                menu_motorista(sock)
            else:
                print("Tipo desconhecido.")

        elif op == "2":
            registar_cliente(sock)

        elif op == "3":
            registar_motorista(sock)

        elif op == "4":
            registar_gestor(sock)

        elif op == "0":
            enviar(sock, "SAIR")
            break

        else:
            print("Opção inválida.")

    sock.close()


if __name__ == "__main__":
    main()
