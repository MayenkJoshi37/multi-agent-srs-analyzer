import os
from graphviz import Digraph
os.environ["PATH"] += os.pathsep + r"D:/Apps/Graphviz/bin"


def _ensure_output_dir():
    os.makedirs("outputs/diagrams", exist_ok=True)


def generate_architecture_diagram(decision_output):
    arch = decision_output.get("architecture", {})

    frontend = arch.get("frontend_framework", "Frontend")
    backend = arch.get("backend_framework", "Backend")
    database = arch.get("database", "Database")
    cache = arch.get("cache", "Cache")
    cloud = arch.get("cloud_provider", "Cloud")
    deployment = arch.get("deployment", "Deployment")

    dot = Digraph(format="png")

    dot.attr(rankdir="TB")
    dot.attr('node',
             shape='box',
             style='rounded,filled',
             fontname="Helvetica")

    # -------- USER --------
    dot.node("User", "User", fillcolor="#eeeeee")

    # -------- APP --------
    dot.node("Frontend", f"Frontend\n({frontend})", fillcolor="#d1fae5")
    dot.node("Backend", f"Backend\n({backend})", fillcolor="#bbf7d0")

    # -------- DATA --------
    dot.node("DB", f"Database\n({database})", fillcolor="#fee2e2")
    dot.node("Cache", f"Cache\n({cache})", fillcolor="#fef3c7")

    # -------- INFRA --------
    dot.node("Cloud", f"Cloud\n({cloud})", fillcolor="#e0f2fe")
    dot.node("Deploy", f"Deployment\n({deployment})", fillcolor="#e0f2fe")

    # -------- EDGES --------
    dot.edge("User", "Frontend")
    dot.edge("Frontend", "Backend")

    dot.edge("Backend", "DB")
    dot.edge("Backend", "Cache")

    dot.edge("Backend", "Cloud")
    dot.edge("Cloud", "Deploy")

    # -------- OUTPUT --------
    os.makedirs("outputs/diagrams", exist_ok=True)
    path = "outputs/diagrams/architecture"
    dot.render(path, cleanup=True)

    return path + ".png"