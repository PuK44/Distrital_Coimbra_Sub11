import sys
import os
from datetime import date, datetime, timedelta, timezone

# Adiciona a diretoria raiz ao sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
from src.modelos import GestorCampeonato, Serie, Jogo
from src.gestor_dados import GestorDados
from src.segunda_fase import montar_grupos, DATA_INICIO

# Configuração da página
st.set_page_config(page_title="Troféu Distrital Coimbra Sub11", layout="wide")

# Inicialização do gestor de dados
gestor_dados = GestorDados()

# Plantel Base do CD Lousanense Sub11
PLANTEL_LOUSANENSE_BASE = [
    {"nome": "Vitória Madeira", "posicao": "GR"},
    {"nome": "Vasco Santos", "posicao": "GR"},
    {"nome": "Valentim", "posicao": "Defesa"},
    {"nome": "Martim Simões", "posicao": "Defesa"},
    {"nome": "David Matos", "posicao": "Defesa"},
    {"nome": "João Duarte", "posicao": "Defesa"},
    {"nome": "Ricardo Rosa", "posicao": "Médio"},
    {"nome": "Gonçalo Paiva", "posicao": "Médio"},
    {"nome": "Tomás Vaz", "posicao": "Médio"},
    {"nome": "Simão Rodrigues", "posicao": "Médio"},
    {"nome": "Lourenço Santos", "posicao": "Ala"},
    {"nome": "Gonçalo Ferreira", "posicao": "Ala"},
    {"nome": "Gonçalo Barata", "posicao": "Ala"},
    {"nome": "Isaac Fonseca", "posicao": "Avançado"},
    {"nome": "Elias Soares", "posicao": "Avançado"},
    {"nome": "Maria Nunes", "posicao": "Avançado"},
]

# Estrutura Completa da Primeira Fase (Jornadas 1 a 11 para as 4 Séries)
DADOS_INICIAIS = {
    "SÉRIE A": {
        "equipas": {
            1: "Cd Lousanense", 2: "Fc Oliveira Hospital",
            3: "Red School", 4: "Cdr Penelense",
            5: "Cdr Vasco Gama", 6: "Gd Pampilhosense",
            7: "Red Eagle", 8: "União 1919",
            9: "Co Jardim Alva", 10: "Mocidade Fc",
            11: "Gd Tourizense", 12: "Ca Gândaras"
        },
        "jogos_j1": [(1,2,1,0), (3,4,1,0), (5,6,1,0), (7,8,0,0), (9,10,0,1), (11,12,0,1)],
        "jogos_sem_resultado": [
            (2, 4, 9), (2, 12, 3), (2, 6, 1), (2, 8, 11), (2, 10, 5), (2, 2, 7),
            (3, 1, 10), (3, 7, 11), (3, 9, 12), (3, 2, 6), (3, 3, 8), (3, 5, 4),
            (4, 8, 9), (4, 11, 3), (4, 4, 1), (4, 10, 2), (4, 6, 7), (4, 12, 5),
            (5, 7, 3), (5, 6, 10), (5, 9, 11), (5, 1, 12), (5, 5, 8), (5, 2, 4),
            (6, 3, 9), (6, 8, 1), (6, 12, 2), (6, 10, 7), (6, 4, 6), (6, 11, 5),
            (7, 7, 9), (7, 5, 3), (7, 1, 11), (7, 6, 12), (7, 2, 8), (7, 10, 4),
            (8, 12, 10), (8, 3, 1), (8, 11, 2), (8, 4, 7), (8, 8, 6), (8, 9, 5),
            (9, 1, 9), (9, 2, 3), (9, 6, 11), (9, 4, 12), (9, 10, 8), (9, 7, 5),
            (10, 11, 10), (10, 5, 1), (10, 7, 12), (10, 9, 2), (10, 3, 6), (10, 8, 4),
            (11, 6, 9), (11, 10, 3), (11, 4, 11), (11, 1, 7), (11, 12, 8), (11, 2, 5)
        ]
    },
    "SÉRIE B": {
        "equipas": {
            1: "Sanjoanense Ac", 2: "Adc Adémia",
            3: "Cd Assafarge", 4: "Gr Vigor Mocidade",
            5: "Uc Eirense", 6: "Ad Souselas",
            7: "Académica Coimbra/Oaf", 8: "A. D. Briosa Talent",
            9: "Académica Coimbra/Sf", 10: "Esperança Ac",
            11: "Af N10"
        },
        "jogos_j1": [(1,2,0,1), (3,4,0,1), (5,6,0,0), (7,8,1,0), (9,10,0,1)],
        "jogos_sem_resultado": [
            (2, 11, 5), (2, 10, 3), (2, 2, 7), (2, 8, 9), (2, 6, 1),
            (3, 9, 2), (3, 1, 11), (3, 7, 6), (3, 3, 8), (3, 4, 10),
            (4, 5, 1), (4, 8, 4), (4, 2, 3), (4, 11, 7), (4, 6, 9),
            (5, 4, 2), (5, 9, 11), (5, 7, 5), (5, 3, 6), (5, 10, 8),
            (6, 6, 4), (6, 11, 3), (6, 1, 7), (6, 5, 9), (6, 2, 10),
            (7, 8, 2), (7, 9, 1), (7, 4, 11), (7, 3, 5), (7, 10, 6),
            (8, 5, 4), (8, 6, 8), (8, 1, 3), (8, 7, 9), (8, 11, 10),
            (9, 4, 1), (9, 8, 11), (9, 10, 5), (9, 2, 6), (9, 3, 7),
            (10, 11, 2), (10, 7, 4), (10, 5, 8), (10, 9, 3), (10, 1, 10),
            (11, 8, 1), (11, 6, 11), (11, 2, 5), (11, 10, 7), (11, 4, 9)
        ]
    },
    "SÉRIE C": {
        "equipas": {
            1: "Academia \"Os Marialvas\"", 2: "Núcleo Sporting Ançã",
            3: "Cl. Condeixa", 4: "Ar Casaense",
            5: "Cd Carapinheirense", 6: "Ançã Fc",
            7: "Fc São Silvestre", 8: "Gd Sepins",
            9: "Sc Ribeirense", 10: "Gd Sourense \"A\"",
            11: "Sc Povoense"
        },
        "jogos_j1": [(1,2,1,0), (3,4,0,1), (5,6,0,1), (7,8,0,1), (9,10,0,1)],
        "jogos_sem_resultado": [
            (2, 6, 3), (2, 11, 9), (2, 8, 5), (2, 10, 1), (2, 2, 7),
            (3, 1, 11), (3, 5, 2), (3, 7, 10), (3, 4, 6), (3, 3, 8),
            (4, 10, 5), (4, 11, 7), (4, 9, 1), (4, 8, 4), (4, 2, 3),
            (5, 5, 11), (5, 4, 2), (5, 3, 10), (5, 7, 9), (5, 6, 8),
            (6, 9, 5), (6, 1, 7), (6, 10, 4), (6, 2, 6), (6, 11, 3),
            (7, 4, 11), (7, 8, 2), (7, 6, 10), (7, 3, 9), (7, 5, 1),
            (8, 7, 5), (8, 9, 4), (8, 11, 6), (8, 10, 8), (8, 1, 3),
            (9, 8, 11), (9, 2, 10), (9, 6, 9), (9, 3, 7), (9, 4, 1),
            (10, 11, 2), (10, 7, 4), (10, 1, 6), (10, 9, 8), (10, 5, 3),
            (11, 4, 5), (11, 10, 11), (11, 2, 9), (11, 6, 7), (11, 8, 1)
        ]
    },
    "SÉRIE D": {
        "equipas": {
            1: "Ac Montemorense", 2: "Gd Maiorca",
            3: "Gd Os Águias", 4: "Gc Figueirense",
            5: "A. Naval 1893", 6: "Cr Praia Leirosa",
            7: "Gd Pm - Touring 1970", 8: "Acds Vinha Rainha",
            9: "Gd Sourense \"B\"", 10: "Ud Tocha",
            11: "Cd Porto - Coimbra", 12: "Acr Seixo Mira"
        },
        "jogos_j1": [(1,2,1,0), (3,4,0,1), (5,6,1,0), (7,8,0,0), (9,10,0,1), (11,12,1,0)],
        "jogos_sem_resultado": [
            (2, 2, 5), (2, 8, 3), (2, 6, 9), (2, 10, 11), (2, 12, 7), (2, 4, 1),
            (3, 3, 12), (3, 9, 2), (3, 1, 5), (3, 7, 10), (3, 11, 6), (3, 4, 8),
            (4, 10, 3), (4, 5, 9), (4, 12, 4), (4, 8, 1), (4, 2, 11), (4, 6, 7),
            (5, 8, 12), (5, 1, 9), (5, 7, 2), (5, 11, 5), (5, 4, 10), (5, 3, 6),
            (6, 2, 3), (6, 6, 4), (6, 12, 1), (6, 9, 11), (6, 5, 7), (6, 10, 8),
            (7, 7, 9), (7, 4, 2), (7, 3, 5), (7, 12, 10), (7, 1, 11), (7, 8, 6),
            (8, 9, 3), (8, 6, 12), (8, 5, 4), (8, 10, 1), (8, 11, 7), (8, 2, 8),
            (9, 4, 9), (9, 12, 2), (9, 8, 5), (9, 3, 11), (9, 10, 6), (9, 1, 7),
            (10, 7, 3), (10, 5, 12), (10, 11, 4), (10, 2, 10), (10, 1, 6), (10, 9, 8),
            (11, 12, 9), (11, 6, 2), (11, 10, 5), (11, 3, 1), (11, 8, 11), (11, 4, 7)
        ]
    }
}

