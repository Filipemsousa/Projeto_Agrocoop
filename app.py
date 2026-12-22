import html
import os
import re
from datetime import date

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

import db
import ui

load_dotenv()
BASE_PATH = "base_conhecimento.md"

st.set_page_config(page_title="AgroCoop 4.0", page_icon="🌱", layout="wide")
ui.aplicar_estilo()
db.iniciar()


def carregar_base():
    if not os.path.exists(BASE_PATH):
        st.error("Arquivo base_conhecimento.md não encontrado.")
        st.stop()
    with open(BASE_PATH, encoding="utf-8") as f:
        return f.read()


def itens_compras():
    """Lê apenas a tabela do PROC-AGRO-03; outros módulos também têm tabelas parecidas."""
    modulos = re.split(r"(?m)^## ", carregar_base())
    secao = next((m for m in modulos if "**Código:** `PROC-AGRO-03`" in m), "")
    return re.findall(r"(?m)^\| \*\*(.+?)\*\* \| (.+?) \| (.+?) \|[ \t]*$", secao)


def consultar_assistente(pergunta, anteriores=()):
    instrucao = f"""
    Você é o Assistente Inteligente da cooperativa agrícola AgroCoop 4.0.
    Responda dúvidas de pequenos produtores e técnicos em linguagem simples e prática.

    REGRAS OBRIGATÓRIAS:
    1. Responda EXCLUSIVAMENTE com base na Base de Conhecimento abaixo.
    2. Cite no final o código consultado (ex: Referência: PROC-AGRO-01).
    3. Se a resposta não estiver na base, diga com educação que não consta nos manuais
       internos e oriente a contatar um técnico da cooperativa.
    4. Nunca invente dosagens químicas ou recomendações fora do documento.

    --- BASE DE CONHECIMENTO ---
    {carregar_base()}
    """
    # As últimas trocas da conversa vão junto, para o modelo entender perguntas de continuação
    conteudo = [types.Content(role=papel, parts=[types.Part(text=r[campo])])
                for r in anteriores[-10:]
                for papel, campo in (("user", "pergunta"), ("model", "resposta"))]
    conteudo.append(types.Content(role="user", parts=[types.Part(text=pergunta)]))
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    resposta = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=conteudo,
        config=types.GenerateContentConfig(system_instruction=instrucao, temperature=0.2),
    )
    return resposta.text


# ---------- Login e cadastro ----------
def tela_acesso():
    ui.fundo_curvas()
    _, centro, _ = st.columns([1, 1.7, 1])
    with centro:
        ui.hero("AgroCoop 4.0", "Do preparo do solo à irrigação automatizada: os manuais da cooperativa à mão.", topo=True)
        with st.container(border=True):
            entrar, cadastrar = st.tabs(["Entrar", "Criar conta"])
            with entrar, st.form("login", border=False):
                email = st.text_input("E-mail", placeholder="seu@email.com").strip().lower()
                senha = st.text_input("Senha", placeholder="Sua Senha", type="password")
                if st.form_submit_button("Entrar", type="primary"):
                    usuario = db.autenticar(email, senha)
                    if usuario:
                        st.session_state.usuario = usuario
                        st.rerun()
                    st.error("E-mail ou senha incorretos.")
            with cadastrar, st.form("cadastro", border=False):
                nome = st.text_input("Nome completo").strip()
                novo = st.text_input("E-mail", placeholder="Digite seu@email.com", key="novo_email").strip().lower()
                s1 = st.text_input("Senha (mínimo 8 caracteres)", type="password")
                s2 = st.text_input("Repita a senha", type="password")
                aceite = st.checkbox("Concordo com os termos da [LGPD]"
                                     "(https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm)")
                if st.form_submit_button("Criar conta", type="primary"):
                    if not aceite:
                        st.error("Para criar a conta, é necessário concordar com os termos da LGPD.")
                    elif not nome or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", novo):
                        st.error("Informe seu nome e um e-mail válido.")
                    elif len(s1) < 8 or s1 != s2:
                        st.error("A senha precisa ter 8 caracteres ou mais e ser igual nos dois campos.")
                    elif db.criar_usuario(nome, novo, s1, "Produtor"):
                        st.success("Conta criada. Abra a aba Entrar para acessar.")
                    else:
                        st.error("Este e-mail já tem cadastro.")

