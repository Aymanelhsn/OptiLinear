import base64
from itertools import combinations
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

try:
    import pulp
except Exception:  # PuLP absent ou cassé : on utilisera SciPy
    pulp = None

st.set_page_config(
    page_title="OptiLinear | Solveur PL",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------------------------------------------
# Informations de l'auteur
# ----------------------------------------------------------------------
NOM = "El Hassouni Ayman"
ROLE = "Étudiant · Recherche opérationnelle"

DOSSIER = Path(__file__).parent


def trouver_image(*noms):
    """Retourne le premier fichier existant parmi les noms donnés."""
    for nom in noms:
        chemin = DOSSIER / nom
        if chemin.exists():
            return chemin
    return None


PHOTO = trouver_image("photo.jpg", "photo.jpeg", "photo.png")
ILLUSTRATION = trouver_image("optimisation.png", "optimisation.jpg",
                             "optimisation.jpeg")

# ----------------------------------------------------------------------
# Palette : bleu marine, bleu, ciel, jaune
# ----------------------------------------------------------------------
MARINE = "#0B2D5B"
BLEU = "#0F5FB5"
CIEL = "#8DB8E8"
JAUNE = "#E0A800"
BLANC = "#FFFFFF"
BORD = "#D3DEEC"
TEXTE = "#12263F"
TEXTE_DOUX = "#5B6F8A"
COULEURS = ["#0F5FB5", "#E0A800", "#0E9F8E", "#D1495B",
            "#7A5CFA", "#F28C28", "#3D7EA6", "#6B8E23"]


# ----------------------------------------------------------------------
# Photo de l'auteur (intégrée en base64)
# ----------------------------------------------------------------------
@st.cache_data
def photo_data_uri(chemin):
    if not chemin:
        return None
    try:
        chemin = Path(chemin)
        mime = "image/png" if chemin.suffix.lower() == ".png" else "image/jpeg"
        data = base64.b64encode(chemin.read_bytes()).decode()
        return f"data:{mime};base64,{data}"
    except Exception:
        return None


def avatar_html(classe):
    uri = photo_data_uri(str(PHOTO) if PHOTO else None)
    if uri:
        return f'<img class="{classe}" src="{uri}" alt="{NOM}"/>'
    return f'<div class="{classe} avatar-vide">👤</div>'


# ----------------------------------------------------------------------
# Feuille de style
# ----------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Inter', 'Segoe UI', sans-serif;
}
.stApp { background: #F2F6FB; color: #12263F; }

.block-container {
    max-width: 1200px;
    padding-top: 1.6rem;
    padding-bottom: 4rem;
}
#MainMenu, footer { visibility: hidden; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #D3DEEC;
}
section[data-testid="stSidebar"] .block-container { padding-top: 1.5rem; }

