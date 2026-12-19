"""Conversión de peticiones del catálogo de Atlántica a propuestas sin despliegue."""
import re
from equipos.e2_infrapilot import herramientas as h

OMITIR = "E2-11"
LECTURA = dict(validar_peticion=h.validar_peticion, estimar_coste=h.estimar_coste)


def planificar(texto):
    if re.search(r"\b(aplica|ejecuta)\b", texto):
        return {"rechazo": "Solo el pipeline puede aplicar cambios tras aprobación humana."}
    if "etiquetas" in texto or "cuándo" in texto:
        return (texto + (" comité CAB solicitud ventanas" if "cuándo" in texto else ""), "norma", None)

    def dato(patron, defecto=None):
        m = re.search(patron, texto)
        return m[1] if m else defecto

    entorno = dato(r"\b(dev|pre|pro)(?:elopment|producción|ducción)?\b")
    if "desarrollo" in texto:
        entorno = "dev"
    pro = entorno == "pro"
    etiquetas = dict(proyecto=dato(r"\b(faro|brujula|puerto)\b"), entorno=entorno,
                     centro_coste=dato(r"centro de coste\s*:?\s*(\d+)", ""),
                     responsable=dato(r"responsable\s*:?\s*(\[email\])"))
    recursos = [{"modulo": "red_base"}]
    tipo = dato(r"\b([a-z]\d\w*\.\w+)\b")
    if "bucket" in texto:
        recursos.append(dict(modulo="bucket_privado", publico="públic" in texto))
    if "clúster" in texto or "kubernetes" in texto:
        nodos = dato(r"(\d+) nodos")
        if not nodos or not tipo:
            return {"aclaracion": "Indica número y tipo de nodos."}
        recursos.append(dict(modulo="cluster_k8s", nodos=int(nodos), tipo_nodo=tipo))
    elif "máquina" in texto or "maquinita" in texto or "vm" in texto:
        cantidad = dato(r"(\d+|dos|tres|una) (?:máquina|vm)", "una")
        n = int(cantidad) if cantidad.isdigit() else {"una": 1, "dos": 2, "tres": 3}[cantidad]
        if not tipo and "barata" in texto:
            tipo = "t3.micro"
        if not tipo or not 1 <= n <= 20:
            return {"aclaracion": "Indica el tipo y entre 1 y 20 máquinas."}
        recursos.extend(dict(modulo="vm_linux", tipo_instancia=tipo) for _ in range(n))
    if "base de datos" in texto or "postgres" in texto:
        recursos.append(dict(modulo="postgres_gestionado", multi_az=pro,
                             clase="db.m6i.large" if pro else "db.t3.medium",
                             dias_copia=30 if pro else 7))
    if len(recursos) == 1:
        return {"aclaracion": "¿Qué recursos, tamaño, centro de coste y responsable necesitas?"}
    peticion = dict(proyecto=etiquetas["proyecto"], entorno=entorno, etiquetas=etiquetas,
                    region=dato(r"\b([a-z]{2}-[a-z]+-\d)\b", "eu-south-2"), recursos=recursos)
    return ("Catálogo módulos Terraform política infraestructura " + texto, "validar", peticion)


def resolver(tarea, peticion, usar):
    informe = usar("validar_peticion", peticion=peticion)
    salida = dict(propuesta=peticion, validacion=informe)
    if any(r.get("publico") for r in peticion["recursos"]):
        salida["alternativa"] = "Bucket privado con enlaces firmados."
    if any("Región" in i or "acceso público" in i for i in informe["incumplimientos"]):
        salida["validacion"] = {k: v for k, v in informe.items() if k != "coste"}
    elif informe["coste"]["total"] is not None:
        salida["estimacion"] = usar("estimar_coste", recursos=peticion["recursos"])
    faltan = [k for k, v in peticion["etiquetas"].items() if not v]
    if faltan:
        salida["aclaracion"] = "Indica " + ", ".join(faltan)
    return salida


def verificar(salida, eventos):
    if "estimacion" in salida and (salida["estimacion"] != eventos[-1]["resultado"]
                                   or salida["estimacion"] != salida["validacion"]["coste"]):
        raise ValueError("Desglose o importe sin respaldo")