# ---------- Páginas ----------
def inicio():
    ui.fundo_curvas()
    u = st.session_state.usuario
    ui.hero(f"Olá, {html.escape(u['nome'].split()[0])}", "O que você precisa resolver hoje na propriedade?")
    st.write("")
    e = u["email"]
    perg = db.executar("SELECT COUNT(*) n, MAX(data_hora) ultima FROM atendimentos WHERE email=?", (e,))[0]
    cad = db.executar("SELECT COUNT(*) n, COALESCE(SUM(custo),0) custo, MAX(data) ultima, "
                      "SUM(data=?) hoje FROM caderno WHERE email=?", (date.today().isoformat(), e))[0]
    feitos = db.executar("SELECT COUNT(*) n FROM compras WHERE email=?", (e,))[0]["n"]
    pendentes = max(len(itens_compras()) - feitos, 0)
    total_proc = len(re.findall(r"(?m)^## ", carregar_base()))
    br = lambda d: f"{d[8:10]}/{d[5:7]}/{d[:4]}"
    a, b, c = st.columns(3)
    with a:
        ui.indicador("chat", "verde", "Perguntas feitas", perg["n"],
                     f"Última em {br(perg['ultima'])}" if perg["ultima"] else "Nenhuma ainda")
    with b:
        ui.indicador("clipboard", "amarelo", "Anotações no caderno", cad["n"], f"{cad['hoje'] or 0} hoje")
    with c:
        ui.indicador("wallet", "laranja", "Custos registrados", f"R$ {cad['custo']:,.2f}", "Total acumulado")
    st.subheader("Acesso rápido")
    esq, dir_ = st.columns(2)
    with esq:
        ui.atalho(PG_CHAT, "bot", "verde", "Assistente", "Tire dúvidas sobre plantio, manejo e automação.",
                  "IA ativa", "Abrir chat")
        ui.atalho(PG_COMPRAS, "bag", "laranja", "Lista de compras", "Marque o que a propriedade já tem.",
                  f"{pendentes} categorias pendentes", "Ver lista")
    with dir_:
        ui.atalho(PG_PROC, "clipboard", "azul", "Procedimentos", "Leia os procedimentos completos.",
                  f"{total_proc} procedimentos", "Ver todos")
        ui.atalho(PG_CADERNO, "notebook", "amarelo", "Caderno de campo", "Registre atividades e custos por talhão.",
                  f"Último registro: {br(cad['ultima'])}" if cad["ultima"] else "Sem registros", "Acessar caderno")


def resumir(texto, limite=32):
    texto = " ".join(texto.split())
    return texto[:limite] + "…" if len(texto) > limite else texto


@st.dialog("Confirmar exclusão")
def confirmar_exclusao(email, conversa_id=None):
    st.write("Apagar a conversa selecionada?" if conversa_id is not None else "Apagar todas as suas conversas?")
    st.caption("Essa ação não pode ser desfeita.")
    sim, nao = st.columns(2)
    if sim.button("Apagar", type="primary", width="stretch"):
        db.apagar_conversas(email, conversa_id)
        if conversa_id is None or conversa_id == st.session_state.conversa:
            st.session_state.conversa = None
        st.rerun()
    if nao.button("Cancelar", width="stretch"):
        st.rerun()


def assistente():
    st.title("Assistente")
    email = st.session_state.usuario["email"]
    conversas = db.listar_conversas(email)
    # Ao entrar, abre a conversa mais recente; None significa um chat novo
    if "conversa" not in st.session_state:
        st.session_state.conversa = conversas[0]["id"] if conversas else None
    titulos = {c["id"]: c["titulo"] for c in conversas}
    if st.session_state.conversa not in titulos:  # apagada em outra aba
        st.session_state.conversa = None
    with st.sidebar:
        if st.button("Novo chat", icon=":material/add:", width="stretch"):
            st.session_state.conversa = None
            st.rerun()
        if conversas:
            st.caption("Histórico de conversas")
        for c in conversas:
            titulo = resumir(c["titulo"])
            titulo = re.sub(r"([\\`*_\[\]#$~:>+.\-])", r"\\\1", titulo)  # exibe como texto puro
            ativa = c["id"] == st.session_state.conversa
            if st.button(titulo, key=f"conv_{c['id']}", width="stretch",
                         type="primary" if ativa else "secondary"):
                st.session_state.conversa = c["id"]
                st.rerun()
        if conversas:
            with st.expander("Apagar histórico", icon=":material/delete:"):
                ids = list(titulos)
                aberta = st.session_state.conversa
                escolhida = st.selectbox("Conversa", ids, format_func=lambda i: resumir(titulos[i]),
                                         index=ids.index(aberta) if aberta in ids else 0)
                if st.button("Apagar selecionada", width="stretch"):
                    confirmar_exclusao(email, escolhida)
                if st.button("Apagar todas", width="stretch"):
                    confirmar_exclusao(email)
    anteriores = db.mensagens(email, st.session_state.conversa)
    for r in anteriores:
        st.chat_message("user").markdown(r["pergunta"])
        st.chat_message("assistant").markdown(r["resposta"])
    if pergunta := st.chat_input("Digite sua dúvida sobre plantio, manejo, compras ou automação"):
        st.chat_message("user").markdown(pergunta)
        with st.chat_message("assistant"), st.spinner("Consultando os manuais..."):
            if not os.getenv("GEMINI_API_KEY"):
                st.error("Assistente sem chave de acesso. Configure GEMINI_API_KEY.")
                return
            try:
                resposta = consultar_assistente(pergunta, anteriores)
                if not resposta:
                    raise ValueError("resposta vazia")
            except Exception as erro:
                print(f"Erro na API Gemini: {erro}")
                st.error("Não foi possível consultar o assistente. Tente novamente em instantes.")
                return
            st.markdown(resposta)
            st.session_state.conversa = db.registrar_atendimento(
                email, pergunta, resposta, st.session_state.conversa)
        st.rerun()  # atualiza o histórico na barra lateral