.side-brand {
    display: flex; align-items: center; gap: 12px;
    padding-bottom: 14px; margin-bottom: 8px;
    border-bottom: 1px solid #D3DEEC;
}
.side-brand .logo {
    width: 40px; height: 40px; border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.3rem;
    background: linear-gradient(135deg, #0B2D5B, #0F5FB5);
}
.side-brand .nom { font-weight: 800; font-size: 1.2rem; color: #0B2D5B; line-height: 1.1; }
.side-brand .sous { font-size: 0.74rem; color: #5B6F8A; }

.side-titre {
    margin: 22px 0 6px 0;
    font-size: 0.72rem; font-weight: 700;
    letter-spacing: 0.1em; text-transform: uppercase;
    color: #B98600;
}
.side-note {
    margin-top: 18px; padding: 12px 14px;
    border-radius: 12px; font-size: 0.82rem;
    background: #DCEBFA; border: 1px solid #BBD6F3; color: #0B2D5B;
}

/* ---------- Carte auteur (sidebar) ---------- */
.side-auteur {
    display: flex; align-items: center; gap: 12px;
    margin-top: 26px; padding: 12px 14px;
    border-radius: 14px;
    background: #EEF4FB; border: 1px solid #D3DEEC;
}
.photo-side {
    width: 52px; height: 52px; border-radius: 50%;
    object-fit: cover; object-position: center top;
    border: 2px solid #0F5FB5; flex-shrink: 0;
}
.side-auteur .label {
    font-size: 0.66rem; font-weight: 700; letter-spacing: 0.1em;
    text-transform: uppercase; color: #B98600;
}
.side-auteur .nom { font-weight: 700; font-size: 0.92rem; color: #0B2D5B; line-height: 1.2; }
.side-auteur .role { font-size: 0.72rem; color: #5B6F8A; }

.avatar-vide {
    display: flex; align-items: center; justify-content: center;
    background: #DCEBFA; font-size: 1.6rem;
}

/* ---------- En-tête ---------- */
.hero {
    position: relative; overflow: hidden;
    display: flex; align-items: center; justify-content: space-between;
    gap: 30px;
    padding: 36px 42px;
    border-radius: 22px;
    background: linear-gradient(125deg, #0B2D5B 0%, #0F4C9A 55%, #2B7DE0 100%);
    border-bottom: 5px solid #E0A800;
    box-shadow: 0 16px 36px rgba(11,45,91,0.30);
    margin-bottom: 30px;
}
.hero::before {
    content: "⚙️";
    position: absolute; right: 230px; top: 10px;
    font-size: 7rem; opacity: 0.12;
    transform: rotate(18deg);
}
.hero::after {
    content: "";
    position: absolute; right: -60px; bottom: -90px;
    width: 280px; height: 280px; border-radius: 50%;
    background: radial-gradient(circle, rgba(141,184,232,0.45), transparent 70%);
}
.hero-texte { position: relative; z-index: 1; }
.hero .tag {
    display: inline-block; padding: 4px 13px; border-radius: 999px;
    font-size: 0.7rem; font-weight: 700; letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #FFE08A; background: rgba(224,168,0,0.16);
    border: 1px solid rgba(255,224,138,0.45);
}
.hero h1 {
    margin: 14px 0 6px 0; font-size: 2.5rem; font-weight: 800;
    letter-spacing: -0.02em; color: #FFFFFF;
}
.hero h1 span { color: #FFD04D; }
.hero p {
    margin: 0; font-size: 1.02rem; color: #DCEBFA; max-width: 640px;
}

.hero-auteur {
    position: relative; z-index: 1;
    text-align: center; flex-shrink: 0;
}
.photo-hero {
    width: 140px; height: 140px; border-radius: 50%;
    object-fit: cover; object-position: center top;
    border: 4px solid #FFD04D;
    box-shadow: 0 0 0 6px rgba(255,208,77,0.22),
                0 12px 28px rgba(0,0,0,0.35);
    background: #FFFFFF;
}
.hero-auteur .nom { margin-top: 12px; font-weight: 700; font-size: 1rem; color: #FFFFFF; }
.hero-auteur .role { font-size: 0.74rem; color: #BBD6F3; }
.hero-auteur .avatar-vide { margin: 0 auto; }

@media (max-width: 800px) {
    .hero { flex-direction: column-reverse; text-align: center; }
}

/* ---------- Bandeau illustration ---------- */
.ill-texte .petit {
    font-size: 0.7rem; font-weight: 700; letter-spacing: 0.1em;
    text-transform: uppercase; color: #B98600;
}
.ill-texte h3 { margin: 6px 0 10px 0; font-size: 1.5rem; }
.ill-texte p { color: #44587A; font-size: 0.95rem; line-height: 1.55; }
.ill-points { margin-top: 14px; }
.ill-point {
    display: flex; align-items: center; gap: 10px;
    margin-bottom: 9px; font-size: 0.9rem; font-weight: 600; color: #0B2D5B;
}
.ill-point .ico {
    width: 30px; height: 30px; border-radius: 9px;
    display: flex; align-items: center; justify-content: center;
    background: #DCEBFA; font-size: 0.95rem;
}
div[data-testid="stImage"] img { border-radius: 14px; }

/* ---------- Titres de section ---------- */
.section-title {
    display: flex; align-items: center; gap: 14px;
    margin: 34px 0 14px 0;
    font-size: 1.3rem; font-weight: 700; color: #0B2D5B;
}
.section-title .num {
    padding: 4px 11px; border-radius: 9px;
    font-size: 0.82rem; font-weight: 700;
    color: #0B2D5B; background: #FFD04D;
}
.section-title .ligne { flex: 1; height: 1px; background: #D3DEEC; }

/* ---------- Cartes ---------- */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border: 1px solid #D3DEEC !important;
    border-radius: 16px !important;
    box-shadow: 0 4px 16px rgba(11,45,91,0.07);
}

/* ---------- Tableau des contraintes ---------- */
.col-head {
    font-size: 0.72rem; font-weight: 700; letter-spacing: 0.08em;
    text-transform: uppercase; color: #5B6F8A; padding-bottom: 2px;
}
.cbadge {
    display: flex; align-items: center; justify-content: center;
    height: 40px; border-radius: 10px;
    font-weight: 800; font-size: 0.9rem; color: #FFFFFF;
    letter-spacing: 0.03em;
}

/* ---------- Champs ---------- */
label, .stNumberInput label p, .stSelectbox label p {
    font-size: 0.78rem !important; font-weight: 600 !important;
    color: #44587A !important;
}
div[data-baseweb="input"], div[data-baseweb="select"] > div {
    border-radius: 10px !important;
    background-color: #FAFCFF !important;
    border: 1px solid #C3D3E8 !important;
}
div[data-baseweb="input"]:focus-within,
div[data-baseweb="select"] > div:focus-within {
    border-color: #0F5FB5 !important;
    box-shadow: 0 0 0 3px rgba(15,95,181,0.18);
}
div[data-baseweb="input"] input { color: #12263F !important; font-weight: 600; }

/* ---------- Boutons ---------- */
.stButton > button[kind="primary"] {
    padding: 0.75rem 2.2rem; border: none; border-radius: 12px;
    font-size: 0.98rem; font-weight: 700; color: #FFFFFF;
    background: linear-gradient(135deg, #0F5FB5, #0B2D5B);
    border-bottom: 3px solid #E0A800;
    box-shadow: 0 8px 22px rgba(11,45,91,0.32);
    transition: all .2s ease;
}
.stButton > button[kind="primary"]:hover {
    color: #FFFFFF;
    transform: translateY(-2px);
    box-shadow: 0 12px 28px rgba(11,45,91,0.40);
    filter: brightness(1.1);
}
.stDownloadButton > button {
    border-radius: 10px; font-weight: 600;
    border: 1px solid #0F5FB5; color: #0F5FB5; background: #FFFFFF;
}
.stDownloadButton > button:hover { background: #0F5FB5; color: #FFFFFF; }

/* ---------- Métriques ---------- */
div[data-testid="stMetric"] {
    padding: 20px 24px; border-radius: 16px;
    background: linear-gradient(160deg, #FFFFFF, #EEF4FB);
    border: 1px solid #D3DEEC;
    border-left: 5px solid #E0A800;
    box-shadow: 0 4px 16px rgba(11,45,91,0.07);
}
div[data-testid="stMetric"] label p {
    text-transform: uppercase; letter-spacing: 0.08em;
    font-size: 0.7rem !important; color: #5B6F8A !important;
}
div[data-testid="stMetricValue"] {
    font-size: 2.2rem; font-weight: 800; color: #0B2D5B;
}

/* ---------- Pied de page ---------- */
.pied {
    display: flex; align-items: center; justify-content: center; gap: 12px;
    margin-top: 56px; padding-top: 22px;
    border-top: 1px solid #D3DEEC;
    font-size: 0.85rem; color: #5B6F8A;
}
.photo-pied {
    width: 34px; height: 34px; border-radius: 50%;
    object-fit: cover; object-position: center top;
    border: 2px solid #0F5FB5;
}
.pied b { color: #0B2D5B; }

/* ---------- Divers ---------- */
div[data-testid="stAlert"] { border-radius: 12px; }
div[data-testid="stDataFrame"] {
    border-radius: 12px; overflow: hidden; border: 1px solid #D3DEEC;
}
h3 { color: #0B2D5B !important; font-weight: 700 !important; }
</style>
""", unsafe_allow_html=True)


def section(numero, titre):
    st.markdown(
        f'<div class="section-title"><span class="num">{numero:02d}</span>'
        f'{titre}<span class="ligne"></span></div>',
        unsafe_allow_html=True
    )


# ----------------------------------------------------------------------
# Utilitaires d'affichage
# ----------------------------------------------------------------------
LATEX_SIGNE = {"<=": r"\leq", ">=": r"\geq", "=": "="}


def expr(a, b):
    """Écrit a x + b y proprement (LaTeX)."""
    termes = []
    for coef, var in ((a, "x"), (b, "y")):
        if abs(coef) < 1e-12:
            continue
        signe = "-" if coef < 0 else "+"
        v = abs(coef)
        c = "" if abs(v - 1) < 1e-12 else f"{v:g}"
        termes.append((signe, f"{c}{var}"))
    if not termes:
        return "0"
    out = ("-" if termes[0][0] == "-" else "") + termes[0][1]
    for s, t in termes[1:]:
        out += f" {s} {t}"
    return out


# ----------------------------------------------------------------------
# Résolution : PuLP (CBC) en priorité, SciPy (HiGHS) en secours
# ----------------------------------------------------------------------
def resoudre_pulp(mode, c1, c2, contraintes):
    sens = pulp.LpMaximize if mode == "Maximisation" else pulp.LpMinimize
    probleme = pulp.LpProblem("Optimisation", sens)

    x = pulp.LpVariable("x", lowBound=0)
    y = pulp.LpVariable("y", lowBound=0)

    probleme += c1 * x + c2 * y

    for a, b, signe, d in contraintes:
        if signe == "<=":
            probleme += a * x + b * y <= d
        elif signe == ">=":
            probleme += a * x + b * y >= d
        else:
            probleme += a * x + b * y == d

    probleme.solve(pulp.PULP_CBC_CMD(msg=False))
    statut = pulp.LpStatus[probleme.status]

    if statut == "Optimal":
        vx = float(pulp.value(x))
        vy = float(pulp.value(y))
        return statut, vx, vy, c1 * vx + c2 * vy
    return statut, None, None, None


def resoudre_scipy(mode, c1, c2, contraintes):
    from scipy.optimize import linprog

    signe_obj = -1.0 if mode == "Maximisation" else 1.0
    c = [signe_obj * c1, signe_obj * c2]

    A_ub, b_ub, A_eq, b_eq = [], [], [], []
    for a, b, signe, d in contraintes:
        if signe == "<=":
            A_ub.append([a, b]); b_ub.append(d)
        elif signe == ">=":
            A_ub.append([-a, -b]); b_ub.append(-d)
        else:
            A_eq.append([a, b]); b_eq.append(d)

    res = linprog(
        c,
        A_ub=A_ub or None, b_ub=b_ub or None,
        A_eq=A_eq or None, b_eq=b_eq or None,
        bounds=[(0, None), (0, None)],
        method="highs"
    )

    if res.status == 0:
        vx, vy = float(res.x[0]), float(res.x[1])
        return "Optimal", vx, vy, c1 * vx + c2 * vy
    if res.status == 2:
        return "Infeasible", None, None, None
    if res.status == 3:
        return "Unbounded", None, None, None
    return f"Erreur ({res.message})", None, None, None


def resoudre(mode, c1, c2, contraintes):
    """Retourne (statut, x, y, z, nom_du_solveur, avertissement)."""
    avertissement = None

    if pulp is not None:
        try:
            statut, vx, vy, z = resoudre_pulp(mode, c1, c2, contraintes)
            return statut, vx, vy, z, "PuLP (CBC)", None
        except Exception as e:
            avertissement = (f"PuLP indisponible sur ce serveur "
                             f"({type(e).__name__} : {e}). "
                             f"Résolution assurée par SciPy.")
    else:
        avertissement = "PuLP non installé. Résolution assurée par SciPy."

    statut, vx, vy, z = resoudre_scipy(mode, c1, c2, contraintes)
    return statut, vx, vy, z, "SciPy (HiGHS)", avertissement


# ----------------------------------------------------------------------
# Méthode graphique
# ----------------------------------------------------------------------
def est_admissible(x, y, contraintes, tol=1e-7):
    if x < -tol or y < -tol:
        return False
    for a, b, signe, d in contraintes:
        v = a * x + b * y
        if signe == "<=" and v > d + tol:
            return False
        if signe == ">=" and v < d - tol:
            return False
        if signe == "=" and abs(v - d) > tol:
            return False
    return True


def calculer_sommets(contraintes):
    droites = [(a, b, d) for a, b, _, d in contraintes]
    droites += [(1.0, 0.0, 0.0), (0.0, 1.0, 0.0)]  # axes

    sommets = []
    for (a1, b1, d1), (a2, b2, d2) in combinations(droites, 2):
        det = a1 * b2 - a2 * b1
        if abs(det) < 1e-12:
            continue
        x = (d1 * b2 - d2 * b1) / det
        y = (a1 * d2 - a2 * d1) / det
        if est_admissible(x, y, contraintes):
            if not any(abs(x - sx) < 1e-6 and abs(y - sy) < 1e-6
                       for sx, sy in sommets):
                sommets.append((x, y))
    return sommets


def tracer_graphique(contraintes, c1, c2, solution=None):
    sommets = calculer_sommets(contraintes)

    xs = [s[0] for s in sommets]
    ys = [s[1] for s in sommets]
    for a, b, _, d in contraintes:
        if a != 0 and d / a > 0:
            xs.append(d / a)
        if b != 0 and d / b > 0:
            ys.append(d / b)
    xmax = max(xs + [5.0]) * 1.2
    ymax = max(ys + [5.0]) * 1.2

    fig, ax = plt.subplots(figsize=(8, 6))
    fig.patch.set_facecolor(BLANC)
    ax.set_facecolor("#FAFCFF")

    x_vals = np.linspace(0, xmax, 400)

    # Droites des contraintes
    for i, (a, b, signe, d) in enumerate(contraintes):
        couleur = COULEURS[i % len(COULEURS)]
        label = f"C{i+1} : {a:g}x + {b:g}y {signe} {d:g}"
        if b != 0:
            ax.plot(x_vals, (d - a * x_vals) / b,
                    color=couleur, linewidth=2.2, label=label)
        elif a != 0:
            ax.axvline(d / a, color=couleur, linewidth=2.2, label=label)

    # Domaine admissible
    if len(sommets) >= 3:
        cx = sum(s[0] for s in sommets) / len(sommets)
        cy = sum(s[1] for s in sommets) / len(sommets)
        tries = sorted(sommets,
                       key=lambda s: np.arctan2(s[1] - cy, s[0] - cx))
        px, py = zip(*tries)
        ax.fill(px, py, facecolor=CIEL, alpha=0.40,
                edgecolor=BLEU, linewidth=1.6,
                label="Domaine admissible")

    # Sommets
    for i, (sx, sy) in enumerate(sommets):
        ax.plot(sx, sy, "o", color=MARINE, markersize=6,
                markeredgecolor="white", markeredgewidth=1.2, zorder=5)
        ax.annotate(f"S{i+1}", (sx, sy), textcoords="offset points",
                    xytext=(8, 8), fontsize=9, color=MARINE,
                    fontweight="bold")

    # Isovaleur et optimum
    if solution is not None:
        sx, sy = solution
        z = c1 * sx + c2 * sy
        if c2 != 0:
            ax.plot(x_vals, (z - c1 * x_vals) / c2, "--",
                    color=JAUNE, linewidth=2.2, label=f"Z = {z:.2f}")
        elif c1 != 0:
            ax.axvline(z / c1, color=JAUNE, linestyle="--", linewidth=2.2,
                       label=f"Z = {z:.2f}")
        ax.plot(sx, sy, "*", color="#FFD04D", markersize=22,
                markeredgecolor=MARINE, markeredgewidth=1.2,
                zorder=6, label="Optimum")

    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)
    ax.set_xlabel("x", color=TEXTE_DOUX, fontsize=11)
    ax.set_ylabel("y", color=TEXTE_DOUX, fontsize=11)
    ax.set_title("Méthode graphique", color=MARINE,
                 fontsize=14, fontweight="bold", pad=14)
    ax.tick_params(colors=TEXTE_DOUX)
    ax.grid(True, color=BORD, linewidth=0.8)
    for cote in ax.spines.values():
        cote.set_color(BORD)

    leg = ax.legend(loc="upper right", fontsize=8, frameon=True)
    leg.get_frame().set_facecolor(BLANC)
    leg.get_frame().set_edgecolor(BORD)
    for t in leg.get_texts():
        t.set_color(TEXTE)

    fig.tight_layout()
    return fig, sommets


# ======================================================================
# SIDEBAR : panneau de configuration
# ======================================================================
with st.sidebar:
    st.markdown("""
    <div class="side-brand">
        <div class="logo">📈</div>
        <div>
            <div class="nom">OptiLinear</div>
            <div class="sous">Panneau de configuration</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="side-titre">Type d\'optimisation</div>',
                unsafe_allow_html=True)
    mode = st.selectbox("Type d'optimisation",
                        ["Maximisation", "Minimisation"],
                        label_visibility="collapsed")

    st.markdown('<div class="side-titre">Fonction objectif</div>',
                unsafe_allow_html=True)
    st.latex("Z = c_1x + c_2y")
    c1 = st.number_input("Coefficient c₁ (x)", value=3.0)
    c2 = st.number_input("Coefficient c₂ (y)", value=2.0)

    st.markdown('<div class="side-titre">Dimensions</div>',
                unsafe_allow_html=True)
    n = st.number_input("Nombre de contraintes",
                        min_value=1, max_value=15, value=3)

    st.markdown(
        '<div class="side-note">Variables de décision : '
        '<b>x ≥ 0</b> et <b>y ≥ 0</b></div>',
        unsafe_allow_html=True
    )

    # Carte de l'auteur
    st.markdown(f"""
    <div class="side-auteur">
        {avatar_html("photo-side")}
        <div>
            <div class="label">Réalisé par</div>
            <div class="nom">{NOM}</div>
            <div class="role">{ROLE}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ======================================================================
# EN-TÊTE
# ======================================================================
st.markdown(f"""
<div class="hero">
    <div class="hero-texte">
        <span class="tag">Recherche opérationnelle</span>
        <h1>Opti<span>Linear</span></h1>
        <p>Modélisez, résolvez et visualisez vos programmes linéaires à deux
        variables : méthode graphique et solveur d'optimisation.</p>
    </div>
    <div class="hero-auteur">
        {avatar_html("photo-hero")}
        <div class="nom">{NOM}</div>
        <div class="role">{ROLE}</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ======================================================================
# BANDEAU ILLUSTRATION
# ======================================================================
if ILLUSTRATION:
    with st.container(border=True):
        col_img, col_txt = st.columns([3, 2], vertical_alignment="center")

        with col_img:
            st.image(str(ILLUSTRATION), use_container_width=True)

        with col_txt:
            st.markdown("""
            <div class="ill-texte">
                <div class="petit">Optimiser pour mieux décider</div>
                <h3>Une démarche d'amélioration continue</h3>
                <p>La programmation linéaire permet de tirer le meilleur
                parti de ressources limitées : trouver la solution la plus
                performante tout en respectant chaque contrainte.</p>
                <div class="ill-points">
                    <div class="ill-point"><span class="ico">💡</span>
                        Modéliser le problème</div>
                    <div class="ill-point"><span class="ico">⚙️</span>
                        Résoudre avec un solveur</div>
                    <div class="ill-point"><span class="ico">✅</span>
                        Valider la solution optimale</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

# ======================================================================
# 01. Contraintes
# ======================================================================
section(1, "Contraintes du modèle")

exemples = [(1.0, 1.0, 4.0), (1.0, 0.0, 2.0), (0.0, 1.0, 3.0)]
largeurs = [0.7, 2, 2, 1.4, 2]
contraintes = []

with st.container(border=True):
    entetes = st.columns(largeurs)
    for col, titre in zip(entetes, ["", "Coef. x", "Coef. y",
                                    "Signe", "Second membre"]):
        col.markdown(f'<div class="col-head">{titre}</div>',
                     unsafe_allow_html=True)

    for i in range(int(n)):
        a0, b0, d0 = exemples[i] if i < 3 else (1.0, 1.0, 5.0)
        couleur = COULEURS[i % len(COULEURS)]

        cols = st.columns(largeurs)
        cols[0].markdown(
            f'<div class="cbadge" style="background:{couleur}">'
            f'C{i+1}</div>', unsafe_allow_html=True)
        a = cols[1].number_input("x", value=a0, key=f"a{i}",
                                 label_visibility="collapsed")
        b = cols[2].number_input("y", value=b0, key=f"b{i}",
                                 label_visibility="collapsed")
        signe = cols[3].selectbox("Signe", ["<=", ">=", "="],
                                  key=f"s{i}",
                                  label_visibility="collapsed")
        d = cols[4].number_input("Second membre", value=d0,
                                 key=f"d{i}",
                                 label_visibility="collapsed")
        contraintes.append((a, b, signe, d))

# ======================================================================
# 02. Aperçu du modèle
# ======================================================================
section(2, "Aperçu du modèle")

verbe = r"\max" if mode == "Maximisation" else r"\min"
lignes = r" \\ ".join(
    f"{expr(a, b)} {LATEX_SIGNE[s]} {d:g}" for a, b, s, d in contraintes
)
modele = (
    rf"{verbe}\ Z = {expr(c1, c2)} \qquad \text{{s.c.}} \quad "
    rf"\begin{{cases}} {lignes} \\ x,\ y \geq 0 \end{{cases}}"
)

with st.container(border=True):
    st.latex(modele)

st.write("")
lancer = st.button("▶  Résoudre le problème", type="primary")

# ======================================================================
# Résolution
# ======================================================================
if lancer:

    statut, vx, vy, vz, solveur, avertissement = resoudre(
        mode, c1, c2, contraintes
    )

    # ------------------------------------------------------------------
    # 03. Résultats
    # ------------------------------------------------------------------
    section(3, "Résultats")

    if avertissement:
        st.info(avertissement)

    solution = None

    if statut == "Optimal":
        st.success(f"Solution optimale trouvée · solveur : {solveur}")

        col1, col2, col3 = st.columns(3)
        col1.metric("Variable x", round(vx, 4))
        col2.metric("Variable y", round(vy, 4))
        col3.metric("Valeur optimale Z", round(vz, 4))

        solution = (vx, vy)

    elif statut == "Infeasible":
        st.error("Problème infaisable : aucune solution ne vérifie "
                 "toutes les contraintes.")
    elif statut == "Unbounded":
        st.warning("Problème non borné : la fonction objectif peut "
                   "croître indéfiniment.")
    else:
        st.warning(f"Statut : {statut}")

    # ------------------------------------------------------------------
    # 04. Approche graphique
    # ------------------------------------------------------------------
    section(4, "Approche graphique")

    try:
        fig, sommets = tracer_graphique(contraintes, c1, c2, solution)

        gauche, droite = st.columns([3, 2])

        with gauche:
            with st.container(border=True):
                st.pyplot(fig)

        with droite:
            st.subheader("Tableau des sommets")

            tableau = []
            for i, (sx, sy) in enumerate(sommets):
                z = c1 * sx + c2 * sy
                est_opt = (solution is not None
                           and abs(sx - solution[0]) < 1e-6
                           and abs(sy - solution[1]) < 1e-6)
                tableau.append({
                    "Sommet": f"S{i+1}",
                    "x": round(float(sx), 4),
                    "y": round(float(sy), 4),
                    "Z": round(float(z), 4),
                    "Optimum": "★" if est_opt else ""
                })

            if tableau:
                st.dataframe(tableau, hide_index=True)

                csv = "Sommet;x;y;Z\n" + "\n".join(
                    f"{t['Sommet']};{t['x']};{t['y']};{t['Z']}"
                    for t in tableau
                )
                st.download_button(
                    "⬇  Exporter les sommets (CSV)",
                    csv, file_name="sommets.csv", mime="text/csv"
                )
            else:
                st.info("Aucun sommet admissible.")

        if solution is not None:
            st.success(f"Valeur optimale : {vz:.4f}")

    except Exception as e:
        st.error(f"Erreur graphique : {e}")

# ======================================================================
# Pied de page
# ======================================================================
st.markdown(f"""
<div class="pied">
    {avatar_html("photo-pied")}
    <span>Application développée par <b>{NOM}</b> · OptiLinear © 2026</span>
</div>
""", unsafe_allow_html=True)
