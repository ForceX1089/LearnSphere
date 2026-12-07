from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


OUT = Path(__file__).with_name("LearnSphere_Presentation_Soutenance.pptx")
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

C = {
    "navy": "142A35",
    "navy2": "1C3B45",
    "teal": "16847E",
    "teal-dark": "105C5A",
    "teal2": "58B7A9",
    "mint": "DDF2EC",
    "paper": "F7F8F5",
    "white": "FFFFFF",
    "ink": "20343D",
    "muted": "65777E",
    "line": "DCE5E1",
    "gold": "D7AA61",
    "coral": "D98268",
    "blue": "5C91B3",
    "pale_blue": "E8F0F5",
    "pale_gold": "F5EBDD",
    "pale_coral": "F7EAE5",
    "pale_mint": "E7F2EE",
}


def rgb(hex_value):
    return RGBColor.from_string(hex_value)


def set_bg(slide, color="paper"):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(C[color])


def add_shape(slide, x, y, w, h, fill, radius=False, line=None, transparency=0):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(C[fill] if fill in C else fill)
    shape.fill.transparency = transparency
    shape.line.fill.background() if line is None else None
    if line is not None:
        shape.line.color.rgb = rgb(C[line] if line in C else line)
        shape.line.width = Pt(1)
    if radius:
        try:
            shape.adjustments[0] = 0.12
        except Exception:
            pass
    return shape


def add_text(slide, text, x, y, w, h, size=16, color="ink", bold=False,
             font="Aptos", align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
             margin=0, italic=False, fit=True):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.space_after = Pt(0)
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = rgb(C[color] if color in C else color)
    if fit:
        try:
            tf.fit_text(font_family=font, max_size=size)
        except Exception:
            pass
    return box


def add_rich_lines(slide, lines, x, y, w, h, size=15, color="ink", gap=8):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.level = 0
        r = p.add_run()
        r.text = line
        r.font.name = "Aptos"
        r.font.size = Pt(size)
        r.font.color.rgb = rgb(C[color])
    return box


def add_bullet(slide, text, x, y, w, size=15, color="ink", bullet_color="teal"):
    add_shape(slide, x, y + 0.11, 0.09, 0.09, bullet_color, radius=True)
    add_text(slide, text, x + 0.22, y, w - 0.22, 0.55, size=size, color=color)


def add_header(slide, section, title, subtitle=None, number=None):
    add_text(slide, section.upper(), 0.72, 0.42, 5.5, 0.25, size=9, color="teal", bold=True)
    add_text(slide, title, 0.72, 0.78, 11.8, 0.62, size=27, color="navy", bold=True, font="Georgia")
    add_shape(slide, 0.72, 1.52, 0.72, 0.045, "gold")
    if subtitle:
        add_text(slide, subtitle, 0.72, 1.68, 11.7, 0.42, size=12, color="muted")
    add_shape(slide, 0.72, 7.08, 11.9, 0.012, "line")
    add_text(slide, "LEARNSPHERE  ·  RAPPORT DE STAGE", 0.72, 7.15, 5, 0.18, size=7.5, color="muted", bold=True)
    if number is not None:
        add_text(slide, f"{number:02d}", 11.9, 7.12, 0.7, 0.22, size=9, color="teal", bold=True, align=PP_ALIGN.RIGHT)


def new_slide(section, title, subtitle=None):
    slide = prs.slides.add_slide(BLANK)
    set_bg(slide)
    add_header(slide, section, title, subtitle, len(prs.slides))
    return slide


def card(slide, x, y, w, h, title, body, accent="teal", fill="white", title_size=15, body_size=11):
    add_shape(slide, x, y, w, h, fill, radius=True, line="line")
    add_shape(slide, x, y, 0.075, h, accent, radius=True)
    add_text(slide, title, x + 0.24, y + 0.18, w - 0.42, 0.34, size=title_size, color="navy", bold=True)
    add_text(slide, body, x + 0.24, y + 0.62, w - 0.43, h - 0.78, size=body_size, color="muted")