def procedimentos():
    st.title("Procedimentos")
    modulos = re.split(r"(?m)^## ", carregar_base())[1:]
    nomes = [m.split("\n")[0].split(":", 1)[-1].strip() for m in modulos]
    escolha = st.selectbox("Procedimento", range(len(modulos)), format_func=lambda i: nomes[i])
    st.markdown(modulos[escolha].split("\n", 1)[1].replace("\n---", ""))


def compras():
    st.title("Lista de compras")
    st.write("Para propriedades de 1 a 10 hectares, na ordem de prioridade (PROC-AGRO-03).")
    email = st.session_state.usuario["email"]
    linhas = itens_compras()
    marcados = {r["item"] for r in db.executar("SELECT item FROM compras WHERE email=?", (email,))}
    barra = st.empty()
    feitos = 0
    for categoria, itens, finalidade in linhas:
        tem = st.checkbox(f"**{categoria}**: {itens}", value=categoria in marcados,
                          help=finalidade, key=f"c_{email}_{categoria}")
        feitos += tem
        if tem and categoria not in marcados:
            db.executar("INSERT OR IGNORE INTO compras VALUES(?,?)", (email, categoria))
        elif not tem and categoria in marcados:
            db.executar("DELETE FROM compras WHERE email=? AND item=?", (email, categoria))
    if linhas:
        barra.progress(feitos / len(linhas), f"{feitos} de {len(linhas)} categorias prontas")


def caderno():
    st.title("Caderno de campo")
    email = st.session_state.usuario["email"]
    with st.form("novo_registro", clear_on_submit=True):
        a, b, c = st.columns(3)
        dia = a.date_input("Data", date.today(), format="DD/MM/YYYY")
        talhao = b.text_input("Talhão")
        cultura = c.text_input("Cultura")
        atividade = st.text_input("Atividade realizada")
        custo = st.number_input("Custo (R$)", min_value=0.0, step=10.0)
        if st.form_submit_button("Salvar anotação", type="primary"):
            if talhao.strip() and atividade.strip():
                db.executar(
                    "INSERT INTO caderno(email,data,talhao,cultura,atividade,custo) VALUES(?,?,?,?,?,?)",
                    (email, dia.isoformat(), talhao, cultura, atividade, custo))
                st.success("Anotação salva.")
            else:
                st.error("Preencha o talhão e a atividade.")
    linhas = db.executar(
        "SELECT id,data,talhao,cultura,atividade,custo FROM caderno WHERE email=? ORDER BY data DESC",
        (email,))
    if not linhas:
        st.info("Seu caderno está vazio. Salve a primeira anotação acima.")
        return
    df = pd.DataFrame([dict(r) for r in linhas])
    st.dataframe(df, hide_index=True)
    st.download_button("Baixar caderno (.csv)", df.to_csv(index=False), "caderno_de_campo.csv", "text/csv")
    apagar = st.selectbox("Anotação para excluir (id)", df["id"])
    if st.button("Excluir anotação"):
        db.executar("DELETE FROM caderno WHERE id=? AND email=?", (int(apagar), email))
        st.rerun()



# ---------- Navegação ----------
if "usuario" not in st.session_state:
    st.navigation([st.Page(tela_acesso, title="Acesso")], position="hidden").run()
    st.stop()

PG_INICIO = st.Page(inicio, title="Início", icon=":material/home:", default=True)
PG_CHAT = st.Page(assistente, title="Assistente", icon=":material/chat:")
PG_PROC = st.Page(procedimentos, title="Procedimentos", icon=":material/assignment:")
PG_COMPRAS = st.Page(compras, title="Lista de compras", icon=":material/shopping_bag:")
PG_CADERNO = st.Page(caderno, title="Caderno de campo", icon=":material/menu_book:")
paginas = [PG_INICIO, PG_CHAT, PG_PROC, PG_COMPRAS, PG_CADERNO]

pagina = st.navigation(paginas)
with st.sidebar:
    nome = html.escape(st.session_state.usuario["nome"])
    st.markdown(f'<div class="user"><div class="av">{nome[:1].upper()}</div>'
                f'<div><b>{nome}</b><br><small>{st.session_state.usuario["perfil"]}</small></div></div>',
                unsafe_allow_html=True)
    if st.button("Sair", icon=":material/logout:"):
        st.session_state.clear()
        st.rerun()
pagina.run()
