"""
sync_dashboard_data.py

Copia os JSONs gerados pelo pipeline para dentro de dashboard/, de onde o
index.html e dispositivo.html os buscam via fetch().

Uso (rodar da pasta lora-meshtastic-alertas/):
    python src/sync_dashboard_data.py data/examples/payloads_urnn_demo.json data/examples/entrega_mesh_demo.json
"""

import json
import shutil
import sys
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DASHBOARD_DIR = os.path.join(BASE_DIR, "dashboard")


def sync_one(src_path: str, dest_name: str, label: str):
    with open(src_path, "r", encoding="utf-8") as f:
        content = json.load(f)
    if not content:
        print(f"AVISO: {src_path} está vazio — {dest_name} não foi atualizado.")
        return
    dest_path = os.path.join(DASHBOARD_DIR, dest_name)
    shutil.copyfile(src_path, dest_path)
    print(f"{dest_name} atualizado com {len(content)} {label}.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python src/sync_dashboard_data.py <payloads.json> [entrega.json]")
        sys.exit(1)

    sync_one(sys.argv[1], "data.json", "payloads")
    if len(sys.argv) >= 3:
        sync_one(sys.argv[2], "entrega.json", "relatórios de entrega")

    print("Abra o dashboard via um servidor local, ex.:")
    print(f"  cd {BASE_DIR}")
    print("  python -m http.server 8000")
    print("  depois acesse: http://localhost:8000/dashboard/")