def label(slide, text, x, y, w, fill="mint", fg="teal"):
    add_shape(slide, x, y, w, 0.32, fill, radius=True)
    add_text(slide, text, x + 0.08, y + 0.035, w - 0.16, 0.21, size=8.5, color=fg, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


def connector(slide, x1, y1, x2, y2, color="teal2", width=2):
    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    line.line.color.rgb = rgb(C[color])
    line.line.width = Pt(width)
    line.line.end_arrowhead = True
    return line


# 1 — Cover
s = prs.slides.add_slide(BLANK)
set_bg(s, "navy")
add_shape(s, 9.2, -0.5, 4.7, 8.5, "navy2", radius=True)
add_shape(s, 10.1, 0.65, 2.45, 2.45, "teal", radius=True)
add_text(s, "LS", 10.1, 0.98, 2.45, 1.0, size=44, color="white", bold=True, font="Georgia", align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
add_shape(s, 10.85, 3.55, 1.0, 0.08, "gold")
add_text(s, "SOUTENANCE DE STAGE", 0.9, 0.82, 6.5, 0.35, size=11, color="teal2", bold=True)
add_text(s, "LearnSphere", 0.9, 1.55, 7.9, 1.05, size=43, color="white", bold=True, font="Georgia")
add_text(s, "Apprendre à partir de ses propres cours", 0.93, 2.8, 7.8, 0.6, size=22, color="mint", font="Georgia")
add_text(s, "Application desktop Flutter · API FastAPI · IA et recherche documentaire", 0.93, 3.55, 7.6, 0.65, size=14, color="white")
add_shape(s, 0.93, 4.48, 0.8, 0.055, "gold")
add_text(s, "Présenté par  [Nom et prénom]", 0.93, 5.0, 6.8, 0.35, size=13, color="white", bold=True)
add_text(s, "[Établissement]  ·  [Organisme d’accueil]  ·  [Date de soutenance]", 0.93, 5.48, 7.2, 0.35, size=10.5, color="mint")
add_text(s, "PROJET EN COURS DE DÉVELOPPEMENT", 0.93, 6.72, 6.2, 0.25, size=8.5, color="teal2", bold=True)

# 2 — Agenda
s = new_slide("Ouverture", "Plan de la présentation", "Un parcours du besoin jusqu’au bilan du prototype.")
agenda = [
    ("01", "Contexte & problématique", "Pourquoi LearnSphere ?"),
    ("02", "Étude de l’existant", "Où se situe la proposition ?"),
    ("03", "Conception", "Architecture, données et technologies"),
    ("04", "Réalisation", "Parcours, IA et interface Flutter"),
    ("05", "Bilan & perspectives", "Résultats, limites et suite"),
]
for i, (n, title, desc) in enumerate(agenda):
    y = 2.28 + i * 0.82
    add_shape(s, 0.9, y, 0.64, 0.55, "teal" if i < 4 else "gold", radius=True)
    add_text(s, n, 0.9, y + 0.12, 0.64, 0.24, size=14, color="white", bold=True, align=PP_ALIGN.CENTER)
    add_text(s, title, 1.82, y + 0.02, 4.7, 0.31, size=17, color="navy", bold=True)
    add_text(s, desc, 6.3, y + 0.04, 5.2, 0.3, size=12, color="muted")

# 3 — Context
s = new_slide("01 · Contexte", "Des cours riches, mais dispersés", "Le défi n’est pas seulement d’accéder au contenu : il faut le transformer en apprentissage actif.")
card(s, 0.85, 2.35, 3.7, 2.45, "Ressources multiples", "PDF de cours, notes, exercices, documents et références sont souvent répartis entre plusieurs espaces.", "teal")
card(s, 4.82, 2.35, 3.7, 2.45, "Révision chronophage", "Extraire les notions importantes et fabriquer des quiz ou fiches de révision demande du temps.", "gold")
card(s, 8.79, 2.35, 3.7, 2.45, "Suivi fragmenté", "L’étudiant peut manquer de repères pour savoir quels sujets revoir et où en est sa maîtrise.", "coral")
add_shape(s, 0.85, 5.25, 11.65, 0.92, "navy", radius=True)
add_text(s, "Enjeu", 1.12, 5.47, 1.15, 0.26, size=11, color="teal2", bold=True)
add_text(s, "Réunir organisation, compréhension et révision dans une expérience cohérente.", 2.35, 5.4, 9.5, 0.42, size=17, color="white", bold=True)

# 4 — Problem statement
s = new_slide("01 · Problématique", "Transformer les supports en révisions utiles", "Le besoin central identifié pour le projet.")
add_text(s, "Comment aider un étudiant à organiser ses cours et à réviser à partir de ses propres documents, sans multiplier les outils ni perdre le contexte pédagogique ?", 1.0, 2.35, 11.1, 1.5, size=27, color="navy", bold=True, font="Georgia", align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
add_shape(s, 3.3, 4.3, 6.7, 0.05, "gold")
for i, txt in enumerate(["Structurer les ressources", "Retrouver les notions pertinentes", "Soutenir la mémorisation", "Suivre la progression"]):
    x = 0.95 + i * 3.1
    label(s, txt, x, 5.0, 2.8, fill="mint" if i % 2 == 0 else "pale_blue", fg="teal" if i % 2 == 0 else "blue")

# 5 — Existing solutions study
s = new_slide("01 · Étude de l’existant", "Des outils utiles, mais souvent séparés", "Comparaison par familles d’outils — à compléter si une étude terrain a été menée.")
xs = [0.85, 3.95, 7.05, 10.15]
headers = [("Famille", "Exemples d’usage"), ("Atout", "Ce que l’outil facilite"), ("Limite constatée", "Risque de fragmentation"), ("Positionnement", "Réponse LearnSphere")]
for i, (h, sub) in enumerate(headers):
    add_shape(s, xs[i], 2.25, 2.35, 0.72, "navy" if i < 3 else "teal", radius=True)
    add_text(s, h, xs[i] + 0.12, 2.34, 2.1, 0.24, size=12, color="white", bold=True, align=PP_ALIGN.CENTER)
    add_text(s, sub, xs[i] + 0.12, 2.62, 2.1, 0.18, size=8.2, color="mint", align=PP_ALIGN.CENTER)
rows = [
    ("Plateformes de cours", "Centraliser des ressources", "Révision active parfois secondaire", "Structurer les matières + outils de révision"),
    ("Stockage cloud", "Partager et retrouver des fichiers", "Peu d’analyse pédagogique intégrée", "Traiter le PDF dans le parcours étudiant"),
    ("IA généraliste", "Dialoguer et expliquer", "Réponses pas toujours liées au cours personnel", "Ancrer les réponses dans les documents indexés"),
]
for r, row in enumerate(rows):
    y = 3.18 + r * 0.95
    for c, txt in enumerate(row):
        add_shape(s, xs[c], y, 2.35, 0.78, "white", radius=True, line="line")
        add_text(s, txt, xs[c] + 0.13, y + 0.12, 2.08, 0.52, size=10.1, color="ink" if c < 3 else "teal-dark", bold=c == 3, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
add_text(s, "Synthèse", 0.9, 6.2, 1.2, 0.25, size=10, color="gold", bold=True)
add_text(s, "LearnSphere vise l’intégration : ressources personnelles, assistant IA et révision dans un même environnement.", 2.0, 6.1, 10.3, 0.45, size=12, color="navy", bold=True)

# 6 — Objectives
s = new_slide("02 · Objectifs", "Une plateforme d’apprentissage intégrée", "Le périmètre couvre le parcours académique et un volet complémentaire d’insertion professionnelle.")
objectives = [
    ("Organiser", "Matières, topics et documents personnels", "teal"),
    ("Comprendre", "Questions à l’IA et conversations contextualisées", "blue"),
    ("Réviser", "Quiz, explications, flashcards et progression", "gold"),
    ("Se préparer", "Analyse de CV et questions d’entretien", "coral"),
]
for i, (title, body, accent) in enumerate(objectives):
    x = 0.9 + (i % 2) * 5.9
    y = 2.35 + (i // 2) * 1.65
    card(s, x, y, 5.45, 1.28, title, body, accent, title_size=17, body_size=11)
add_text(s, "Périmètre présenté", 0.9, 5.95, 2.1, 0.28, size=11, color="teal", bold=True)
add_text(s, "Application Flutter desktop connectée à une API FastAPI, avec stockage relationnel, stockage vectoriel et services IA.", 3.0, 5.9, 9.0, 0.55, size=13, color="ink")

# 7 — User flow
s = new_slide("02 · Parcours", "Un parcours construit autour des matières", "L’étudiant conserve un fil entre ses ressources et ses activités de révision.")
steps = [("01", "Créer une matière"), ("02", "Importer un PDF"), ("03", "Extraire & indexer"), ("04", "Questionner / générer"), ("05", "Réviser & progresser")]
for i, (num, txt) in enumerate(steps):
    x = 0.72 + i * 2.52
    add_shape(s, x, 3.0, 1.95, 1.22, "navy" if i < 2 else "teal", radius=True)
    add_text(s, num, x + 0.12, 3.16, 0.5, 0.22, size=10, color="gold", bold=True)
    add_text(s, txt, x + 0.12, 3.52, 1.7, 0.48, size=13, color="white", bold=True, valign=MSO_ANCHOR.MIDDLE)
    if i < len(steps) - 1:
        connector(s, x + 1.98, 3.61, x + 2.42, 3.61, "gold", 1.5)
add_shape(s, 1.05, 5.05, 11.2, 0.82, "pale_mint", radius=True)
add_text(s, "Boucle de révision", 1.32, 5.28, 1.8, 0.24, size=11, color="teal", bold=True)
add_text(s, "Quiz → score et explication → mise à jour du niveau de maîtrise du topic", 3.15, 5.22, 8.6, 0.35, size=14, color="navy", bold=True)

# 8 — Architecture
s = new_slide("03 · Conception", "Architecture client–serveur", "Chaque couche porte une responsabilité précise.")
add_shape(s, 0.85, 2.25, 3.05, 3.45, "navy", radius=True)
add_text(s, "CLIENT", 1.12, 2.55, 2.5, 0.25, size=10, color="teal2", bold=True, align=PP_ALIGN.CENTER)
add_text(s, "Flutter / Dart", 1.1, 3.08, 2.55, 0.43, size=20, color="white", bold=True, align=PP_ALIGN.CENTER)
add_text(s, "Écrans · modèles\nservices HTTP\njeton d’accès", 1.16, 3.8, 2.45, 1.15, size=13, color="mint", align=PP_ALIGN.CENTER)
add_shape(s, 5.15, 2.25, 3.05, 3.45, "teal", radius=True)
add_text(s, "API", 5.42, 2.55, 2.5, 0.25, size=10, color="mint", bold=True, align=PP_ALIGN.CENTER)
add_text(s, "FastAPI", 5.4, 3.08, 2.55, 0.43, size=20, color="white", bold=True, align=PP_ALIGN.CENTER)
add_text(s, "Routes · validation\nservices métier\nauthentification", 5.46, 3.8, 2.45, 1.15, size=13, color="white", align=PP_ALIGN.CENTER)
add_shape(s, 9.45, 2.25, 3.05, 3.45, "pale_blue", radius=True, line="line")
add_text(s, "DONNÉES & IA", 9.72, 2.55, 2.5, 0.25, size=10, color="blue", bold=True, align=PP_ALIGN.CENTER)
add_text(s, "Services", 9.7, 3.08, 2.55, 0.43, size=20, color="navy", bold=True, align=PP_ALIGN.CENTER)
add_text(s, "PostgreSQL\nChromaDB · fichiers\nGroq · PyMuPDF", 9.76, 3.8, 2.45, 1.15, size=13, color="ink", align=PP_ALIGN.CENTER)
connector(s, 3.98, 3.9, 5.02, 3.9, "gold", 2.2)
connector(s, 8.28, 3.9, 9.32, 3.9, "gold", 2.2)
add_text(s, "HTTP / JSON / multipart", 3.8, 4.23, 1.3, 0.35, size=8, color="muted", align=PP_ALIGN.CENTER)

# 9 — Tech stack
s = new_slide("03 · Choix techniques", "Une stack adaptée au prototype", "Technologies relevées dans les fichiers de configuration et les modules du projet.")
techs = [
    ("Flutter", "Interface desktop", "Dart", "blue"),
    ("FastAPI", "API REST", "Python", "teal"),
    ("SQLAlchemy", "ORM", "Accès SQL", "gold"),
    ("PostgreSQL", "Données métier", "UUID / relations", "coral"),
    ("ChromaDB", "Recherche vectorielle", "Index persistant", "teal"),
    ("PyMuPDF", "Extraction PDF", "Texte des pages", "blue"),
    ("Groq", "Génération IA", "Réponses / JSON", "gold"),
    ("HTTP + JWT", "Connexion client", "Bearer token", "coral"),
]
for i, (name, role, detail, accent) in enumerate(techs):
    x = 0.83 + (i % 4) * 3.12
    y = 2.3 + (i // 4) * 1.72
    card(s, x, y, 2.78, 1.35, name, f"{role}\n{detail}", accent, body_size=10)
add_text(s, "Configuration", 0.9, 6.0, 1.45, 0.25, size=10, color="teal", bold=True)
add_text(s, "DATABASE_URL et paramètres de service sont configurés côté backend ; les secrets de production doivent rester hors du code source.", 2.45, 5.92, 9.8, 0.5, size=11.2, color="muted")

# 10 — Document pipeline
s = new_slide("04 · Réalisation", "Du PDF au contexte exploitable par l’IA", "Pipeline documentaire utilisé pour les questions, résumés et générations pédagogiques.")
flow = [
    ("PDF", "Fichier", "navy"),
    ("Texte", "PyMuPDF", "blue"),
    ("Chunks", "Découpage", "teal"),
    ("Index", "ChromaDB", "gold"),
    ("Contexte", "Recherche", "coral"),
    ("Réponse", "Groq", "navy"),
]
for i, (title, sub, accent) in enumerate(flow):
    x = 0.62 + i * 2.12
    add_shape(s, x, 2.9, 1.58, 1.18, accent, radius=True)
    add_text(s, title, x + 0.08, 3.12, 1.42, 0.28, size=14, color="white", bold=True, align=PP_ALIGN.CENTER)
    add_text(s, sub, x + 0.08, 3.52, 1.42, 0.2, size=9, color="white", align=PP_ALIGN.CENTER)
    if i < len(flow) - 1:
        connector(s, x + 1.62, 3.48, x + 2.02, 3.48, "gold", 1.6)
add_shape(s, 1.0, 4.85, 11.3, 0.98, "white", radius=True, line="line")
add_text(s, "Principe RAG", 1.27, 5.1, 1.6, 0.24, size=11, color="teal", bold=True)
add_text(s, "La réponse est construite après récupération de passages pertinents dans les ressources de la matière.", 3.0, 5.04, 8.9, 0.4, size=13, color="navy", bold=True)
add_text(s, "Qualité attendue : texte PDF exploitable · chunks cohérents · contexte pertinent · réponse à vérifier", 1.1, 6.2, 11.1, 0.32, size=10.5, color="muted", align=PP_ALIGN.CENTER)

# 11 — Study tools
s = new_slide("04 · Réalisation", "Trois mécanismes pour réviser", "Le contenu généré rejoint les objets métier et les parcours de l’étudiant.")
card(s, 0.85, 2.45, 3.7, 2.65, "Quiz", "QCM générés depuis une matière ou un topic.\n\nRéponses, score final et explications.", "teal", body_size=12)
card(s, 4.82, 2.45, 3.7, 2.65, "Flashcards", "Questions et réponses générées depuis un document.\n\nPrévisualisation puis sauvegarde choisie.", "gold", body_size=12)
card(s, 8.79, 2.45, 3.7, 2.65, "Progression", "Maîtrise et nombre de révisions par topic.\n\nMise à jour à la fin du quiz lié.", "blue", body_size=12)
add_shape(s, 1.15, 5.7, 11.0, 0.55, "pale_mint", radius=True)
add_text(s, "Objectif pédagogique : passer de la lecture passive à la récupération active de l’information.", 1.35, 5.85, 10.6, 0.22, size=12, color="teal-dark", bold=True, align=PP_ALIGN.CENTER)

# 12 — Conversations and careers
s = new_slide("04 · Réalisation", "Conversations et accompagnement carrière", "Deux parcours complémentaires au cœur de l’application.")
add_shape(s, 0.9, 2.35, 5.55, 3.55, "navy", radius=True)
add_text(s, "ASSISTANT D’ÉTUDE", 1.25, 2.72, 4.8, 0.25, size=10, color="teal2", bold=True)
add_text(s, "Une conversation\nqui garde le contexte", 1.25, 3.15, 4.6, 0.9, size=23, color="white", bold=True, font="Georgia")
add_text(s, "• conversations filtrées par matière\n• historique des messages\n• recherche documentaire liée au chat", 1.28, 4.35, 4.55, 1.0, size=12, color="mint")
add_shape(s, 6.85, 2.35, 5.55, 3.55, "pale_gold", radius=True)
add_text(s, "CV & ENTRETIENS", 7.2, 2.72, 4.8, 0.25, size=10, color="coral", bold=True)
add_text(s, "Du profil aux\nquestions ciblées", 7.2, 3.15, 4.6, 0.9, size=23, color="navy", bold=True, font="Georgia")
add_text(s, "• téléversement PDF\n• synthèse, compétences et recommandations\n• questions selon le poste visé", 7.23, 4.35, 4.6, 1.0, size=12, color="ink")

# 13 — Data and module organization
s = new_slide("03 · Conception", "Un modèle centré sur l’étudiant", "Les ressources pédagogiques sont structurées par matière et reliées aux activités.")
entities = [
    ("Utilisateur", "compte"), ("Matière", "organisation"), ("Document", "source PDF"),
    ("Topic", "notion"), ("Quiz", "évaluation"), ("Progression", "maîtrise"),
]
coords = [(0.95,2.4),(4.25,2.4),(7.55,2.4),(0.95,4.35),(4.25,4.35),(7.55,4.35)]
for i, ((title, sub), (x,y)) in enumerate(zip(entities, coords)):
    accent = ["teal","navy","gold","blue","coral","teal"][i]
    add_shape(s, x, y, 2.5, 1.08, "white", radius=True, line="line")
    add_shape(s, x, y, 0.07, 1.08, accent, radius=True)
    add_text(s, title, x+0.2, y+0.2, 2.1, 0.28, size=15, color="navy", bold=True)
    add_text(s, sub, x+0.2, y+0.62, 2.1, 0.2, size=9, color="muted")
connector(s, 3.55, 2.95, 4.1, 2.95, "teal2", 1.2)
connector(s, 6.85, 2.95, 7.4, 2.95, "teal2", 1.2)
connector(s, 5.5, 3.55, 5.5, 4.15, "gold", 1.2)
connector(s, 3.55, 4.9, 4.1, 4.9, "teal2", 1.2)
connector(s, 6.85, 4.9, 7.4, 4.9, "teal2", 1.2)
add_text(s, "Autres domaines : conversations/messages, flashcards, CV et utilisateurs.", 1.0, 6.1, 11.3, 0.3, size=11, color="muted", align=PP_ALIGN.CENTER)

# 14 — Demo / app screens
s = new_slide("04 · Réalisation", "L’application côté étudiant", "Parcours d’interface reliés aux fonctionnalités du backend.")
steps = [
    ("01", "Se connecter", "JWT / profil"),
    ("02", "Choisir une matière", "sujets / conversations"),
    ("03", "Ouvrir un PDF", "lecteur intégré"),
    ("04", "Réviser", "quiz / cartes"),
]
for i, (num, title, body) in enumerate(steps):
    x = 0.9 + i * 3.1
    add_shape(s, x, 2.48, 2.72, 2.55, "white", radius=True, line="line")
    add_shape(s, x+0.2, 2.7, 0.52, 0.45, "teal" if i%2==0 else "navy", radius=True)
    add_text(s, num, x+0.2, 2.82, 0.52, 0.18, size=10, color="white", bold=True, align=PP_ALIGN.CENTER)
    add_text(s, title, x+0.2, 3.42, 2.32, 0.45, size=16, color="navy", bold=True)
    add_text(s, body, x+0.2, 4.1, 2.32, 0.4, size=11, color="muted")
add_text(s, "Insérer ici, si disponibles, 2 à 3 captures réelles de l’application : accueil, document, quiz.", 1.1, 5.65, 11.0, 0.6, size=12, color="teal-dark", bold=True, align=PP_ALIGN.CENTER)

# 15 — Security and verification
s = new_slide("05 · Qualité", "Sécurité et validation du prototype", "La confiance dépend autant du contrôle des accès que de la qualité des contenus produits.")
card(s, 0.9, 2.35, 5.45, 2.85, "Sécurité à consolider", "JWT et mots de passe hachés sont intégrés.\n\nÀ renforcer avant production : gestion des secrets, CORS, contrôles de propriété uniformes et politique de conservation des fichiers.", "coral", body_size=11)
card(s, 6.8, 2.35, 5.45, 2.85, "Vérifications réalisées", "Analyse statique Flutter sur les fichiers modifiés.\n\nCompilation syntaxique Python ciblée et essais manuels du parcours Windows pendant le développement.", "teal", body_size=11)
add_shape(s, 1.0, 5.65, 11.25, 0.68, "pale_gold", radius=True)
add_text(s, "Pas de métriques de précision IA ou de satisfaction déclarées sans protocole de mesure.", 1.3, 5.86, 10.65, 0.22, size=12, color="navy", bold=True, align=PP_ALIGN.CENTER)

# 16 — Conclusion
s = prs.slides.add_slide(BLANK)
set_bg(s, "navy")
add_text(s, "BILAN", 0.9, 0.8, 4.0, 0.3, size=10, color="teal2", bold=True)
add_text(s, "LearnSphere rapproche\nles cours et la révision.", 0.9, 1.55, 8.7, 1.55, size=34, color="white", bold=True, font="Georgia")
add_shape(s, 0.92, 3.55, 0.8, 0.055, "gold")
add_text(s, "Une base fonctionnelle intégrée, conçue pour évoluer grâce aux retours étudiants, aux tests et au renforcement de la sécurité.", 0.92, 4.0, 7.7, 0.9, size=17, color="mint")
add_shape(s, 9.75, 1.6, 2.25, 2.25, "teal", radius=True)
add_text(s, "LS", 9.75, 2.12, 2.25, 0.9, size=42, color="white", bold=True, font="Georgia", align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
add_text(s, "Merci de votre attention", 0.95, 6.15, 6.3, 0.48, size=22, color="white", bold=True, font="Georgia")
add_text(s, "Questions ?", 9.2, 6.25, 2.8, 0.3, size=14, color="teal2", bold=True, align=PP_ALIGN.RIGHT)
add_text(s, "[Nom] · [Établissement] · [Date]", 0.95, 6.75, 6.8, 0.25, size=9, color="mint")

# Metadata and file
prs.core_properties.title = "LearnSphere — Présentation de soutenance"
prs.core_properties.subject = "Présentation Canva-friendly du projet de stage"
prs.core_properties.author = "[Nom et prénom]"
prs.core_properties.keywords = "LearnSphere, Flutter, FastAPI, IA, soutenance"
prs.save(OUT)
print(f"Created {OUT} with {len(prs.slides)} slides")
