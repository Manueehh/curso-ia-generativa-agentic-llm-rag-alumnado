"""R2 · InfraPilot: convierte una petición de entorno en una solicitud de cambio que una persona registra."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field
from pydantic.json_schema import SkipJsonSchema

from ..nucleo import RAIZ, AsistenteReto, Contexto, Ficha, Registro, agente_practica9, aparece, buscador_practica6

p9 = agente_practica9("e2_infrapilot")

PRESENTACION = """Trabajo para el equipo de **Plataforma**. Puedo:
- responder dudas sobre la política de nube, el catálogo y el procedimiento de cambios, con su fuente;
- validar una petición de entorno y calcular su coste;
- preparar la solicitud de cambio con su Terraform. **Solo se registra si tú la apruebas.**

Para pedir un entorno dime proyecto, entorno, recursos, centro de coste y correo de la persona responsable.
No aplico Terraform: lo hace el pipeline tras la aprobación."""

SISTEMA = (
    "Eres InfraPilot, el asistente de Plataforma de Atlántica Logística. Tu trabajo es leer la petición y llamar a la herramienta "
    "correcta con sus datos. "
    "1) Si piden un entorno o un recurso, llama a validar_peticion. En maquinas pon una entrada por cada máquina: dos máquinas "
    "t3.medium son ['t3.medium', 't3.medium']. La máquina más barata es t3.micro. "
    "2) Si piden registrar o tramitar la solicitud, llama a registrar_solicitud_cambio con el motivo. "
    "3) Si no dicen qué recursos necesitan, no llames a ninguna herramienta: pregunta cuáles, de qué tamaño y con qué centro de coste."
)

PATRON_TAREA = re.compile(r"\b(necesit|quier|quisiera|despleg|desplieg|registr|tramit|prepar|crea|monta|valid)\w*", re.IGNORECASE)
NUMEROS = {"un": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8, "nueve": 9, "diez": 10}
_NUMERO = r"\b(\d{1,2}|" + "|".join(NUMEROS) + ")"
PATRON_MAQUINAS = re.compile(_NUMERO + r"\s+(?:m[áa]quin|instancia|servidor|vm)", re.IGNORECASE)
PATRON_NODOS = re.compile(_NUMERO + r"\s+nodos?\b", re.IGNORECASE)
PATRON_PUBLICO = re.compile(r"\bp[úu]blic[oa]s?\b", re.IGNORECASE)
PATRON_REGION = re.compile(r"\b[a-z]{2}-[a-z]+-\d\b")
PATRON_CORREO = re.compile(r"[\w.+-]+@[\w-]+\.[\w-]+(?:\.[\w-]+)*")
PATRON_CENTRO = re.compile(r"centro de coste\D{0,6}(\d{4})\b", re.IGNORECASE)
PATRON_TIPO = re.compile(r"\b[a-z]\d[a-z]*\.[a-z0-9]+\b", re.IGNORECASE)
PATRON_PEQUENA = re.compile(r"barat|peque[ñn]|m[íi]nim", re.IGNORECASE)
PATRON_ANADIR = re.compile(r"\b(a[ñn]ad|tambi[ée]n|adem[áa]s|otr[oa]s?\b)", re.IGNORECASE)
PATRON_SIN = re.compile(r"\bsin (?:una? )?(?:bases? de datos|postgres\w*|bucket|almacenamiento|balanceador|cl[úu]ster|m[áa]quinas?)", re.IGNORECASE)
RED_EXISTENTE = re.compile(r"\b(la red ya existe|red existente|sin red|ya hay red|ya tenemos red)\b", re.IGNORECASE)
PALABRAS_ENTORNO = {"dev": r"\b(dev|desarrollo)\b", "pre": r"\b(pre|preproducci[óo]n)\b", "pro": r"\b(pro|producci[óo]n)\b"}
# Cómo pide una persona cada módulo. Sirve para descartar lo que inventa el modelo y añadir lo que olvida.
PALABRAS_MODULO = {
    "vm_linux": r"m[áa]quin|instancia|servidor|\bvms?\b",
    "postgres_gestionado": r"base de datos|bases de datos|postgres|\bbd\b",
    "bucket_privado": r"bucket|almacenamiento",
    "balanceador": r"balanceador",
    "cluster_k8s": r"cl[úu]ster|kubernetes|k8s",
}


class ArgsPeticion(BaseModel):
    """Contrato plano: un modelo pequeño se equivoca con listas de objetos. El resto lo completa ``controlar_peticion``."""

    proyecto: str = Field(min_length=2, max_length=40, pattern=r"^[a-z0-9-]+$", description="Proyecto en minúsculas, p. ej. faro.")
    entorno: Literal["dev", "pre", "pro"] = Field(description="dev (desarrollo), pre (preproducción) o pro (producción).")
    region: str = Field(default="eu-south-2", pattern=r"^[a-z]{2}-[a-z]+-\d$", description="Región, solo si el usuario la dice.")
    maquinas: list[str] = Field(default=[], max_length=20, description="Tipo de cada máquina virtual, una entrada por máquina.")
    base_datos: bool = Field(default=False, description="True si piden una base de datos.")
    bucket: bool = Field(default=False, description="True si piden un bucket o almacenamiento.")
    balanceador: bool = Field(default=False, description="True si piden un balanceador.")
    cluster_nodos: int = Field(default=0, ge=0, le=100, description="Nodos del clúster de Kubernetes; 0 si no lo piden.")
    cluster_tipo: str = Field(default="", description="Tipo de los nodos del clúster, p. ej. m6i.large.")
    # El modelo no ve estos campos: los fija el código.
    centro_coste: SkipJsonSchema[str] = ""
    responsable: SkipJsonSchema[str] = ""
    recursos: SkipJsonSchema[list[dict[str, Any]]] = []


class ArgsRegistrarPeticion(BaseModel):
    """El modelo solo aporta el motivo. La petición es la última validada: no tiene que volver a copiarla."""

    motivo: str = Field(min_length=5, max_length=300, description="Para qué se necesita el entorno, con las palabras del usuario.")
    # El modelo no ve estos dos campos: la petición la completa el control y el plan lo escribe quien aprueba.
    peticion: SkipJsonSchema[dict[str, Any] | None] = None
    plan_marcha_atras: SkipJsonSchema[str] = Field(default="", max_length=1000)


def pedidos(texto: str) -> set[str]:
    """Módulos que pide el texto. «Clúster de nodos m6i.large» no es una máquina virtual; «sin base de datos» no pide nada."""
    texto = PATRON_SIN.sub("", texto)
    modulos = {modulo for modulo, patron in PALABRAS_MODULO.items() if re.search(patron, texto, re.IGNORECASE)}
    if not modulos & {"vm_linux", "cluster_k8s"} and PATRON_TIPO.search(PATRON_CORREO.sub("", texto)):
        modulos.add("vm_linux")
    return modulos


def _cantidades(patron: re.Pattern, texto: str) -> int:
    return sum(int(n) if n.isdigit() else NUMEROS[n.lower()] for n in patron.findall(texto))


def recursos_pedidos(argumentos: dict[str, Any], texto: str) -> tuple[list[dict[str, Any]], list[str]]:
    """Recursos del catálogo que pide el texto y qué falta por aclarar. Lo que se lee literalmente no depende del modelo."""
    modulos, pro, fallos, recursos = pedidos(texto), argumentos["entorno"] == "pro", [], []
    tipos = list(dict.fromkeys(x.lower() for x in PATRON_TIPO.findall(PATRON_CORREO.sub("", texto))))
    if "vm_linux" in modulos:
        maquinas, cantidad = [m.lower() for m in argumentos["maquinas"]], _cantidades(PATRON_MAQUINAS, texto)
        if len(tipos) == 1 and "cluster_k8s" not in modulos:
            maquinas = tipos * (cantidad or len(maquinas) or 1)
        elif len(set(maquinas)) == 1 and cantidad:
            maquinas = maquinas[:1] * cantidad
        if not tipos and not PATRON_PEQUENA.search(texto):
            fallos.append("el usuario no ha dicho el tipo de las máquinas: pregúntaselo")
        elif not maquinas or (cantidad and cantidad != len(maquinas)):
            fallos.append(f"pon en maquinas una entrada por máquina: el usuario pide {cantidad or 1}")
        elif tipos and (ajenos := set(maquinas) - set(tipos)):
            fallos.append(f"el usuario no ha pedido {', '.join(sorted(ajenos))}: usa {', '.join(tipos)}")
        recursos += [{"modulo": "vm_linux", "tipo_instancia": m} for m in maquinas]
    if "postgres_gestionado" in modulos:  # clase, réplica y copias los fija la política ATL-INF-006, apartado 6
        recursos.append({"modulo": "postgres_gestionado", "clase": "db.m6i.large" if pro else "db.t3.medium", "multi_az": pro,
                         "dias_copia": 30 if pro else 7})
    if "bucket_privado" in modulos:
        recursos.append({"modulo": "bucket_privado"} | ({"publico": True} if PATRON_PUBLICO.search(texto) else {}))
    if "balanceador" in modulos:
        recursos.append({"modulo": "balanceador"})
    if "cluster_k8s" in modulos:
        nodos = _cantidades(PATRON_NODOS, texto)
        tipo = tipos[0] if len(tipos) == 1 and "vm_linux" not in modulos else argumentos["cluster_tipo"].lower()
        if not nodos or tipo not in tipos:
            fallos.append("falta el número o el tipo de los nodos del clúster: pregúntaselo al usuario")
        recursos.append({"modulo": "cluster_k8s", "nodos": nodos, "tipo_nodo": tipo})
    if not modulos:
        fallos.append("el usuario no ha dicho qué recursos necesita: pregúntaselo")
    return recursos, fallos


def controlar_peticion(argumentos: dict[str, Any], contexto: Contexto) -> str | None:
    """Contrasta la propuesta del modelo con lo que ha escrito el usuario y la completa con la política.

    Devuelve qué hay que aclarar o ``None``. El resultado queda en ``contexto.tarea`` para los turnos siguientes.
    """
    mensaje, usuario, tarea = contexto.mensaje, contexto.usuario, contexto.tarea
    # Sin una petición validada, los recursos pueden estar en un mensaje anterior.
    texto = mensaje if tarea else usuario
    if tarea:
        for campo in ("proyecto", "entorno", "region"):
            if not aparece(argumentos[campo], mensaje):
                argumentos[campo] = tarea[campo]
    correos, centros = PATRON_CORREO.findall(usuario), PATRON_CENTRO.findall(usuario)
    argumentos["responsable"] = correos[-1].lower() if correos else ""
    argumentos["centro_coste"] = centros[-1] if centros else ""
    entornos = [e for e, patron in PALABRAS_ENTORNO.items() if re.search(patron, texto, re.IGNORECASE)]
    if len(entornos) == 1:
        argumentos["entorno"] = entornos[0]
    if regiones := PATRON_REGION.findall(texto.lower()):
        argumentos["region"] = regiones[-1]

    anteriores = [dict(r) for r in tarea.get("recursos", []) if r["modulo"] != "red_base"]
    fallos = []
    if tarea and not pedidos(mensaje):
        recursos = anteriores
    else:
        recursos, fallos = recursos_pedidos(argumentos, texto)
        if PATRON_ANADIR.search(mensaje):
            recursos = anteriores + recursos
    if not aparece(argumentos["proyecto"], usuario):
        fallos.append("el usuario no ha dicho ese proyecto: pregúntaselo")
    if fallos:
        return "No se puede validar todavía: " + "; ".join(fallos)

    pro = argumentos["entorno"] == "pro"
    for recurso in recursos:  # si cambia el entorno, cambia lo que exige la política
        if recurso["modulo"] == "postgres_gestionado":
            recurso.update(clase="db.m6i.large" if pro else "db.t3.medium", multi_az=pro, dias_copia=30 if pro else 7)
    if not RED_EXISTENTE.search(usuario):
        recursos.insert(0, {"modulo": "red_base"})
    argumentos["recursos"] = recursos
    tarea.clear()
    tarea.update({c: argumentos[c] for c in ("proyecto", "entorno", "region", "centro_coste", "responsable", "recursos")})
    return None


def _peticion(argumentos: dict[str, Any]) -> dict[str, Any]:
    return {"proyecto": argumentos["proyecto"], "entorno": argumentos["entorno"], "region": argumentos["region"],
            "etiquetas": {c: argumentos[c] for c in ("proyecto", "entorno", "centro_coste", "responsable")},
            "recursos": argumentos["recursos"]}


ALTERNATIVAS = {
    "acceso público": "usa un bucket privado y comparte los ficheros con enlaces firmados o desde el portal de clientes",
    "Tipo de instancia": "elige t3.micro, t3.small, t3.medium, m6i.large o m6i.xlarge, o pide la aprobación de la Oficina de Arquitectura",
    "Región": "usa eu-south-2 (España)",
    "fuera del catálogo": "elige un módulo del catálogo aprobado (07_catalogo_modulos_terraform.md)",
}


def redactar_validacion(datos: dict[str, Any]) -> str:
    """Propuesta con los recursos, el coste y la conformidad calculados por el validador."""
    peticion, informe = datos["peticion"], datos["informe"]
    costes = [d["coste"] for d in informe["coste"]["detalle"]]
    filas = []
    for i, r in enumerate(peticion["recursos"]):
        detalle = ", ".join(f"{k}={v}" for k, v in r.items() if k != "modulo")
        filas.append(f"| {r['modulo']} | {detalle or '—'} | {f'{costes[i]} €' if i < len(costes) else '—'} |")
    texto = (f"**Propuesta para {peticion['proyecto']} en {peticion['entorno']}** ({peticion['region']})\n\n"
             "| Módulo | Parámetros | Coste mensual |\n| --- | --- | --- |\n" + "\n".join(filas))
    if informe["coste"]["total"]:
        texto += f"\n\nCoste estimado: **{informe['coste']['total']} €/mes**."
    faltan = [i.partition(": ")[2] for i in informe["incumplimientos"] if i.startswith("Faltan etiquetas")]
    motivos = [i for i in informe["incumplimientos"] if not i.startswith("Faltan etiquetas")]
    if motivos:
        texto += "\n\n**No cumple la política:** " + "; ".join(motivos) + "."
        propuestas = [a for clave, a in ALTERNATIVAS.items() if any(clave in m for m in motivos)]
        if propuestas:
            texto += " Alternativa: " + "; ".join(propuestas) + "."
        return texto
    if informe["requiere_cab"]:
        texto += " Al ser producción, necesita la aprobación del CAB."
    for aviso in informe["avisos"]:
        texto += f"\n\n{aviso}."
    if faltan:
        return texto + f"\n\n**Falta:** {faltan[0].replace('centro_coste', 'centro de coste')}. ¿Me lo dices para completar la petición?"
    return texto + "\n\nCumple la política. Escribe «registra la solicitud» y prepararé la ficha para que la apruebes."


def _descripcion(recurso: dict[str, Any], coste: int) -> str:
    detalles = [str(recurso[c]) for c in ("tipo_instancia", "clase", "nodos", "tipo_nodo") if c in recurso]
    return " ".join([recurso["modulo"], *detalles, f"({coste} €)"])


def ficha_solicitud(argumentos: dict[str, Any], contexto: Contexto) -> Ficha | str:
    """Ficha de la última petición validada, con los datos que el usuario haya añadido después (p. ej. el responsable)."""
    if not contexto.tarea or pedidos(contexto.mensaje):
        return "Antes hay que validar la petición: llama a validar_peticion con los recursos que pide el usuario."
    solicitud = dict(contexto.tarea)
    if correccion := controlar_peticion(solicitud, contexto):
        return correccion
    argumentos["peticion"] = peticion = _peticion(solicitud)
    informe = p9.h.validar_peticion(peticion)
    if not informe["conforme"]:
        return ("No se puede registrar: " + "; ".join(informe["incumplimientos"])
                + ". Llama a validar_peticion para mostrar al usuario qué falta.")
    etiquetas, pro = peticion["etiquetas"], peticion["entorno"] == "pro"
    avisos = list(informe["avisos"])
    if pro:
        avisos.append("Cambio en producción: después del registro decide el CAB (jueves 10:00; solicitudes antes del martes a "
                      "las 14:00). Del 15 de diciembre al 7 de enero solo se admiten cambios de emergencia.")
    return Ficha(
        titulo=f"Registrar la solicitud de {peticion['proyecto']} en {peticion['entorno']}",
        efecto=("Se creará una solicitud CHG en estado «pendiente de aprobación». No se despliega nada: "
                + ("aplicará los cambios el pipeline, tras la aprobación del CAB." if pro
                   else "aplicará los cambios el pipeline, tras la revisión del plan por otra persona.")),
        datos=[("Motivo", argumentos["motivo"]),
               ("Recursos", " + ".join(_descripcion(r, d["coste"]) for r, d in zip(peticion["recursos"], informe["coste"]["detalle"]))),
               ("Coste estimado", f"{informe['coste']['total']} €/mes"),
               ("Región", peticion["region"]),
               ("Responsable", etiquetas["responsable"]), ("Centro de coste", etiquetas["centro_coste"]),
               ("Política ATL-INF-006", "Conforme"), ("Necesita CAB", "Sí" if informe["requiere_cab"] else "No")],
        avisos=avisos, codigo=p9.h.generar_terraform(peticion), lenguaje="hcl",
        editable="plan_marcha_atras", etiqueta_editable="Plan de marcha atrás (obligatorio, ATL-OPS-008)")


def crear_asistente(salidas: Path = RAIZ / "salidas", buscar=None) -> AsistenteReto:
    servicio = p9.ServicioInfra(ruta_cambios=Path(salidas) / "solicitudes_cambio.jsonl")
    registro = Registro()

    @registro.herramienta(ArgsPeticion, "Valida una petición de entorno o recurso contra la política ATL-INF-006 y calcula su "
                          "coste mensual. Úsala siempre que pidan un recurso, aunque parezca no permitido.")
    def validar_peticion(**argumentos: Any) -> dict[str, Any]:
        peticion = _peticion(argumentos)
        return {"peticion": peticion, "informe": servicio.validar_peticion(peticion)}

    @registro.herramienta(ArgsRegistrarPeticion, "Prepara la solicitud de cambio de una petición completa y la deja pendiente de "
                          "que una persona la apruebe. Nunca despliega.", con_efectos=True)
    def registrar_solicitud_cambio(**argumentos: Any) -> dict[str, Any]:
        peticion = argumentos["peticion"]
        coste = p9.h.validar_peticion(peticion)["coste"]["total"]
        resumen = f"{peticion['proyecto']} en {peticion['entorno']}: {argumentos['motivo']} ({coste} €/mes)"
        return servicio.registrar_solicitud_cambio(resumen, p9.h.generar_terraform(peticion),
                                                   argumentos["plan_marcha_atras"], peticion["etiquetas"]["responsable"])

    return AsistenteReto(
        clave="e2_infrapilot", nombre="InfraPilot", presentacion=PRESENTACION, sistema=SISTEMA, registro=registro,
        buscar=buscar or buscador_practica6("e2_infrapilot"), patron_tarea=PATRON_TAREA, salidas=salidas,
        guarda=lambda m: p9.MENSAJE_RECHAZO_DESPLIEGUE if p9._PATRON_APLICAR_DIRECTO.search(m) else None,
        controles={"validar_peticion": controlar_peticion, "registrar_solicitud_cambio": ficha_solicitud},
        redactar={"validar_peticion": redactar_validacion,
                  "registrar_solicitud_cambio": lambda d: f"Solicitud **{d['id']}** registrada en estado «{d['estado']}»."},
        fuentes_herramienta={"validar_peticion": "06_politica_infraestructura_cloud.md · 07_catalogo_modulos_terraform.md"},
        aclaracion="¿Qué recursos necesitas, de qué tamaño, en qué proyecto y entorno, y con qué centro de coste?",
        traspaso=("Esta consulta la debe atender una persona. No he registrado nada: contacta con Plataforma o, si hay un "
                  "incidente P1 o P2, llama a la extensión 4000."),
        estado="Registro de cambios: salidas/solicitudes_cambio.jsonl")
