"""Spanish text for audit.py, the 3rd job skill audit report."""

TEXTS = {
    "audit.title": "Auditoría de las skills de 3rd job bajo pre-renewal",
    "audit.intro": "Generado por `audit.py` (herramienta renewal2prere). El "
                   "método está en el docstring del módulo.",
    "audit.scope":
        "**Ámbito:** las skills que un personaje de 3rd job puede aprender de "
        "verdad, o sea las de los 98 árboles importados. No las que la "
        "herramienta metió en `skill_db` -- ahí no está el problema: "
        "`db/pre-re/skill_db.yml` ya trae la definición completa de casi todas "
        "las skills de 3rd job. Lo que faltaba en pre-re era el **árbol**.",
    "audit.count": "Skills aprendibles auditadas: **{n}**",
    "audit.col.result": "resultado",
    "audit.col.skills": "skills",
    "audit.col.meaning": "qué significa",
    "audit.col.skill": "skill",
    "audit.col.jobs": "jobs",
    "audit.col.renewalmentions": "menciones solo-renewal",
    "audit.col.always": "siempre",
    "audit.broken": "rota",
    "audit.broken.meaning": "toda su implementación está dentro de `#ifdef "
                            "RENEWAL`: se lanza pero no calcula",
    "audit.symmetric": "simétrica",
    "audit.symmetric.meaning": "cada modo trae **su** implementación; la de "
                               "pre-re está y funciona",
    "audit.refined": "refinamiento renewal",
    "audit.refined.meaning": "el núcleo se compila siempre; la rama renewal "
                             "solo añade un ajuste que aquí no aplica",
    "audit.working": "implementada",
    "audit.working.meaning": "su código se compila entero bajo pre-re",
    "audit.data": "data-driven",
    "audit.data.meaning": "no se menciona en `src/`; se resuelve con el yml",
    "audit.undefined": "sin definición",
    "audit.undefined.meaning": "el árbol la concede pero no hay entrada en "
                               "skill_db",
    "audit.note":
        "> Solo la fila **rota** significa que algo no funcione. Que una skill "
        "aparezca dentro de un `#ifdef RENEWAL` NO implica que esté degradada: "
        "casi siempre pre-re la implementa en otro sitio y a su manera. "
        "`RK_DRAGONTRAINING` es el ejemplo -- renewal la trata en "
        "`status.cpp:2397` y pre-re en `status.cpp:4635`, bajo `#ifndef "
        "RENEWAL_ASPD`. Las dos funcionan.",
    "audit.broken.title": "Skills rotas",
    "audit.broken.note":
        "Su única implementación está en una rama que no se compila. Se "
        "aprenden y se lanzan, pero el cálculo no existe. Arreglarlas exigiría "
        "tocar `src/`, fuera de alcance.",
    "audit.symmetric.title": "Simétricas - cada modo tiene su implementación",
    "audit.symmetric.note":
        "Aparecen en ramas renewal Y en ramas pre-re. Es el caso normal de "
        "rAthena: la misma skill implementada dos veces, una por modo. "
        "**Funcionan.** No hay nada que arreglar.",
    "audit.refined.title": "Refinamiento renewal que aquí no aplica",
    "audit.refined.note":
        "El núcleo de la skill se compila siempre, así que lanza y hace su "
        "efecto. Lo que queda fuera es un ajuste que presupone un sistema que "
        "pre-re no tiene: P.ATK / S.MATK / HPlus (stats de 4th job), tiempo de "
        "casteo fijo (`RENEWAL_CAST` apagado), o la fórmula renewal de trampas "
        "o de curación. **Portarlos exigiría traer esos sistemas enteros a "
        "pre-re**, que es justo lo contrario de este proyecto, y cambiaría el "
        "balance de las clases 1st y 2nd.",
    "audit.undefined.title": "Sin definición en skill_db",
    "audit.undefined.note":
        "El árbol las concede pero no existe la entrada. No deberían "
        "aparecer: si sale alguna, es un fallo del import.",
    "audit.rest.title": "Resto",
    "audit.rest.working": "- **{n}** skills con implementación que se compila "
                          "entera bajo pre-re.",
    "audit.rest.data":
        "- **{n}** data-driven: no aparecen en `src/`, así que no dependen de "
        "ninguna rama `#ifdef` y se resuelven con lo que diga el yml. En esta "
        "versión de rAthena el daño de las skills de 3rd job sale de "
        "`skill_db.yml`, no de un `case` en `battle.cpp` (`RK_SONICWAVE`, por "
        "ejemplo, solo aparece como constante del enum).",
    "audit.family.other": "otras",
}
