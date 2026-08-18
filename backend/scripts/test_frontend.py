import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_frontend_serving():
    print("Verificando servidor de Frontend...")
    res = client.get("/")
    assert res.status_code == 200, f"Error al servir index.html: {res.status_code}"
    assert "Minera Los Caballos" in res.text, "El HTML no contiene el título esperado"
    print("  [OK] index.html servido correctamente en '/'")

    res_js = client.get("/static/app.js")
    assert res_js.status_code == 200, f"Error al servir app.js: {res_js.status_code}"
    print("  [OK] /static/app.js servido correctamente")

    res_css = client.get("/static/styles.css")
    assert res_css.status_code == 200, f"Error al servir styles.css: {res_css.status_code}"
    print("  [OK] /static/styles.css servido correctamente")
    print("TODAS LAS RUTAS DEL FRONTEND FUNCIONAN AL 100%")

if __name__ == "__main__":
    test_frontend_serving()