def criar_campeonato_inicial():
    g = GestorCampeonato()
    for nome_s, info in DADOS_INICIAIS.items():
        s = Serie(nome_s)
        
        for num, eq in info["equipas"].items():
            s.adicionar_equipa(num, eq)
            
        for c, f, gc, gf in info["jogos_j1"]:
            j = s.adicionar_jogo(1, c, f)
            j.definir_resultado(gc, gf)
            
        for j_num, c, f in info["jogos_sem_resultado"]:
            s.adicionar_jogo(j_num, c, f)
            
        g.series[nome_s] = s
    gestor_dados.guardar_dados(g)
    return g

def precisa_reinstalar(dados):
    if dados is None or not dados.series or len(dados.series) < 4:
        return True
    for s in dados.series.values():
        jornadas = set(j.jornada for j in s.jogos)
        if max(jornadas, default=0) < 11:
            return True
    return False

LIMITE_ADIAMENTO = date(2027, 1, 15)   # data máxima permitida para jogos adiados
DIAS_ATE_AVISO = 2                     # aviso de resultado em falta X dias após a data do adiamento

def agora_lisboa():
    """Data/hora atuais no fuso de Lisboa (UTC como alternativa se não houver base de fusos)."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Europe/Lisbon"))
    except Exception:
        return datetime.now(timezone.utc)

def nome_equipa(serie, num):
    eq = serie.equipas.get(num)
    return eq.nome if eq else f"Equipa {num}"

def fmt_data(d):
    return d.strftime("%d/%m/%Y") if d else "?"

def avisos_resultado_em_falta(campeonato, hoje):
    """Jogos adiados, ainda sem resultado, cuja data já passou há pelo menos DIAS_ATE_AVISO dias."""
    avisos = []
    for nome_serie, serie in campeonato.series.items():
        for jogo in serie.jogos:
            d = jogo.data_adiamento_date()
            if jogo.adiado and not jogo.realizado and d and hoje >= d + timedelta(days=DIAS_ATE_AVISO):
                avisos.append((nome_serie, serie, jogo, d))
    return avisos

def jornada_mais_recente(jogos, default=None):
    """Devolve a última jornada com pelo menos um jogo realizado.
    Se ainda não houver resultados, devolve a primeira jornada existente (ou `default`)."""
    realizadas = [j.jornada for j in jogos if j.realizado]
    if realizadas:
        return max(realizadas)
    todas = [j.jornada for j in jogos]
    return min(todas) if todas else default

def campeonato_desatualizado(dados):
    """True se os objetos guardados na sessão vêm de uma versão anterior das classes
    (acontece quando o código é atualizado com uma sessão aberta)."""
    if not isinstance(dados, GestorCampeonato):
        return True
    return any(not isinstance(j, Jogo) for s in dados.series.values() for j in s.jogos)

# Carregamento seguro na memória de sessão
if (
    "campeonato" not in st.session_state
    or campeonato_desatualizado(st.session_state.get("campeonato"))
    or precisa_reinstalar(st.session_state.get("campeonato"))
):
    dados = gestor_dados.carregar_dados()
    if precisa_reinstalar(dados):
        st.session_state["campeonato"] = criar_campeonato_inicial()
    else:
        st.session_state["campeonato"] = dados

campeonato = st.session_state["campeonato"]
if not hasattr(campeonato, "fichas_lousanense"):
    campeonato.fichas_lousanense = {}
if not hasattr(campeonato, "jogadores_extra_lousanense"):
    campeonato.jogadores_extra_lousanense = []

st.title("⚽ Troféu Distrital Coimbra - Sub11")

# Sidebar - Painel de Acesso Admin com controlo de estado seguro
st.sidebar.header("⚙️ Definições & Acesso")

pass_correta = st.secrets.get("ADMIN_PASSWORD", "admin123")

if "e_admin" not in st.session_state:
    st.session_state["e_admin"] = False

if not st.session_state["e_admin"]:
    senha_admin = st.sidebar.text_input("Palavra-passe Admin", type="password", key="input_pass")
    if senha_admin == pass_correta:
        st.session_state["e_admin"] = True
        st.rerun()
    elif senha_admin:
        st.sidebar.error("Palavra-passe incorreta.")
    st.sidebar.info("Modo Visitante (Consulta de resultados)")
else:
    st.sidebar.success("Modo Admin Ativo")
    if st.sidebar.button("🔒 Sair do Modo Admin"):
        st.session_state["e_admin"] = False
        st.rerun()

e_admin = st.session_state["e_admin"]

# Indicador discreto de data/hora (fuso de Lisboa)
agora = agora_lisboa()
HOJE = agora.date()
st.sidebar.divider()
st.sidebar.caption(f"🕒 {agora:%d/%m/%Y %H:%M} (hora de Lisboa)")

# Avisos de resultado em falta (jogos adiados cuja data passou há 2+ dias)
avisos_em_falta = avisos_resultado_em_falta(campeonato, HOJE)
ids_jogos_em_aviso = {id(a[2]) for a in avisos_em_falta}
if avisos_em_falta:
    linhas_aviso = "\n".join(
        f"- **{ns}** · Jornada {jg.jornada}: {nome_equipa(sr, jg.equipa_casa)} vs {nome_equipa(sr, jg.equipa_fora)} "
        f"(adiado para {fmt_data(dt)})"
        for ns, sr, jg, dt in avisos_em_falta
    )
    st.warning(f"⚠️ **Resultado em falta** — jogos adiados cuja data já passou:\n{linhas_aviso}")

# Separadores Principais
tab_fase1, tab_fase2, tab_lousanense = st.tabs(["Primeira Fase", "Segunda Fase", "CD Lousanense"])

# ==================== ABA 1: PRIMEIRA FASE ====================
with tab_fase1:
    st.header("Primeira Fase")
    
    series_nomes = list(campeonato.series.keys())
    serie_sel = st.selectbox("Selecionar Série", series_nomes)
    s_obj = campeonato.series[serie_sel]

    if e_admin:
        with st.expander("🛠️ ÁREA ADMIN: Gestão de Jogos & Guia de Equipas", expanded=False):
            col_a, col_b = st.columns([1, 1])
            with col_a:
                st.write(f"**Equipas da {serie_sel}:**")
                for num, eq in sorted(s_obj.equipas.items()):
                    st.text(f"Nº {num}: {eq.nome}")
            
            with col_b:
                tab_add, tab_edit = st.tabs(["➕ Adicionar Jogo", "✏️ Alterar / Eliminar Jogo"])
                
                with tab_add:
                    num_casa = st.number_input("Nº Equipa Casa", min_value=1, max_value=20, value=1, key="ncasa")
                    num_fora = st.number_input("Nº Equipa Fora", min_value=1, max_value=20, value=2, key="nfora")
                    jornada_in = st.number_input("Jornada", min_value=1, max_value=30, value=12, key="jornada_in")
                    
                    if st.button("Agendar Jogo"):
                        if num_casa in s_obj.equipas and num_fora in s_obj.equipas:
                            s_obj.adicionar_jogo(int(jornada_in), int(num_casa), int(num_fora))
                            gestor_dados.guardar_dados(campeonato)
                            st.success(f"Jogo da Jornada {jornada_in} agendado!")
                            st.rerun()
                        else:
                            st.error("Número de equipa inválido para esta série.")
                            
                with tab_edit:
                    if not s_obj.jogos:
                        st.info("Não existem jogos para editar nesta série.")
                    else:
                        opcoes_jogos = {
                            f"J{j.jornada}: {s_obj.equipas.get(j.equipa_casa, Jogo(0,0,0)).nome} vs {s_obj.equipas.get(j.equipa_fora, Jogo(0,0,0)).nome}": idx
                            for idx, j in enumerate(s_obj.jogos)
                        }
                        jogo_sel_label = st.selectbox("Escolher Jogo a Alterar", list(opcoes_jogos.keys()))
                        jogo_idx = opcoes_jogos[jogo_sel_label]
                        jogo_alvo = s_obj.jogos[jogo_idx]
                        
                        nova_jornada = st.number_input("Nova Jornada", min_value=1, max_value=30, value=int(jogo_alvo.jornada), key="edit_jornada")
                        
                        equipas_dict = {f"Nº {num}: {eq.nome}": num for num, eq in sorted(s_obj.equipas.items())}
                        labels_equipas = list(equipas_dict.keys())
                        
                        idx_c_default = list(s_obj.equipas.keys()).index(jogo_alvo.equipa_casa) if jogo_alvo.equipa_casa in s_obj.equipas else 0
                        idx_f_default = list(s_obj.equipas.keys()).index(jogo_alvo.equipa_fora) if jogo_alvo.equipa_fora in s_obj.equipas else 0
                        
                        nova_casa_label = st.selectbox("Nova Equipa Casa", labels_equipas, index=idx_c_default, key="edit_casa")
                        nova_fora_label = st.selectbox("Nova Equipa Fora", labels_equipas, index=idx_f_default, key="edit_fora")
                        
                        col_bt1, col_bt2 = st.columns([1, 1])
                        with col_bt1:
                            if st.button("Guardar Alterações do Jogo"):
                                jogo_alvo.jornada = int(nova_jornada)
                                jogo_alvo.equipa_casa = equipas_dict[nova_casa_label]
                                jogo_alvo.equipa_fora = equipas_dict[nova_fora_label]
                                gestor_dados.guardar_dados(campeonato)
                                st.success("Jogo alterado com sucesso!")
                                st.rerun()
                        with col_bt2:
                            if st.button("🗑️ Eliminar Jogo"):
                                s_obj.jogos.pop(jogo_idx)
                                gestor_dados.guardar_dados(campeonato)
                                st.success("Jogo eliminado!")
                                st.rerun()

    # Indicador de jogos em falta da série (inclui adiados e não realizados)
    jogos_em_falta_serie = s_obj.jogos_em_falta()
    n_adiados_serie = sum(1 for jf in jogos_em_falta_serie if jf.adiado)
    sufixo_adiados = f" (dos quais {n_adiados_serie} adiado{'s' if n_adiados_serie != 1 else ''})" if n_adiados_serie else ""
    with st.expander(f"⏳ Jogos em falta nesta série: {len(jogos_em_falta_serie)}{sufixo_adiados}", expanded=False):
        if not jogos_em_falta_serie:
            st.write("Não há jogos em falta.")
        for jf in jogos_em_falta_serie:
            if jf.adiado:
                marca = f" — adiado para {fmt_data(jf.data_adiamento_date())}"
            elif jf.nao_realizado:
                marca = " — não realizado"
            else:
                marca = ""
            st.write(f"- Jornada {jf.jornada}: {nome_equipa(s_obj, jf.equipa_casa)} vs {nome_equipa(s_obj, jf.equipa_fora)}{marca}")

    col1, col_espaco, col2 = st.columns([1.1, 0.15, 0.95])
    
    with col1:
        st.subheader("🗓️ Jogos & Resultados")
        
        jornadas_existentes = sorted(list(set(j.jornada for j in s_obj.jogos))) if s_obj.jogos else []
        
        if jornadas_existentes:
            col_f1, col_f2 = st.columns([1, 1])
            # Ao entrar (ou ao mudar de série) abre na jornada mais recente com jogos realizados
            chave_filtro = f"filtro_jornada_{serie_sel}"
            if st.session_state.get(chave_filtro) not in jornadas_existentes:
                st.session_state[chave_filtro] = jornada_mais_recente(s_obj.jogos)
            with col_f1:
                jornada_filtro = st.selectbox("Filtrar por Jornada", jornadas_existentes, key=chave_filtro)
        else:
            jornada_filtro = None

        jogos_exibir = [j for j in s_obj.jogos if j.jornada == jornada_filtro] if jornada_filtro else s_obj.jogos

        if not jogos_exibir:
            st.info("Nenhum jogo agendado.")
        else:
            for idx, jogo in enumerate(jogos_exibir):
                eq_c = s_obj.equipas.get(jogo.equipa_casa)
                eq_f = s_obj.equipas.get(jogo.equipa_fora)
                
                nome_c = eq_c.nome if eq_c else f"Equipa {jogo.equipa_casa}"
                nome_f = eq_f.nome if eq_f else f"Equipa {jogo.equipa_fora}"
                
                st.markdown(
                    f"""
                    <div style="
                        background-color: #1e293b;
                        color: #ffffff;
                        padding: 10px 14px;
                        border-radius: 8px;
                        border-left: 5px solid #00d47e;
                        margin-bottom: 8px;
                        font-size: 15px;
                        font-weight: 600;
                    ">
                        ⚽ Jornada {jogo.jornada}: {nome_c} <span style="color: #94a3b8; font-weight: 400;">vs</span> {nome_f}
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
                if jogo.adiado:
                    res_texto = "Adiado"
                elif jogo.nao_realizado:
                    res_texto = "Não realizado"
                elif jogo.realizado:
                    res_texto = f"{jogo.golo_casa} - {jogo.golo_fora}"
                else:
                    res_texto = "Por jogar"
                data_adiada = jogo.data_adiamento_date()
                
                if e_admin:
                    col_r1, col_r2 = st.columns([1, 1])
                    with col_r1:
                        opcoes_res = ["Por jogar", "1 - 0", "0 - 0", "0 - 1", "Adiado", "Não realizado"]
                        idx_default = opcoes_res.index(res_texto) if res_texto in opcoes_res else 0
                        
                        novo_res = st.selectbox(
                            f"Resultado (Jogo {idx+1})",
                            opcoes_res,
                            index=idx_default,
                            key=f"res_{serie_sel}_{jogo.jornada}_{idx}"
                        )
                        
                        data_sel = None
                        if novo_res == "Adiado":
                            min_d = min(HOJE, data_adiada) if data_adiada else HOJE
                            max_d = max(LIMITE_ADIAMENTO, min_d)
                            data_sel = st.date_input(
                                "Data do jogo adiado",
                                value=min(data_adiada or HOJE, max_d),
                                min_value=min_d,
                                max_value=max_d,
                                format="DD/MM/YYYY",
                                key=f"data_{serie_sel}_{jogo.jornada}_{idx}"
                            )
                        elif novo_res == "Não realizado":
                            st.caption("Sem data de realização. Para ser acompanhado, escolher depois \"Adiado\" e uma data.")

                        if st.button(f"Guardar Resultado", key=f"btn_{serie_sel}_{jogo.jornada}_{idx}"):
                            if novo_res == "Por jogar":
                                jogo.repor_por_jogar()
                            elif novo_res == "Adiado":
                                jogo.adiar(data_sel.isoformat())
                            elif novo_res == "Não realizado":
                                jogo.marcar_nao_realizado()
                            else:
                                gc, gf = map(int, novo_res.split(" - "))
                                jogo.definir_resultado(gc, gf)
                            
                            gestor_dados.guardar_dados(campeonato)
                            st.success("Resultado guardado!")
                            st.rerun()
                else:
                    cor_status = "#00d47e" if jogo.realizado else "#94a3b8"
                    if jogo.adiado:
                        res_texto = f"Adiado para {fmt_data(data_adiada)}"
                        cor_status = "#f59e0b"
                    elif jogo.nao_realizado:
                        cor_status = "#f59e0b"
                    st.markdown(
                        f"""
                        <div style="margin-top: -2px; margin-bottom: 12px; padding-left: 4px; font-size: 14px;">
                            <span style="color: #94a3b8;">Resultado:</span> 
                            <strong style="color: {cor_status}; font-size: 15px;">{res_texto}</strong>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                # Estado de adiamento e aviso junto ao jogo
                if jogo.adiado and e_admin:
                    st.caption(f"📅 Adiado para {fmt_data(data_adiada)}")
                if id(jogo) in ids_jogos_em_aviso:
                    st.warning(f"⚠️ Resultado em falta — jogo adiado para {fmt_data(data_adiada)}.")
                st.divider()

    with col2:
        st.subheader("📊 Tabela de Classificação")
        df_classif = s_obj.obter_classificacao()
        if not df_classif.empty:
            st.dataframe(
                df_classif,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Equipa": st.column_config.TextColumn("Equipa", width="medium"),
                    "Pts": st.column_config.NumberColumn("Pts", width="small"),
                    "J": st.column_config.NumberColumn("J", width="small"),
                    "V": st.column_config.NumberColumn("V", width="small"),
                    "E": st.column_config.NumberColumn("E", width="small"),
                    "D": st.column_config.NumberColumn("D", width="small"),
                }
            )
        else:
            st.info("Sem equipas registadas.")


# ==================== ABA 2: SEGUNDA FASE ====================
def texto_destino_possivel(letras):
    if not letras:
        return "—"
    return letras[0] if len(letras) == 1 else f"{letras[0]}–{letras[-1]}"


with tab_fase2:
    st.header("Segunda Fase")
    st.caption(
        f"Início a {DATA_INICIO:%d/%m/%Y} (as jornadas ainda vão ser sorteadas). "
        "Apuramento pela classificação da 1.ª fase: 1.º–2.º → Grupo A · 3.º–4.º → Grupo B · "
        "5.º–6.º → Grupo C · 7.º–8.º → Grupo D · restantes → Grupo E."
    )
    st.info(
        "As tabelas atualizam-se sozinhas com os resultados. Uma equipa só entra num grupo quando o lugar é "
        "matematicamente certo, contando com todos os jogos em falta (incluindo adiados e não realizados). "
        "Empates exatos em pontos só ficam decididos pelo confronto direto quando a série fecha."
    )

    grupos_f2, destinos_f2 = montar_grupos(campeonato)

    def mostrar_grupo_f2(g):
        st.subheader(f"Grupo {g['letra']}")
        st.caption(f"{g['formato']} · início a {DATA_INICIO:%d/%m/%Y} · **{g['apuradas']}/{g['total']}** equipas apuradas")
        df_g = pd.DataFrame(g["linhas"])
        df_g.insert(0, "#", range(1, len(df_g) + 1))
        st.dataframe(
            df_g,
            use_container_width=True,
            hide_index=True,
            height=(len(df_g) + 1) * 35 + 3,
            column_config={
                "#": st.column_config.NumberColumn("#", width="small"),
                "Origem": st.column_config.TextColumn("Origem", width="medium"),
                "Equipa": st.column_config.TextColumn("Equipa", width="medium"),
            }
        )

    col_ga, col_gb = st.columns(2)
    with col_ga:
        mostrar_grupo_f2(grupos_f2[0])
    with col_gb:
        mostrar_grupo_f2(grupos_f2[1])
    col_gc, col_gd = st.columns(2)
    with col_gc:
        mostrar_grupo_f2(grupos_f2[2])
    with col_gd:
        mostrar_grupo_f2(grupos_f2[3])
    mostrar_grupo_f2(grupos_f2[4])

    with st.expander("📋 Situação de cada equipa na 1.ª fase (grupos ainda possíveis)", expanded=False):
        for nome_s, serie_s in campeonato.series.items():
            st.write(f"**{nome_s.title()}**")
            jogos_feitos = {n: 0 for n in serie_s.equipas}
            for jg in serie_s.jogos:
                if jg.realizado:
                    for n in (jg.equipa_casa, jg.equipa_fora):
                        if n in jogos_feitos:
                            jogos_feitos[n] += 1
            posicoes = [d["pos"] for d in destinos_f2[nome_s]]
            linhas_s = []
            for d in destinos_f2[nome_s]:
                if d["grupo"]:
                    destino = f"✅ Grupo {d['grupo']}"
                else:
                    destino = f"⏳ A definir ({texto_destino_possivel(d['possiveis'])})"
                linhas_s.append({
                    "Pos.": d["pos"],
                    "Equipa": serie_s.equipas[d["id"]].nome,
                    "Pts": d["pts"],
                    "J": jogos_feitos[d["id"]],
                    "Destino": destino,
                    "Obs.": "Empate em pontos" if posicoes.count(d["pos"]) > 1 else "",
                })
            st.dataframe(pd.DataFrame(linhas_s), use_container_width=True, hide_index=True, height=(len(linhas_s) + 1) * 35 + 3)


# ==================== ABA 3: CD LOUSANENSE ====================
with tab_lousanense:
    st.header("🔴⚪ CD Lousanense - Estatísticas de Jogadores & Resultados Reais")

    plantel_completo = PLANTEL_LOUSANENSE_BASE + getattr(campeonato, "jogadores_extra_lousanense", [])

    if e_admin:
        with st.expander("👥 ÁREA ADMIN: Adicionar / Remover Jogadores Extra ao Plantel", expanded=False):
            col_ex1, col_ex2 = st.columns([1, 1])
            
            with col_ex1:
                st.write("**➕ Adicionar Jogador do Escalão Inferior:**")
                nome_novo_atleta = st.text_input("Nome do Jogador", key="input_nome_extra")
                pos_novo_atleta = st.selectbox(
                    "Posição / Escalão",
                    ["GR", "Defesa", "Médio", "Ala", "Avançado", "Sub10 / Extra"],
                    index=5,
                    key="input_pos_extra"
                )
                if st.button("Adicionar ao Plantel", key="btn_add_extra"):
                    nome_clean = nome_novo_atleta.strip()
                    if nome_clean:
                        nomes_existentes = [p["nome"] for p in plantel_completo]
                        if nome_clean not in nomes_existentes:
                            campeonato.jogadores_extra_lousanense.append({
                                "nome": nome_clean,
                                "posicao": pos_novo_atleta
                            })
                            gestor_dados.guardar_dados(campeonato)
                            st.success(f"Jogador '{nome_clean}' adicionado ao plantel!")
                            st.rerun()
                        else:
                            st.warning("Já existe um jogador registado com esse nome.")
                    else:
                        st.error("Por favor, introduz um nome válido.")

            with col_ex2:
                st.write("**🗑️ Eliminar / Corrigir Jogador Extra:**")
                extras_atuais = getattr(campeonato, "jogadores_extra_lousanense", [])
                if not extras_atuais:
                    st.info("Nenhum jogador extra adicionado até ao momento.")
                else:
                    nomes_extras = [p["nome"] for p in extras_atuais]
                    atleta_remover = st.selectbox("Escolher Atleta a Remover", nomes_extras, key="select_del_extra")
                    
                    if st.button("Eliminar Jogador Extra", key="btn_del_extra"):
                        campeonato.jogadores_extra_lousanense = [
                            p for p in campeonato.jogadores_extra_lousanense if p["nome"] != atleta_remover
                        ]
                        gestor_dados.guardar_dados(campeonato)
                        st.success(f"Jogador '{atleta_remover}' removido do plantel!")
                        st.rerun()

    serie_a = campeonato.series.get("SÉRIE A")
    jogos_lousanense = []
    if serie_a:
        for j in sorted(serie_a.jogos, key=lambda x: x.jornada):
            if j.equipa_casa == 1 or j.equipa_fora == 1:
                eq_casa = serie_a.equipas.get(j.equipa_casa)
                eq_fora = serie_a.equipas.get(j.equipa_fora)
                nome_c = eq_casa.nome if eq_casa else f"Equipa {j.equipa_casa}"
                nome_f = eq_fora.nome if eq_fora else f"Equipa {j.equipa_fora}"
                jogos_lousanense.append((j.jornada, nome_c, nome_f, j.equipa_casa == 1))

    opcoes_j_lous = {
        f"Jornada {j_num}: {c_nome} vs {f_nome}": (j_num, c_nome, f_nome, e_casa)
        for j_num, c_nome, f_nome, e_casa in jogos_lousanense
    } if jogos_lousanense else {}

    # Ao entrar abre no jogo da jornada mais recente já realizada pelo CD Lousanense
    if opcoes_j_lous and st.session_state.get("sel_jogo_key") not in opcoes_j_lous:
        jornada_recente_lous = jornada_mais_recente(
            [j for j in serie_a.jogos if j.equipa_casa == 1 or j.equipa_fora == 1]
        )
        st.session_state["sel_jogo_key"] = next(
            (label for label, dados_j in opcoes_j_lous.items() if dados_j[0] == jornada_recente_lous),
            list(opcoes_j_lous.keys())[0],
        )

    col_stats, col_espaco_l, col_ficha = st.columns([1.25, 0.1, 0.95])

    # --- COLUNA DA ESQUERDA: TABELA DE JOGADORES + RESUMO DE JOGO DEBAIXO ---
    with col_stats:
        st.subheader("📊 Tabela de Jogadores")

        stats_jogadores = {
            p["nome"]: {"Posição": p["posicao"], "Jogos": 0, "Golos": 0, "Assistências": 0, "GS": 0, "JogosGS": 0}
            for p in plantel_completo
        }

        for j_str, ficha in campeonato.fichas_lousanense.items():
            for jog in ficha.get("convocados", []):
                if jog in stats_jogadores:
                    stats_jogadores[jog]["Jogos"] += 1

            # Golos sofridos por guarda-redes (só conta jogos em que o GS foi preenchido na ficha)
            for gr_nome, gs_val in ficha.get("golos_sofridos_gr", {}).items():
                if gr_nome in stats_jogadores and gr_nome in ficha.get("convocados", []):
                    stats_jogadores[gr_nome]["GS"] += int(gs_val)
                    stats_jogadores[gr_nome]["JogosGS"] += 1

            for golo in ficha.get("detalhes", []):
                autor = golo.get("autor")
                assist = golo.get("assistencia")

                if autor in stats_jogadores:
                    stats_jogadores[autor]["Golos"] += 1
                if assist in stats_jogadores:
                    stats_jogadores[assist]["Assistências"] += 1

        lista_stats = []
        for nome_p, datos in stats_jogadores.items():
            j_cnt = datos["Jogos"]
            g_cnt = datos["Golos"]
            a_cnt = datos["Assistências"]

            media_g = round(g_cnt / j_cnt, 2) if j_cnt > 0 else 0.0
            media_a = round(a_cnt / j_cnt, 2) if j_cnt > 0 else 0.0

            # Golos sofridos: só se aplica a GR (restantes = "NA"); GR sem fichas preenchidas = "-"
            if datos["Posição"] != "GR":
                gs_txt = "NA"
                gs_media_txt = "NA"
            elif datos["JogosGS"] > 0:
                gs_txt = str(datos["GS"])
                gs_media_txt = f"{datos['GS'] / datos['JogosGS']:.2f}"
            else:
                gs_txt = "-"
                gs_media_txt = "-"

            lista_stats.append({
                "Jogador": nome_p,
                "Posição": datos["Posição"],
                "Golos": g_cnt,
                "Assistências": a_cnt,
                "GS": gs_txt,
                "Média Golos": media_g,
                "Média Assist.": media_a,
                "Média GS": gs_media_txt,
                "Jogos": j_cnt,
            })

        df_jogadores = pd.DataFrame(lista_stats)
        df_jogadores = df_jogadores.sort_values(by=["Golos", "Média Golos", "Assistências", "Jogos", "Jogador"], ascending=[False, False, False, False, True])

        st.dataframe(
            df_jogadores,
            use_container_width=True,
            hide_index=True,
            height=620,
            column_config={
                "Jogador": st.column_config.TextColumn("Jogador", width="medium"),
                "Posição": st.column_config.TextColumn("Pos.", width="small"),
                "Golos": st.column_config.NumberColumn("⚽ G", width="small"),
                "Assistências": st.column_config.NumberColumn("👟 A", width="small"),
                "GS": st.column_config.TextColumn("🧤 GS", width="small"),
                "Média Golos": st.column_config.NumberColumn("⚽/J", format="%.2f", width="small"),
                "Média Assist.": st.column_config.NumberColumn("👟/J", format="%.2f", width="small"),
                "Média GS": st.column_config.TextColumn("🧤/J", width="small"),
                "Jogos": st.column_config.NumberColumn("👕 J", width="small"),
            }
        )

        # RESUMO DO JOGO MOVIDO PARA DEBAIXO DA TABELA DE JOGADORES
        if opcoes_j_lous:
            if "sel_jogo_key" in st.session_state and st.session_state["sel_jogo_key"] in opcoes_j_lous:
                j_num_sel, c_nome_sel, f_nome_sel, e_casa_sel = opcoes_j_lous[st.session_state["sel_jogo_key"]]
            else:
                primeiro_label = list(opcoes_j_lous.keys())[0]
                j_num_sel, c_nome_sel, f_nome_sel, e_casa_sel = opcoes_j_lous[primeiro_label]

            j_str_key = str(j_num_sel)
            ficha_atual = campeonato.fichas_lousanense.get(j_str_key, {})

            if ficha_atual:
                st.markdown("---")
                st.markdown(
                    f"""
                    <div style="
                        background-color: #1e293b;
                        color: #ffffff;
                        padding: 12px 16px;
                        border-radius: 8px;
                        border-left: 5px solid #00d47e;
                        margin-bottom: 12px;
                        font-size: 16px;
                        font-weight: 600;
                    ">
                        🔴⚪ Resultado Real (Jornada {j_num_sel}):<br>
                        <span style="color: #00d47e; font-size: 20px;">
                            {c_nome_sel} {ficha_atual['golos_marcados'] if e_casa_sel else ficha_atual['golos_sofridos']} - {ficha_atual['golos_sofridos'] if e_casa_sel else ficha_atual['golos_marcados']} {f_nome_sel}
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                conv_gravados = ficha_atual.get("convocados", [])
                if conv_gravados:
                    st.write(f"**👕 Jogadores Utilizados ({len(conv_gravados)}):**")
                    st.text(", ".join(conv_gravados))

                detalhes_gravados = ficha_atual.get("detalhes", [])
                if detalhes_gravados:
                    st.write("**Resumo dos Golos do CD Lousanense:**")
                    for idx_g, g_info in enumerate(detalhes_gravados):
                        aut = g_info.get("autor")
                        ass = g_info.get("assistencia")
                        txt_ass = f" *(Assistência: {ass})*" if ass != "Sem assistência" else " *(Sem assistência)*"
                        st.markdown(f"- ⚽ **Golo {idx_g+1}:** {aut}{txt_ass}")
            else:
                st.info("Ficha de jogo ainda não preenchida para esta jornada.")

    # --- COLUNA DA DIREITA: SELEÇÃO DE JOGO & FORMULÁRIO ADMIN ---
    with col_ficha:
        st.subheader("📝 Ficha de Jogo (Resultados Reais)")

        if not jogos_lousanense:
            st.info("Nenhum jogo do CD Lousanense encontrado na Série A.")
        else:
            sel_jogo_label = st.selectbox("Selecionar Jogo", list(opcoes_j_lous.keys()), key="sel_jogo_key")

            j_num_sel, c_nome_sel, f_nome_sel, e_casa_sel = opcoes_j_lous[sel_jogo_label]
            j_str_key = str(j_num_sel)

            ficha_atual = campeonato.fichas_lousanense.get(j_str_key, {})

            if e_admin:
                st.markdown("##### 🛠️ Lançar / Alterar Ficha de Jogo")
                
                col_g1, col_g2 = st.columns([1, 1])
                with col_g1:
                    g_marcados = st.number_input(
                        f"Golos do CD Lousanense",
                        min_value=0, max_value=20,
                        value=int(ficha_atual.get("golos_marcados", 0)),
                        key=f"gm_{j_str_key}"
                    )
                with col_g2:
                    g_sofridos = st.number_input(
                        f"Golos Sofridos",
                        min_value=0, max_value=20,
                        value=int(ficha_atual.get("golos_sofridos", 0)),
                        key=f"gs_{j_str_key}"
                    )

                st.write("**Jogadores Utilizados neste Jogo:**")
                nomes_jogadores_lista = [p["nome"] for p in plantel_completo]
                convocados_antigos = ficha_atual.get("convocados", [])
                
                jogadores_utilizados = st.multiselect(
                    "Seleciona os atletas que jogaram:",
                    options=nomes_jogadores_lista,
                    default=[j for j in convocados_antigos if j in nomes_jogadores_lista],
                    key=f"conv_{j_str_key}"
                )

                # Golos sofridos por cada guarda-redes utilizado neste jogo
                posicoes_por_nome = {p["nome"]: p["posicao"] for p in plantel_completo}
                grs_utilizados = [n for n in jogadores_utilizados if posicoes_por_nome.get(n) == "GR"]
                gs_antigos = ficha_atual.get("golos_sofridos_gr", {})
                gs_gr_input = {}
                if grs_utilizados:
                    st.write("**🧤 Golos Sofridos por Guarda-Redes:**")
                    cols_gr = st.columns(min(len(grs_utilizados), 3))
                    for i_gr, nome_gr in enumerate(grs_utilizados):
                        with cols_gr[i_gr % len(cols_gr)]:
                            gs_gr_input[nome_gr] = int(st.number_input(
                                nome_gr,
                                min_value=0, max_value=20,
                                value=int(gs_antigos.get(nome_gr, 0)),
                                key=f"gsgr_{j_str_key}_{nome_gr}"
                            ))
                    soma_gs_gr = sum(gs_gr_input.values())
                    if soma_gs_gr != int(g_sofridos):
                        st.warning(
                            f"A soma dos golos sofridos dos GR ({soma_gs_gr}) tem de ser igual aos "
                            f"Golos Sofridos do jogo ({int(g_sofridos)})."
                        )

                detalhes_input = []
                if g_marcados > 0:
                    st.write("**Marcadores e Assistências dos Golos:**")
                    detalhes_antigos = ficha_atual.get("detalhes", [])

                    for i in range(int(g_marcados)):
                        st.caption(f"⚽ Golo {i+1} do CD Lousanense:")
                        col_m1, col_m2 = st.columns([1, 1])

                        def_autor = detalhes_antigos[i]["autor"] if i < len(detalhes_antigos) else nomes_jogadores_lista[0]
                        def_assist = detalhes_antigos[i]["assistencia"] if i < len(detalhes_antigos) else "Sem assistência"

                        opcoes_autor = nomes_jogadores_lista + ["Auto-golo"]
                        opcoes_assist = ["Sem assistência"] + nomes_jogadores_lista

                        idx_aut = opcoes_autor.index(def_autor) if def_autor in opcoes_autor else 0
                        idx_ass = opcoes_assist.index(def_assist) if def_assist in opcoes_assist else 0

                        with col_m1:
                            autor_sel = st.selectbox(f"Marcador #{i+1}", opcoes_autor, index=idx_aut, key=f"aut_{j_str_key}_{i}")
                        with col_m2:
                            assist_sel = st.selectbox(f"Assistência #{i+1}", opcoes_assist, index=idx_ass, key=f"ass_{j_str_key}_{i}")

                        detalhes_input.append({"autor": autor_sel, "assistencia": assist_sel})

                if st.button("Guardar Ficha de Jogo", key=f"btn_ficha_{j_str_key}"):
                    if gs_gr_input and sum(gs_gr_input.values()) != int(g_sofridos):
                        st.error(
                            f"Não foi possível guardar: a soma dos golos sofridos dos GR ({sum(gs_gr_input.values())}) "
                            f"tem de ser igual aos Golos Sofridos do jogo ({int(g_sofridos)})."
                        )
                    else:
                        campeonato.fichas_lousanense[j_str_key] = {
                            "jornada": j_num_sel,
                            "golos_marcados": int(g_marcados),
                            "golos_sofridos": int(g_sofridos),
                            "convocados": jogadores_utilizados,
                            "detalhes": detalhes_input,
                            "golos_sofridos_gr": gs_gr_input
                        }
                        gestor_dados.guardar_dados(campeonato)
                        st.success("Ficha de jogo guardada e estatísticas atualizadas!")
                        st.rerun()
            else:
                st.info("Utiliza a caixa acima para selecionar a jornada. O resumo do jogo é apresentado logo abaixo da Tabela de Jogadores.")