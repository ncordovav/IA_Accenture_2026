from presupuesto.presupuesto_alcance_1 import funcionalidades, informe

sin_contenedor = [f for f in funcionalidades if f["id"] != "RF-05"]
informe(sin_contenedor)
