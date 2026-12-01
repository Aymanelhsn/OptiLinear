from itertools import combinations

import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
import pulp

st.set_page_config(
    page_title="OptiLinear | Solveur PL",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------------------------------------------
# Palette nature : forêt, sauge, crème, ocre
# ----------------------------------------------------------------------
FORET = "#1B4332"
FORET_2 = "#2D6A4F"
SAUGE = "#74C69D"
MENTHE = "#D8F3DC"
OCRE = "#B7791F"
FOND = "#F6F8F3"
BLANC = "#FFFFFF"
BORD = "#D5E0D2"
TEXTE = "#1F2D24"
TEXTE_DOUX = "#5F7467"
COULEURS = ["#2D6A4F", "#B7791F", "#0E7490", "#9C4221",
            "#6B8E23", "#7C3A5A", "#3D7EA6", "#A3703C"]

# ----------------------------------------------------------------------
# Feuille de style
# ----------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Inter', 'Segoe UI', sans-serif;
}
.stApp { background: #F6F8F3; color: #1F2D24; }

.block-container {
    max-width: 1200px;
    padding-top: 1.6rem;
    padding-bottom: 4rem;
}
#MainMenu, footer { visibility: hidden; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #D5E0D2;
}
section[data-testid="stSidebar"] .block-container { padding-top: 1.5rem; }

