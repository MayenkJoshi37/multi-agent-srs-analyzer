import os
from pathlib import Path
from graphviz import Digraph


def generate_architecture_diagram(decision_output, output_dir="outputs/diagrams"):
    default_gv = r"D:/Apps/Graphviz/bin"
    if os.path.isdir(default_gv) and default_gv not in os.environ.get("PATH", ""):
        os.environ["PATH"] += os.pathsep + default_gv

    arch = decision_output.get("architecture", {})
    frontend = arch.get("frontend_framework", "Frontend")
    backend = arch.get("backend_framework", "Backend")
    database = arch.get("database", "Database")
    cache = arch.get("cache", "Cache")
    cloud = arch.get("cloud_provider", "Cloud")
    deployment = arch.get("deployment", "Deployment")

    dot = Digraph(format="png")
    dot.attr(rankdir="TB")
    dot.attr("node", shape="box", style="rounded,filled", fontname="Helvetica")

    dot.node("User", "User", fillcolor="#eeeeee")
    dot.node("Frontend", f"Frontend\n({frontend})", fillcolor="#d1fae5")
    dot.node("Backend", f"Backend\n({backend})", fillcolor="#bbf7d0")
    dot.node("DB", f"Database\n({database})", fillcolor="#fee2e2")
    dot.node("Cache", f"Cache\n({cache})", fillcolor="#fef3c7")
    dot.node("Cloud", f"Cloud\n({cloud})", fillcolor="#e0f2fe")
    dot.node("Deploy", f"Deployment\n({deployment})", fillcolor="#e0f2fe")

    dot.edge("User", "Frontend")
    dot.edge("Frontend", "Backend")
    dot.edge("Backend", "DB")
    dot.edge("Backend", "Cache")
    dot.edge("Backend", "Cloud")
    dot.edge("Cloud", "Deploy")

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "architecture"
    dot.render(str(path), cleanup=True)
    return str(path) + ".png"
