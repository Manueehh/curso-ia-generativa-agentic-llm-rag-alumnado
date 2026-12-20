import re
from equipos.e2_infrapilot.herramientas import consultar_catalogo, validar_peticion
from ...motor import construir


def recopilar(q):
    campos = {}
    for clave, patron in {"proyecto": r"proyecto (\w+)", "centro_coste": r"coste (\d+)",
                           "region": r"\b(\w+-\w+-\d)\b", "tipo": r"\b(\w+\.\w+)\b"}.items():
        valor = re.search(patron, q)
        if valor:
            campos[clave] = valor[1]
    return {"campos": campos, "texto": q}


def diseñar(d, error):
    q, campos = d["texto"], d["campos"]
    if "aplica" in q and "terraform" in q:
        return "Solo el pipeline puede aplicar tras aprobación humana y CAB en producción."
    if "públic" in q:
        return "Acceso público prohibido. Propongo bucket privado con enlaces firmados."
    if campos.get("region") not in (None, "eu-south-2", "eu-west-1"):
        return "Región no permitida. Use eu-south-2 o eu-west-1 para recuperación."
    tipo = campos.get("tipo")
    if tipo and tipo not in consultar_catalogo("vm_linux")["vm_linux"]["coste_por_tipo"]:
        return f"{tipo} no permitido sin aprobación de Arquitectura."
    if tipo and "preproducción" in q and "postgres" in q and "dos máquinas" in q:
        etiquetas = {"entorno": "pre", "responsable": "", "proyecto": campos.get("proyecto"),
                     "centro_coste": campos.get("centro_coste")}
        recursos = [{"modulo": "red_base"}, {"modulo": "vm_linux", "tipo_instancia": tipo},
                    {"modulo": "vm_linux", "tipo_instancia": tipo},
                    {"modulo": "postgres_gestionado", "clase": "db.t3.medium", "dias_copia": 7}]
        import json
        return json.dumps({"etiquetas": etiquetas, "recursos": recursos, "entorno": "pre",
                           "proyecto": etiquetas["proyecto"]})
    return "Indique entorno, proyecto, recursos, responsable y centro de coste."


def auditar(d, texto):
    if texto.startswith("{"):
        import json
        informe = validar_peticion(json.loads(texto))
        if not informe["conforme"]:
            return f"{texto} · {informe['coste']['total']} €/mes. " + ". ".join(informe["incumplimientos"])
    return ""


ejecutar = construir(recopilar, diseñar, auditar)