.side-brand {
    display: flex; align-items: center; gap: 12px;
    padding-bottom: 14px; margin-bottom: 8px;
    border-bottom: 1px solid #D5E0D2;
}
.side-brand .logo {
    width: 40px; height: 40px; border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.3rem;
    background: linear-gradient(135deg, #1B4332, #2D6A4F);
}
.side-brand .nom { font-weight: 800; font-size: 1.2rem; color: #1B4332; line-height: 1.1; }
.side-brand .sous { font-size: 0.74rem; color: #5F7467; }

.side-titre {
    margin: 22px 0 6px 0;
    font-size: 0.72rem; font-weight: 700;
    letter-spacing: 0.1em; text-transform: uppercase;
    color: #B7791F;
}
.side-note {
    margin-top: 18px; padding: 12px 14px;
    border-radius: 12px; font-size: 0.82rem;
    background: #D8F3DC; border: 1px solid #B7E4C7; color: #1B4332;
}

/* ---------- En-tête ---------- */
.hero {
    position: relative; overflow: hidden;
    padding: 36px 42px;
    border-radius: 22px;
    background: linear-gradient(125deg, #1B4332 0%, #2D6A4F 55%, #40916C 100%);
    box-shadow: 0 16px 36px rgba(27,67,50,0.28);
    margin-bottom: 30px;
}
.hero::before {
    content: "🍃";
    position: absolute; right: 34px; top: 14px;
    font-size: 7rem; opacity: 0.14;
    transform: rotate(18deg);
}
.hero::after {
    content: "";
    position: absolute; right: -60px; bottom: -90px;
    width: 280px; height: 280px; border-radius: 50%;
    background: radial-gradient(circle, rgba(116,198,157,0.45), transparent 70%);
}
.hero .tag {
    display: inline-block; padding: 4px 13px; border-radius: 999px;
    font-size: 0.7rem; font-weight: 700; letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #D8F3DC; background: rgba(216,243,220,0.14);
    border: 1px solid rgba(216,243,220,0.40);
}
.hero h1 {
    position: relative; z-index: 1;
    margin: 14px 0 6px 0; font-size: 2.5rem; font-weight: 800;
    letter-spacing: -0.02em; color: #FFFFFF;
}
.hero h1 span { color: #B7E4C7; }
.hero p {
    position: relative; z-index: 1;
    margin: 0; font-size: 1.02rem; color: #D8F3DC; max-width: 740px;
}

/* ---------- Titres de section ---------- */
.section-title {
    display: flex; align-items: center; gap: 14px;
    margin: 34px 0 14px 0;
    font-size: 1.3rem; font-weight: 700; color: #1B4332;
}
.section-title .num {
    padding: 4px 11px; border-radius: 9px;
    font-size: 0.82rem; font-weight: 700;
    color: #1B4332; background: #B7E4C7;
}
.section-title .ligne { flex: 1; height: 1px; background: #D5E0D2; }

/* ---------- Cartes ---------- */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border: 1px solid #D5E0D2 !important;
    border-radius: 16px !important;
    box-shadow: 0 4px 16px rgba(27,67,50,0.07);
}

/* ---------- Tableau des contraintes ---------- */
.col-head {
    font-size: 0.72rem; font-weight: 700; letter-spacing: 0.08em;
    text-transform: uppercase; color: #5F7467; padding-bottom: 2px;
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
    color: #4B6354 !important;
}
div[data-baseweb="input"], div[data-baseweb="select"] > div {
    border-radius: 10px !important;
    background-color: #FBFDFA !important;
    border: 1px solid #C5D6C3 !important;
}
div[data-baseweb="input"]:focus-within,
div[data-baseweb="select"] > div:focus-within {
    border-color: #2D6A4F !important;
    box-shadow: 0 0 0 3px rgba(45,106,79,0.18);
}
div[data-baseweb="input"] input { color: #1F2D24 !important; font-weight: 600; }

/* ---------- Boutons ---------- */
.stButton > button[kind="primary"] {
    padding: 0.75rem 2.2rem; border: none; border-radius: 12px;
    font-size: 0.98rem; font-weight: 700; color: #FFFFFF;
    background: linear-gradient(135deg, #2D6A4F, #1B4332);
    border-bottom: 3px solid #B7791F;
    box-shadow: 0 8px 22px rgba(27,67,50,0.30);
    transition: all .2s ease;
}
.stButton > button[kind="primary"]:hover {
    color: #FFFFFF;
    transform: translateY(-2px);
    box-shadow: 0 12px 28px rgba(27,67,50,0.38);
    filter: brightness(1.08);
}
.stDownloadButton > button {
    border-radius: 10px; font-weight: 600;
    border: 1px solid #2D6A4F; color: #2D6A4F; background: #FFFFFF;
}
.stDownloadButton > button:hover { background: #2D6A4F; color: #FFFFFF; }

/* ---------- Métriques ---------- */
div[data-testid="stMetric"] {
    padding: 20px 24px; border-radius: 16px;
    background: linear-gradient(160deg, #FFFFFF, #F0F7F1);
    border: 1px solid #D5E0D2;
    border-left: 5px solid #40916C;
    box-shadow: 0 4px 16px rgba(27,67,50,0.07);
}
div[data-testid="stMetric"] label p {
    text-transform: uppercase; letter-spacing: 0.08em;
    font-size: 0.7rem !important; color: #5F7467 !important;
}
div[data-testid="stMetricValue"] {
    font-size: 2.2rem; font-weight: 800; color: #1B4332;
}

/* ---------- Divers ---------- */
div[data-testid="stAlert"] { border-radius: 12px; }
div[data-testid="stDataFrame"] {
    border-radius: 12px; overflow: hidden; border: 1px solid #D5E0D2;
}
h3 { color: #1B4332 !important; font-weight: 700 !important; }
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
    ax.set_facecolor("#FAFCF8")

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
        ax.fill(px, py, facecolor=SAUGE, alpha=0.35,
                edgecolor=FORET_2, linewidth=1.6,
                label="Domaine admissible")

    # Sommets
    for i, (sx, sy) in enumerate(sommets):
        ax.plot(sx, sy, "o", color=FORET, markersize=6,
                markeredgecolor="white", markeredgewidth=1.2, zorder=5)
        ax.annotate(f"S{i+1}", (sx, sy), textcoords="offset points",
                    xytext=(8, 8), fontsize=9, color=FORET,
                    fontweight="bold")

    # Isovaleur et optimum
    if solution is not None:
        sx, sy = solution
        z = c1 * sx + c2 * sy
        if c2 != 0:
            ax.plot(x_vals, (z - c1 * x_vals) / c2, "--",
                    color=OCRE, linewidth=2.2, label=f"Z = {z:.2f}")
        elif c1 != 0:
            ax.axvline(z / c1, color=OCRE, linestyle="--", linewidth=2.2,
                       label=f"Z = {z:.2f}")
        ax.plot(sx, sy, "*", color="#F4B942", markersize=22,
                markeredgecolor=FORET, markeredgewidth=1.2,
                zorder=6, label="Optimum")

    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)
    ax.set_xlabel("x", color=TEXTE_DOUX, fontsize=11)
    ax.set_ylabel("y", color=TEXTE_DOUX, fontsize=11)
    ax.set_title("Méthode graphique", color=FORET,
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
        <div class="logo">🌿</div>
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

# ======================================================================
# EN-TÊTE
# ======================================================================
st.markdown("""
<div class="hero">
    <span class="tag">Recherche opérationnelle</span>
    <h1>Opti<span>Linear</span></h1>
    <p>Modélisez, résolvez et visualisez vos programmes linéaires à deux
    variables : méthode graphique et solveur CBC (PuLP).</p>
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
lancer = st.button("🌱  Résoudre le problème", type="primary")

# ======================================================================
# Résolution
# ======================================================================
if lancer:

    sens = (pulp.LpMaximize if mode == "Maximisation"
            else pulp.LpMinimize)

    probleme = pulp.LpProblem("Optimisation", sens)

    # Variables de décision
    x = pulp.LpVariable("x", lowBound=0)
    y = pulp.LpVariable("y", lowBound=0)

    # Fonction objectif
    probleme += c1 * x + c2 * y

    # Contraintes
    for a, b, signe, d in contraintes:
        if signe == "<=":
            probleme += a * x + b * y <= d
        elif signe == ">=":
            probleme += a * x + b * y >= d
        else:
            probleme += a * x + b * y == d

    # Résolution avec CBC (binaire fourni avec PuLP)
    try:
        probleme.solve(pulp.PULP_CBC_CMD(msg=False))
    except pulp.PulpSolverError as e:
        st.error(f"Erreur du solveur CBC : {e}")
        st.stop()

    # ------------------------------------------------------------------
    # 03. Résultats
    # ------------------------------------------------------------------
    section(3, "Résultats")

    statut = pulp.LpStatus[probleme.status]
    solution = None

    if statut == "Optimal":
        st.success("Solution optimale trouvée.")

        col1, col2, col3 = st.columns(3)
        col1.metric("Variable x", round(float(pulp.value(x)), 4))
        col2.metric("Variable y", round(float(pulp.value(y)), 4))
        col3.metric("Valeur optimale Z",
                    round(float(pulp.value(probleme.objective)), 4))

        solution = (pulp.value(x), pulp.value(y))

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
            st.success(
                f"Valeur optimale : "
                f"{pulp.value(probleme.objective):.4f}"
            )

    except Exception as e:
        st.error(f"Erreur graphique : {e}")
