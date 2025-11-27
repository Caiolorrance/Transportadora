import socket
import threading
import mysql.connector

HOST = "192.168.1.254"
PORT = 5000

DB_CONFIG = {
    "host": "192.168.1.254",
    "user": "root",
    "password": "",
    "database": "db_transportadora"
}


def get_conn():
    return mysql.connector.connect(**DB_CONFIG)


def criar_tabela_entrega_se_nao_existir():
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS entrega (
                id_entrega INT AUTO_INCREMENT PRIMARY KEY,
                id_cliente INT NOT NULL,
                id_motorista INT NULL,
                origem TEXT NOT NULL,
                destino TEXT NOT NULL,
                estado ENUM('PENDENTE','EM_TRANSPORTE','ENTREGUE') NOT NULL DEFAULT 'PENDENTE'
            )
        """)
        conn.commit()
    finally:
        cur.close()
        conn.close()


def autenticar(id_user, senha):
    """Login usando tabela utilizador + nome na tabela correta."""
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(
            "SELECT id_user, type_user FROM utilizador WHERE id_user=%s AND password=%s",
            (id_user, senha)
        )
        u = cur.fetchone()
        if not u:
            return None

        tipo = u["type_user"]      
        tabela = tipo.lower()       

        cur.execute(f"SELECT nome FROM {tabela} WHERE id=%s", (id_user,))
        row = cur.fetchone()
        nome = row["nome"] if row else tipo

        return {"id_user": id_user, "tipo": tipo, "nome": nome}
    finally:
        cur.close()
        conn.close()




def registar_cliente(nome, nif, email, telefone, senha):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO cliente (nome, NIF, email, telefone) VALUES (%s, %s, %s, %s)",
            (nome, nif, email, telefone)
        )
        id_cli = cur.lastrowid

        cur.execute(
            "INSERT INTO utilizador (id_user, type_user, password) VALUES (%s, %s, %s)",
            (id_cli, "Cliente", senha)
        )

        conn.commit()
        return id_cli
    finally:
        cur.close()
        conn.close()


def registar_motorista(nome, nif, email, telefone, senha):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO motorista (nome, NIF, email, telefone) VALUES (%s, %s, %s, %s)",
            (nome, nif, email, telefone)
        )
        id_mot = cur.lastrowid

        cur.execute(
            "INSERT INTO utilizador (id_user, type_user, password) VALUES (%s, %s, %s)",
            (id_mot, "Motorista", senha)
        )

        conn.commit()
        return id_mot
    finally:
        cur.close()
        conn.close()


def registar_gestor(nome, nif, email, telefone, senha):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO gestor (nome, NIF, email, telefone) VALUES (%s, %s, %s, %s)",
            (nome, nif, email, telefone)
        )
        id_gest = cur.lastrowid

        cur.execute(
            "INSERT INTO utilizador (id_user, type_user, password) VALUES (%s, %s, %s)",
            (id_gest, "Gestor", senha)
        )

        conn.commit()
        return id_gest
    finally:
        cur.close()
        conn.close()




def criar_entrega(id_cliente, origem, destino):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO entrega (id_cliente, origem, destino, estado) VALUES (%s, %s, %s, 'PENDENTE')",
            (id_cliente, origem, destino)
        )
        conn.commit()
        return cur.lastrowid
    finally:
        cur.close()
        conn.close()


def listar_entregas_cliente(id_cliente):
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM entrega WHERE id_cliente=%s", (id_cliente,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()


def listar_todas_entregas():
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM entrega")
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()


def listar_entregas_motorista(id_motorista):
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM entrega WHERE id_motorista=%s", (id_motorista,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()


def atribuir_entrega(id_entrega, id_motorista):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "UPDATE entrega SET id_motorista=%s WHERE id_entrega=%s",
            (id_motorista, id_entrega)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        cur.close()
        conn.close()


def atualizar_estado_entrega(id_entrega, novo_estado):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "UPDATE entrega SET estado=%s WHERE id_entrega=%s",
            (novo_estado, id_entrega)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        cur.close()
        conn.close()




def tratar_cliente(conn, addr):
    print(f"[SERVIDOR] Cliente conectado: {addr}")
    user = None
    buffer = ""

    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break
            buffer += data.decode("utf-8")

            while "\n" in buffer:
                linha, buffer = buffer.split("\n", 1)
                linha = linha.strip()
                if not linha:
                    continue

                print(f"[SERVIDOR] Recebido: {linha} de {addr}")
                resposta, user = processar_comando(linha, user)

                if resposta is not None:
                    conn.sendall((resposta + "\n").encode("utf-8"))
                    if resposta == "BYE":
                        return

    finally:
        conn.close()
        print(f"[SERVIDOR] Cliente {addr} saiu.")


def processar_comando(msg, user):
    partes = msg.split(";")
    cmd = partes[0].upper()

    

    if cmd == "REGISTAR_CLIENTE":
        if len(partes) < 6:
            return "ERRO;Formato: REGISTAR_CLIENTE;nome;nif;email;telefone;senha", user
        nome, nif, email, tel, senha = partes[1:6]
        novo_id = registar_cliente(nome, nif, email, tel, senha)
        return f"REGISTO_CLIENTE_OK;{novo_id}", user

    if cmd == "REGISTAR_MOTORISTA":
        if len(partes) < 6:
            return "ERRO;Formato: REGISTAR_MOTORISTA;nome;nif;email;telefone;senha", user
        nome, nif, email, tel, senha = partes[1:6]
        novo_id = registar_motorista(nome, nif, email, tel, senha)
        return f"REGISTO_MOTORISTA_OK;{novo_id}", user

    if cmd == "REGISTAR_GESTOR":
        if len(partes) < 6:
            return "ERRO;Formato: REGISTAR_GESTOR;nome;nif;email;telefone;senha", user
        nome, nif, email, tel, senha = partes[1:6]
        novo_id = registar_gestor(nome, nif, email, tel, senha)
        return f"REGISTO_GESTOR_OK;{novo_id}", user

   

    if cmd == "LOGIN":
        if len(partes) < 3:
            return "LOGIN_ERRO;Formato: LOGIN;id_user;senha", user
        try:
            id_user = int(partes[1])
        except ValueError:
            return "LOGIN_ERRO;ID inválido", user
        senha = partes[2]

        u = autenticar(id_user, senha)
        if not u:
            return "LOGIN_ERRO;Credenciais inválidas", user

        resp = f"LOGIN_OK;{u['tipo']};{u['id_user']};{u['nome']}"
        return resp, u

    
    if user is None:
        return "ERRO;Necessário LOGIN primeiro", user

    tipo = user["tipo"]
    id_user = user["id_user"]

    

    if cmd == "CRIAR_ENTREGA" and tipo == "Cliente":
        if len(partes) < 3:
            return "ERRO;Formato: CRIAR_ENTREGA;origem;destino", user
        origem = partes[1]
        destino = partes[2]
        id_e = criar_entrega(id_user, origem, destino)
        return f"ENTREGA_CRIADA;{id_e}", user

    if cmd == "LISTAR_ENTREGAS_CLIENTE" and tipo == "Cliente":
        rows = listar_entregas_cliente(id_user)
        if not rows:
            return "ENTREGAS_CLIENTE;", user
        txt = "ENTREGAS_CLIENTE;" + "|".join(
            f"{r['id_entrega']},{r['origem']},{r['destino']},{r['estado']},{r['id_motorista']}"
            for r in rows
        )
        return txt, user

    

    if cmd == "LISTAR_TODAS_ENTREGAS" and tipo == "Gestor":
        rows = listar_todas_entregas()
        if not rows:
            return "TODAS_ENTREGAS;", user
        txt = "TODAS_ENTREGAS;" + "|".join(
            f"{r['id_entrega']},{r['id_cliente']},{r['origem']},{r['destino']},{r['estado']},{r['id_motorista']}"
            for r in rows
        )
        return txt, user

    if cmd == "ATRIBUIR_ENTREGA" and tipo == "Gestor":
        if len(partes) < 3:
            return "ERRO;Formato: ATRIBUIR_ENTREGA;id_entrega;id_motorista", user
        id_e = int(partes[1])
        id_m = int(partes[2])
        ok = atribuir_entrega(id_e, id_m)
        return ("ENTREGA_ATRIBUIDA" if ok else "ERRO;Entrega não encontrada"), user

    

    if cmd == "LISTAR_ENTREGAS_MOTORISTA" and tipo == "Motorista":
        rows = listar_entregas_motorista(id_user)
        if not rows:
            return "ENTREGAS_MOTORISTA;", user
        txt = "ENTREGAS_MOTORISTA;" + "|".join(
            f"{r['id_entrega']},{r['origem']},{r['destino']},{r['estado']}"
            for r in rows
        )
        return txt, user

    if cmd == "ATUALIZAR_ESTADO" and tipo in ("Gestor", "Motorista"):
        if len(partes) < 3:
            return "ERRO;Formato: ATUALIZAR_ESTADO;id_entrega;novo_estado", user
        id_e = int(partes[1])
        novo = partes[2]
        ok = atualizar_estado_entrega(id_e, novo)
        return ("ESTADO_ATUALIZADO" if ok else "ERRO;Entrega não encontrada"), user

   

    if cmd == "SAIR":
        return "BYE", user

    return "ERRO;Comando desconhecido", user


def main():
    criar_tabela_entrega_se_nao_existir()

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind((HOST, PORT))
    srv.listen()
    print(f"[SERVIDOR] À escuta em {HOST}:{PORT}")

    while True:
        conn, addr = srv.accept()
        threading.Thread(target=tratar_cliente, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    main()
