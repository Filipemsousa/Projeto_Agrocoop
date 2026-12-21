"""Identidade visual do AgroCoop 4.0: estilos e componentes HTML."""
from urllib.parse import quote

import base64
from pathlib import Path

import streamlit as st

_SVG = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 800 260' preserveAspectRatio='xMaxYMax slice'>
<defs><linearGradient id='g'><stop offset='0' stop-color='#17543A'/><stop offset='1' stop-color='#4FA878'/></linearGradient></defs>
<rect width='800' height='260' fill='url(#g)'/>
<path d='M300 170Q450 70 600 130T800 90V260H300Z' fill='#fff' fill-opacity='.08'/>
<path d='M0 260V230Q250 120 520 190T800 150V260Z' fill='#5FB07A' fill-opacity='.55'/>
<path d='M180 260Q420 150 800 190V260Z' fill='#2E8A55'/>
<path d='M300 260Q520 190 800 215M420 260Q600 205 800 235' stroke='#9BD6A8' stroke-opacity='.6' fill='none' stroke-width='2'/>
<circle cx='690' cy='70' r='3' fill='#fff'/></svg>"""

_CURVAS = base64.b64encode((Path(__file__).parent / "assets" / "curvas.svg").read_bytes()).decode()
_LOGO = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' rx='9' fill='#1F5C3D'/>
<path d='M16 25v-8M16 17c0-4 2-6 6-6 0 4-2 6-6 6zM16 20c0-3-1.5-5-5-5 0 3 1.500 5 5 5z' fill='none' stroke='#fff' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'/></svg>"""

_ICONES = {
    "chat": "<path d='M7.9 20A9 9 0 1 0 4 16.1L2 22z'/>",
    "bot": "<path d='M12 8V4H8'/><rect width='16' height='12' x='4' y='8' rx='2'/><path d='M2 14h2M20 14h2M15 13v2M9 13v2'/>",
    "clipboard": "<rect width='8' height='4' x='8' y='2' rx='1'/><path d='M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2M12 11h4M12 16h4M8 11h.01M8 16h.01'/>",
    "bag": "<path d='M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4zM3 6h18M16 10a4 4 0 0 1-8 0'/>",
    "notebook": "<path d='M2 6h4M2 10h4M2 14h4M2 18h4'/><rect width='16' height='20' x='4' y='2' rx='2'/><path d='M16 2v20'/>",
    "wallet": "<path d='M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1'/><path d='M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4'/>",
}


def _svg(nome):
    return ("<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='1.8' "
            f"stroke-linecap='round' stroke-linejoin='round'>{_ICONES[nome]}</svg>")


_CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Bitter:wght@600;700&display=swap');
.stApp { background: #F4F7F5; }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1100px; padding-top: 2.5rem; }
h1, h2, h3, .hero h1 { font-family: 'Bitter', Georgia, serif !important; letter-spacing: -.01em; }
h1, h2, h3 { color: #14231B; }

/* barra lateral */
[data-testid="stSidebar"] { background: #fff; border-right: 1px solid #E3EAE5; }
[data-testid="stSidebarNav"]::before { content: "AgroCoop 4.0"; display: block; line-height: 32px;
  font: 700 1.2rem/32px sans-serif; color: #14231B; padding: .9rem 1rem .6rem 3.4rem;
  background: url("data:image/svg+xml,LOGO") no-repeat 1rem .9rem / 32px; }
[data-testid="stSidebarNav"] a { border-radius: 10px; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: #E8F0EA; font-weight: 600; color: #1F5C3D; }
.user { display: flex; gap: .7rem; align-items: center; padding: .8rem; border: 1px solid #E3EAE5;
  border-radius: 12px; margin-bottom: .6rem; }
.user small { color: #6B7A71; }
.av { width: 38px; height: 38px; border-radius: 50%; background: #1F5C3D; color: #fff;
  display: grid; place-items: center; font-weight: 700; flex: none; }

/* faixa principal */
.hero { color: #fff; padding: 2rem 2rem 2.2rem; border-radius: 18px; min-height: 150px;
  background: url("data:image/svg+xml,SVG") right bottom / cover no-repeat, #1F5C3D;
  box-shadow: 0 6px 18px rgba(31,92,61,.18); }
.hero h1 { color: #fff; margin: 0; padding: 0 0 .35rem; font-size: 2.2rem; }
.hero, .hero h1, .hero p { color: #fff !important; opacity: 1 !important; }
.hero p { margin: 0; font-size: 1.05rem; max-width: 34ch; }
.hero.topo { border-radius: 18px 18px 0 0; margin-bottom: -1rem; box-shadow: none; }

/* cartões */
[data-testid="stVerticalBlockBorderWrapper"] { background: #fff; border: 1px solid #E3EAE5 !important;
  border-radius: 14px; box-shadow: 0 2px 8px rgba(20,35,27,.05); }
[data-testid="stVerticalBlockBorderWrapper"]:has(.stTabs) { border-radius: 0 0 18px 18px;
  box-shadow: 0 10px 28px rgba(20,35,27,.10); padding: .6rem .8rem; }
.kpi { background: #fff; border: 1px solid #E3EAE5; border-radius: 14px; padding: 1.1rem 1.2rem;
  box-shadow: 0 2px 8px rgba(20,35,27,.05); }
.kpi-t { display: flex; gap: .5rem; align-items: center; font-weight: 600; color: #3A4A41; }
.kpi-v { font-size: 2rem; font-weight: 700; color: #14231B; margin-top: .3rem; }
.kpi-s { color: #6B7A71; font-size: .85rem; }
.qa { display: flex; gap: .9rem; align-items: center; margin-bottom: .6rem; }
.qa b { font-size: 1.1rem; color: #14231B; }
.qa span { color: #5A6A60; }
.tile { width: 46px; height: 46px; border-radius: 12px; display: grid; place-items: center;
  font-size: 1.4rem; flex: none; }
.tile svg { width: 56%; height: 56%; }
.azul { background: #E2ECFB; color: #2556A8; }
.pill { display: inline-block; padding: .15rem .7rem; border-radius: 99px; font-size: .8rem; font-weight: 500; }
.verde { background: #E3F4E8; color: #1F6B3F; } .amarelo { background: #FDF1CF; color: #8A6A0B; }
.laranja { background: #FDE7D6; color: #9A4E12; }
[data-testid="stPageLink"] a { border: 1px solid #D5DED8; border-radius: 9px; background: #fff;
  justify-content: center; padding: .3rem .8rem; }
[data-testid="stPageLink"] a:hover { background: #E8F0EA; border-color: #1F5C3D; }

/* formulários */
[data-baseweb="tab-list"] { background: #EEF2F0; border-radius: 12px; padding: 4px; gap: 4px; }
[data-baseweb="tab"] { flex: 1; justify-content: center; border-radius: 9px; height: 2.4rem; }
[data-baseweb="tab"][aria-selected="true"] { background: #fff; box-shadow: 0 1px 4px rgba(0,0,0,.12);
  color: #1F5C3D; font-weight: 600; }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none; }
[data-baseweb="input"], [data-baseweb="base-input"] { border-radius: 10px !important; }
.stButton button, .stFormSubmitButton button, .stDownloadButton button { border-radius: 10px; font-weight: 600; }
.stFormSubmitButton button { width: 100%; }
button[kind="primary"], button[kind="primaryFormSubmit"] { background: linear-gradient(180deg,#2A7A50,#1F5C3D);
  border: 0; color: #fff; }
</style>""".replace("SVG", quote(_SVG)).replace("LOGO", quote(_LOGO))


_FUNDO = "<style>" + """.stApp { background:
  url("data:image/svg+xml;base64,CURVAS") center / cover fixed no-repeat,
  repeating-linear-gradient(0deg, transparent 1 119px, rgba(31,92,61,.045) 119px 120px),
  repeating-linear-gradient(90deg, transparent 0 119px, rgba(31,92,61,.045) 119px 120px), #F4F7F5; }""".replace("CURVAS", _CURVAS) + "</style>"


def fundo_curvas():
    """Curvas de nível: usadas só no login e no início."""
    st.markdown(_FUNDO, unsafe_allow_html=True)


def aplicar_estilo():
    st.markdown(_CSS, unsafe_allow_html=True)


def hero(titulo, texto, topo=False):
    st.markdown(f'<div class="hero{" topo" if topo else ""}"><h1>{titulo}</h1><p>{texto}</p></div>',
                unsafe_allow_html=True)


def indicador(icone, cor, titulo, valor, legenda):
    st.markdown(f'<div class="kpi"><div class="kpi-t"><span class="tile pill {cor}" '
                f'style="width:54px;height:54px;border-radius:10px">{_svg(icone)}</span>{titulo}</div>'
                f'<div class="kpi-v">{valor}</div><div class="kpi-s">{legenda}</div></div>',
                unsafe_allow_html=True)


def atalho(pagina, icone, cor, titulo, texto, selo, acao):
    with st.container(border=True):
        st.markdown(f'<div class="qa"><div class="tile {cor}">{_svg(icone)}</div>'
                    f'<div><b>{titulo}</b><br><span>{texto}</span></div></div>', unsafe_allow_html=True)
        a, b = st.columns([3, 2], vertical_alignment="center")
        a.markdown(f'<span class="pill {"amarelo" if cor == "azul" else cor}">{selo}</span>', unsafe_allow_html=True)
        with b:
            st.page_link(pagina, label=acao)
