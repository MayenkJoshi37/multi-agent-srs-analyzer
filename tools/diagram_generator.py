import os
from graphviz import Digraph
os.environ["PATH"] += os.pathsep + r"D:/Apps/Graphviz/bin"


# -------------------- SETUP --------------------
def _ensure_output_dir():
    os.makedirs("outputs/diagrams", exist_ok=True)


# -------------------- ARCHITECTURE DIAGRAM --------------------
def generate_architecture_diagram(decision_output):
    arch = decision_output.get("architecture", {})

    frontend = arch.get("frontend_framework", "Frontend")
    backend = arch.get("backend_framework", "Backend")
    database = arch.get("database", "Database")
    cache = arch.get("cache", "Cache")

    dot = Digraph(format="png")

    # Global graph settings
    dot.attr(rankdir="TB", bgcolor="white")
    dot.attr('node',
             shape='box',
             style='rounded,filled',
             fontname="Helvetica",
             fontsize="11")

    # -------------------- USER LAYER --------------------
    with dot.subgraph(name="cluster_user") as c:
        c.attr(label="User Layer", color="#e5e7eb", style="rounded")
        c.node("User", "User", fillcolor="#f3f4f6")

    # -------------------- APPLICATION LAYER --------------------
    with dot.subgraph(name="cluster_app") as c:
        c.attr(label="Application Layer", color="#a7f3d0", style="rounded")
        c.node("Frontend", f"Frontend\n({frontend})", fillcolor="#d1fae5")
        c.node("Backend", f"Backend\n({backend})", fillcolor="#bbf7d0")

    # -------------------- AI AGENTS LAYER --------------------
    with dot.subgraph(name="cluster_ai") as c:
        c.attr(label="AI Processing Layer", color="#bfdbfe", style="rounded")
        c.node("Extractor", "Extractor Agent", fillcolor="#dbeafe")
        c.node("Summarizer", "Summarizer Agent", fillcolor="#dbeafe")
        c.node("Decision", "Decision Agent", fillcolor="#dbeafe")
        c.node("Docs", "Documentation Agent", fillcolor="#dbeafe")

    # -------------------- DATA LAYER --------------------
    with dot.subgraph(name="cluster_data") as c:
        c.attr(label="Data Layer", color="#fecaca", style="rounded")
        c.node("DB", f"Database\n({database})", fillcolor="#fee2e2")
        c.node("Cache", f"Cache\n({cache})", fillcolor="#fef3c7")

    # -------------------- EDGES --------------------

    # User flow
    dot.edge("User", "Frontend")
    dot.edge("Frontend", "Backend")

    # AI pipeline
    dot.edge("Backend", "Extractor")
    dot.edge("Extractor", "Summarizer")
    dot.edge("Summarizer", "Decision")
    dot.edge("Decision", "Docs")

    # Data connections
    dot.edge("Backend", "DB")
    dot.edge("Backend", "Cache")

    # -------------------- OUTPUT --------------------
    _ensure_output_dir()
    path = "outputs/diagrams/architecture"
    dot.render(path, cleanup=True)

    return path + ".png"