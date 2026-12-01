import base64
from itertools import combinations
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
import pulp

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
CIEL_CLAIR = "#DCEBFA"
JAUNE = "#E0A800"
FOND = "#F2F6FB"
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

/*
