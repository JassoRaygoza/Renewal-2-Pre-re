# renewal2prere

*[Read me in English](README.md)*

Convierte el contenido renewal de rAthena para que funcione en un servidor
**pre-renewal**, escribiendo una capa de overlay en `db/import/`.

**Principio rector:** las mecánicas pre-renewal no se tocan. Cero cambios en
`src/`. Todo el contenido renewal se adapta *en los datos* para caber dentro de
esas mecánicas.

**Regla maestra:** lo que ya existe en `db/pre-re/` se deja **intacto** — ya está
balanceado. Solo se convierte lo que existe únicamente en renewal.

## Dónde vive esta herramienta

**Fuera del servidor, a propósito.** No se instala dentro de la carpeta de
rAthena ni deja copia de sí misma allí: se ejecuta desde donde esté y apunta al
servidor con `-Ruta` / `--repo`. Así el repo del servidor contiene solo lo
generado (`db/import/`, `npc/renewal2prere/`), no el generador.

Una misma copia de la herramienta sirve para varios servidores.

## Estructura

```
Convert-Renewal2Prere.ps1   ← el lanzador; es lo único que hay que tocar
tool/                       ← el código
    renewal2prere.py          el programa
    ui.py  plan.py  convert.py  rules.py  …
    lang/                     todo lo que puede imprimir, en en y es
    tests/                    test_rules.py, test_plan.py, test_lang.py
reports/                    ← lo que genera
    last-report.md            qué se convirtió, con cifras
    third-job-audit.md        qué skills de 3rd job funcionan de verdad
    last-run.log              todo lo que salió por pantalla
```

## Uso

```powershell
.\Convert-Renewal2Prere.ps1              # el lanzador
python tool\renewal2prere.py        # lo mismo, directo
```

**Son tres preguntas.** Quien quiera la conversión entera contesta tres cosas y
ya está:

1. **¿Qué servidor?** La carpeta raíz de tu rAthena — se puede arrastrar desde
   el explorador. Comprueba que lo sea y avisa si `RENEWAL` sigue encendido.
2. **¿Qué quieres convertir?** Cuatro respuestas: *Todo* (recomendado), *Solo el
   contenido*, *Solo las clases de 3rd job*, o *Elegir a mano*.
3. **Confirmar.** Cuántos cambios, cuántos archivos y en qué bloques. Desde aquí
   se puede ver la lista de archivos (`a`), ajustar los valores avanzados (`v`)
   o probar primero en simulación (`s`).

Después: pruebas, conversión, verificación de lo escrito, auditoría y resumen.

### Elegir a mano

Se eligen **bloques**, no reglas sueltas. Seis bloques con una frase cada uno:

```
    1  [✓] Ítems y equipo   6 cambios
    2  [✓] Monstruos y drops   7 cambios
    3  [✓] Clases de 3rd job   6 cambios
    4  [✓] Bases que pre-re no llega a cargar   1 cambio
    5  [✓] Mapas y spawns   4 cambios
    6  [ ] Extras del servidor   apagado
```

Un número enciende o apaga un bloque entero. `ver 3` abre ese bloque y deja
afinar cambio a cambio; dentro, `info 2` explica el cambio 2 — qué hace, por
qué, qué archivos escribe y qué se le puede ajustar. Enter para volver.

Las dependencias se arrastran solas en los dos sentidos: encender R12 enciende
la importación de skills que necesita, y apagar los spawns apaga Brasilis.

### Los valores avanzados

No se preguntan salvo que se pidan (`v` en la confirmación). Los valores por
defecto salen de medir las dos bases de datos; cambiarlos es una decisión del
servidor, no un arreglo.

### Idioma

La interfaz, los reportes y la auditoría hablan español e inglés. Por defecto
se usa el idioma del sistema; `--lang es` / `--lang en` lo fuerza.

### Sin preguntas, para automatizar

```bash
python tool/renewal2prere.py --repo D:/rathena -y                  # todo
python tool/renewal2prere.py --repo D:/rathena -y --preset classes
python tool/renewal2prere.py --repo D:/rathena -y --skip spawns.warps
python tool/renewal2prere.py --repo D:/rathena -y --add extra.gitignore
python tool/renewal2prere.py --repo D:/rathena -y --set max_mob_drop=8
python tool/renewal2prere.py --repo D:/rathena -y --dry-run        # simulación
python tool/renewal2prere.py --list                                # qué existe
```

| flag | para qué |
|---|---|
| `--preset NOMBRE` | punto de partida (`complete`, `data`, `classes`, `maps`, `none`) |
| `--only CLAVES` | aplica solo esas, con sus dependencias |
| `--add CLAVES` | súmalas al preset |
| `--skip CLAVES` | quítalas (y lo que dependiera de ellas) |
| `--set CLAVE=VALOR` | ajusta un parámetro |
| `--dry-run` | dice lo que haría, sin escribir |
| `--no-test` / `--no-audit` | salta las pruebas previas / la auditoría final |

Desde PowerShell hay los equivalentes `-Preset`, `-Language`, `-Gitignore`,
`-RenameMapCache`, `-DryRun` y `-Unattended`.

### Las piezas por separado

```bash
python tool/convert.py --repo D:/rathena --dry-run   # solo el conversor
python tool/verify.py --repo D:/rathena           # verifica lo ya escrito
python tool/audit.py --repo D:/rathena               # auditoría de skills
python tool/tests/test_rules.py                    # pruebas de las reglas
python tool/tests/test_plan.py                     # pruebas del plan
```

Es idempotente: se puede reejecutar tras actualizar rAthena para regenerar el
overlay desde cero.

### Las modificaciones, por clave

Cada una se puede encender y apagar por separado. `python renewal2prere.py
--list` imprime esta misma tabla.

| clave | regla | qué hace |
|---|---|---|
| `items.import` | — | importa los items que solo existen en renewal |
| `items.level` | R1 | WeaponLevel 5 → 4, ArmorLevel 2 → 1 |
| `items.defense` | R3 | reescala el DEF de item con curva saturante |
| `items.aegis` | R8 | renombra los `AegisName` que chocan con pre-re |
| `items.matk` | R15 | rescata el MATK de las armas mágicas a `bonus bMatk` |
| `items.atkrate` | R16 | traduce `bonus bAtkRate` (que en pre-re da error) a `bAddClass` |
| `mobs.import` | — | importa los mobs que solo existen en renewal |
| `mobs.defense` | R2 | DEF de mob → porcentaje de reducción |
| `mobs.mdef` | R6 | clampea el MDEF al máximo de pre-re |
| `mobs.attack` | R4 | reinterpreta `Attack`/`Attack2` |
| `mobs.drops` | R7 | fusiona drops renewal sobre mobs que ya existen |
| `mobs.resistance` | R17 | quita `Resistance`/`MagicResistance`, que pre-re carga pero no usa |
| `refs.remap` | R9 | reescribe las referencias `Item:` que no existen aquí |
| `skills.import` | R10 | trae las skills de 3rd class y rellena las cáscaras |
| `skills.tree` | R11 | árbol de skills, recortado al máximo real |
| `skills.status` | R12 | restaura el enlace skill → `sc_type` |
| `skills.gaps` | R13 | rellena el resto de huecos de mecánica |
| `skills.casttype` | R14 | corrige los desvíos de casteo a un handler vacío |
| `jobs.tables` | F6 | `job_exp`, `job_stats` y `job_basepoints` |
| `bases.randomopt` | — | copia las bases de random options |
| `spawns.mobs` | — | sustituye spawns pre-re por los de renewal |
| `spawns.warps` | — | ídem con los warps |
| `spawns.mapflags` | — | ídem con los mapflags |
| `spawns.brasilis` | — | reactiva Brasilis |
| `extra.gitignore` | — | deja de ignorar `/db/import` (apagada por defecto) |
| `extra.mapcache` | — | renombra el map cache; **toca `src/`, obliga a recompilar** (apagada por defecto) |

### Parámetros

| parámetro | por defecto | de qué depende |
|---|---|---|
| `item_def_knee` | 10 | rodilla de la curva de DEF de item (R3) |
| `aegis_suffix` | `_RE` | sufijo de los `AegisName` renombrados (R8) |
| `matk_scale` | 100 | % del MATK de arma que se traduce (R15) |
| `mob_atk_spread` | 1.28 | máximo / mínimo de ataque de mob (R4) |
| `max_mob_drop` | 10 | tope de drops por mob; el motor descarta lo que pase de 10 (R7) |
| `skill_status_min_id` | 700 | primer id de skill que recibe el enlace `Status` (R12) |

Los valores por defecto son los medidos contra los datos reales; cambiarlos es
decisión del servidor, no un arreglo. `test_plan.py` comprueba que las reglas
siguen siendo correctas (monótonas, continuas, dentro de rango) con valores
distintos del por defecto.

## Qué genera

| archivo | contenido |
|---|---|
| `items_equip_re.yml` | armas, armaduras, escudos, accesorios, calzado, capas |
| `items_headgear_re.yml` | headgear low / mid / top |
| `items_costume_re.yml` | costumes |
| `cards_re.yml` | cartas |
| `items_etc_re.yml` | etc y usables |
| `mob_db_re.yml` | mobs que solo existen en renewal, convertidos |
| `mob_drops_re.yml` | drops de renewal añadidos sobre mobs que ya existen en pre-re (sus stats **no** se tocan) |
| `item_db.yml`, `mob_db.yml` | puntos de entrada que encadenan lo anterior vía `Footer: Imports:` |
| `item_randomopt_db.yml`, `item_randomopt_group.yml` | copia literal de `db/re/` — ver *Bases renewal-only* |

Los nombres de archivo arbitrarios funcionan porque
`YamlDatabase::parseImports` (`src/common/database.cpp:176-186`) acepta cualquier
ruta en `Footer: Imports:`. La cadena de carga completa es:

```
db/item_db.yml  ->  db/pre-re/item_db.yml   (Mode: Prerenewal)
                ->  db/import/item_db.yml   ->  el split de arriba
```

Como el import se carga *después* de `pre-re`, el overlay añade sin pisar.

## Reglas de conversión

Todas viven en `rules.py`, como funciones puras con la referencia al código de
rAthena que las justifica. `test_rules.py` las valida contra los datos reales.

### R1 — Nivel de equipo
`ArmorLevel 2 → 1`, `WeaponLevel 5 → 4`.

`itemdb.cpp:493` y `:517` **no degradan con gracia**: un nivel por encima del tope
entra como **0**, no como el tope. Por eso hay que convertirlo en el dato.

### R2 — DEF de mob

En pre-re el DEF **es** el porcentaje de reducción de daño
(`battle.cpp:4873`: `if (def1 > 100) def1 = 100;` y luego `daño × (100−def1)/100`).
En renewal la reducción sale de `daño × (4000+DEF)/(4000+10×DEF)`.

Así que el DEF pre-re equivalente es la reducción que el mob **ya tenía**:

```
DEF_prere = round( 100 × 9×DEF_re / (4000 + 10×DEF_re) )
```

Esto preserva la dureza de diseño en vez de aplicar un divisor arbitrario.
Sobre los 1.423 mobs solo-renewal: mediana **20**, máximo **64**, y **ningún** mob
alcanza el 100 que significaría inmunidad. Sin convertir, la mediana sería 113 y
843 mobs quedarían efectivamente inmunes.

### R3 — DEF de ítem

Curva **saturante y monótona**, aprendida de los 878 ítems presentes en ambas
bases:

```
DEF_re <= 10 :  pre = DEF_re / 2
DEF_re >  10 :  pre = 5 + 4×log10(DEF_re / 10)
```

El tramo lineal reproduce *exactamente* la mediana observada en todos los puntos
con datos fuertes (`re 1 2 3 4 5 6 8 10` → `pre 1 1 2 2 3 3 4 5`).

Satura por encima de 10 porque en pre-re el DEF del equipo suma hacia un tope de
100 = inmunidad, así que cada pieza tiene que ser chica: el **87%** de los ítems
pre-re con Def>0 están en el rango 1–5 (mediana 3, percentil 99 = 10). La curva
mantiene eso — DEF renewal 1000 → 13, 5000 → 16.

> Un mapeo por ratios a tramos **no** sirve: no es monótono. Cruzando la rodilla,
> DEF 20 daba 11 y DEF 25 daba 3. `test_rules.py` cubre esa regresión.

### R4 — Attack / Attack2 de mob (divergencia **semántica**)

`mob.cpp:5107-5116`:

```cpp
#ifdef RENEWAL
    mob->status.rhw.matk = atk;   // renewal: Attack2 es MATK base
#else
    mob->status.rhw.atk2 = atk;   // pre-re:  Attack2 es ataque MAXIMO
#endif
```

| | pre-re | renewal |
|---|---|---|
| `Attack` | ataque mínimo | ataque base |
| `Attack2` | ataque **máximo** | **MATK** base |

Importar en crudo rompería el **85%** de los mobs (2.011 de 2.371 quedarían con
máximo < mínimo). Conversión:

```
Attack  (mínimo) = Attack_re
Attack2 (máximo) = round(Attack_re × 1.28)
MATK_re          = descartado
```

El 1.28 es la mediana del spread máximo/mínimo en los 934 mobs comunes. El MATK
se descarta porque `status.cpp:2511-2516` muestra que pre-re lo deriva del INT del
mob (`int_ + (int_/7)²` … `int_ + (int_/5)²`), no lo lee de la db.

### R5 — Tope duro
Todo `Defense` se clampea a **127**. En pre-re
`typedef signed char defType` (`src/config/const.hpp:53`), así que `DEFTYPE_MAX`
es `CHAR_MAX`. Tras R2 y R3 ningún valor se acerca; queda como red de seguridad.

### R6 — MDEF de mob
Ratio medido ≈ 1.0 entre ambas bases: pasa sin cambio, solo con el clamp de R5.

### R7 — Fusión de drops sobre mobs que ya existen en pre-re

Solo se añaden los drops de renewal cuyo `Item` **no** estuviera ya en la lista
pre-re, y solo mientras quepan bajo `MAX_MOB_DROP` = 10 (`mob.hpp:27`).

Añadirlos en crudo fallaba por tres motivos a la vez:

1. **Duplicados.** `parseDropNode` (`mob.cpp:4844`) **no reemplaza**: sin un
   `Index:` explícito hace `push_back` sobre la lista que el mob ya tiene. De los
   4.850 drops renewal que caen sobre mobs pre-re, **3.984 son el mismo ítem con
   otro rate**. Scorpion acababa con `Boody_Red 70` y `Boody_Red 35` a la vez, y
   las probabilidades se apilaban.
2. **Desborde.** 593 mobs pasaban de 10 y el motor descartaba **3.063** entradas
   en el orden en que llegaban — al azar desde el punto de vista del contenido.
3. **Nerf de rates.** El rate renewal es la **mitad** del pre-re (mediana 0.500
   exacta sobre los 3.984 ítems compartidos; menor en el 80% de los casos).
   Renewal lo compensa con `RENEWAL_DROP`, que aquí está apagado.

Resultado: **645** drops genuinamente nuevos añadidos, 4.009 omitidos por
duplicado, 196 por falta de hueco (se listan en el reporte).

### R8 — AegisName reasignado por renewal

`itemdb.cpp:77-80` indexa los ítems por `AegisName` y **descarta entero** el
segundo ítem que repita uno — no es un warning cosmético, el ítem se pierde.

Caso real: pre-re tiene el id 7635 llamado `Sachet`; renewal lo renombró a
`Perfume_Pouch` y le dio `Sachet` al id 28341. Como pre-re no se toca, el que
cede es el de renewal: pasa a `Sachet_RE`.

### R9 — Referencias `Item:` a nombres que aquí no existen

`mob.cpp:4889-4891` descarta el drop entero si el `AegisName` no resuelve. Dos
fuentes de referencias colgadas, las dos se remapean:

1. **Renewal renombró un ítem que pre-re conserva.** Son **83** ítems: el id ya
   existe en pre-re, así que la entrada no se importa y el nombre renewal no
   existe en ningún sitio. El caso que salta hoy es el id 4375 — `Orc_Baby_Card`
   en pre-re, `Orc_Baby_Card_Card` en renewal. Se reescribe al nombre pre-re,
   que es el mismo ítem.
2. **R8 renombró un ítem solo-renewal.** Los drops que lo citen siguen el rename.

> **Limitación conocida:** el remapeo cubre las referencias `Item:` de los drops,
> que es donde el motor falla al cargar. Los `Script:` de los ítems solo-renewal
> se copian verbatim, así que un `getitem "Nombre_Renewal"` dentro de un script
> seguiría apuntando a uno de esos 83 nombres. Reescribir dentro del código de
> script es demasiado frágil para hacerlo por búsqueda de texto.

### R10 — Huecos de skill en pre-re

`db/pre-re/skill_db.yml` define **todas** las skills, incluidas las de 3rd job,
pero muchas solo como cáscara: `Id`, `Name`, `Description` y `MaxLevel`, sin
tipo, sin fórmula de daño y sin requisitos. Reservan el id, nada más.

La regla general del proyecto —*si el id ya existe en pre-re, no se toca*— falla
justo aquí: dejaría **98 skills cargadas pero inservibles**, con `MaxLevel 1` y
sin efecto. `SU_SCRATCH` es el ejemplo: pre-re la trae en 4 líneas con
`MaxLevel: 1`; renewal la define de verdad con `MaxLevel: 3`.

Solo cuenta como hueco si pre-re **no aporta ningún campo de juego**. Una skill
con definición real en pre-re (`KO_JYUMONJIKIRI`, `RL_D_TAIL`…) se respeta
aunque renewal le suba el `MaxLevel`: eso es balance pre-re deliberado.

### R11 — Recorte de niveles del árbol

El árbol de renewal pide niveles que aquí no existen — 10 de
`KO_JYUMONJIKIRI`, que pre-re define hasta 5. El motor recorta y avisa, así que
arrancar soltaba 124 líneas de error.

Se recorta **en el dato**: cada `MaxLevel` y cada `Level:` de `Requires:` se
ajusta al máximo real de la skill. El resultado en juego es idéntico, el arranque
queda limpio y el árbol dice lo que de verdad se puede aprender. Es el corolario
de la regla maestra: se convierte el dato, no se sube el tope.

### R12 — El enlace skill → `sc_type` que falta en pre-re

`Status` **no es un campo de balance**: es el mapa skill → `sc_type` que lee
`skill_get_sc` (`skill.cpp:223` — `skill_db.find(id)->sc`).
`db/pre-re/skill_db.yml` viene del viejo `skill_db.txt`, que no tenía esa
columna, y nunca se rellenó para las skills de la era renewal. **279** cargaban
con `sc == SC_NONE` (-1): 3rd jobs, Kagerou/Oboro, Rebellion, Star Emperor,
Summoner, homúnculo S y elementales.

Rompía de dos formas y **solo una se veía**:

- Las que llaman a `sc_start` sin filtrar (`skills/thief/cloakingexceed.cpp:29`)
  pasan el −1 hasta `status_change_start`, que escupe
  `Invalid status change (-1)!` por consola.
- `StatusSkillImpl::castendNoDamageId` (`skills/skill_impl.cpp:61-63`) hace
  `if (type == SC_NONE) return;`. Ahí la skill se gasta el SP, el delay y el
  cast **y no hace nada, en silencio.**

Que no es balance se puede medir: de las 322 skills que **las dos** bases
definen con `Status`, solo **2** discrepan — `RG_RAID` (pre-re `Stun`, renewal
`Raid`) y `MH_STEINWAND` (`Safetywall` / `Stone_Wall`). La regla nunca pisa un
`Status` existente, así que esas dos quedan intactas.

Pero la ausencia **sí puede ser deliberada**, verificado en `src/`:

| id | skill | por qué pre-re la deja sin `Status` |
|---|---|---|
| 243 | `AM_CALLHOMUN` | `homunculus.cpp:1162` arranca `SC_HOMUN_TIME` a mano |
| 304 | `BD_ADAPTATION` | `skills/archer/amp.cpp`: sin `RENEWAL` rompe `SC_DANCING` |
| 507 | `GS_MAGICALBULLET` | `skill_factory_gunslinger.cpp:89-94`: sin `RENEWAL` es `WeaponSkillImpl` |

Las tres son de 1st/2nd class, así que la regla corta por debajo de
`SKILL_STATUS_MIN_ID = 700` — el primer id de la era renewal — y además las
lista. Cualquier skill 1st/2nd que aparezca en el futuro queda fuera por el corte.

Salida: `db/import/skills_status_re.yml`, **221 entradas** de dos líneas
(`Id` + `Status`). Son 221 y no 279 porque 55 ya venían enteras por R10 y 3 son
las excluidas. El parcheo en sitio es legítimo: con el `Id` ya existente
`SkillDatabase::parseBodyNode` solo exige `Id` y pisa **únicamente** los campos
que el bloque nombra (`skill.cpp:14785-14792`), y `db/skill_db.yml` carga
`db/import/` después de `db/pre-re/`.

### R13 — El resto de huecos de mecánica

Misma causa que R12, distinto campo. Sin `Type` la skill entra con `BF_NONE` y
no pega; sin `TargetType` no se puede lanzar; sin `HitCount` no hace impactos;
sin `Unit` una skill de suelo no pone nada; sin `Duration1` el estado que R12
acaba de enlazar dura 0.

**Solo rellena huecos.** Un campo que pre-re ya trae no se toca nunca, aunque
renewal diga otra cosa: ahí pre-re tiene una opinión —son 69 `Requires`,
48 `CastTime`, 47 `Duration1`…— y esa opinión es el balance que se conserva.

Dos exclusiones más, cada una por su motivo:

| no se rellena | por qué |
|---|---|
| `Cooldown`, `CastTime`, `AfterCastActDelay`, `AfterCastWalkDelay` | que falten significa que pre-re **no impone ese límite**. Rellenarlos añadiría cooldowns y delays que hoy no existen: eso es cambiar el balance, no arreglar un hueco |
| `FixedCastTime` | **no-op**: `skill.cpp:15225-15233` solo lo parsea bajo `RENEWAL_CAST`, y `src/config/renewal.hpp:37` lo tiene comentado. Son 130 huecos que no cambiarían nada |
| `MaxLevel` | es la referencia que usa R11 para recortar el árbol |

El alcance son las bandas de id de la era renewal: `700-999` (NPC_ de renewal),
`2000-7999` y `8019-8999`. Fuera quedan las quest/platinum clásicas
(`1000-1999`: `KN_CHARGEATK`, `CR_SHRINK`, `BA_PANGVOICE`) y los homúnculos
clásicos (`8001-8018`, `HLIF_*`…), que son contenido pre-re con balance propio.

**Sub-claves de `Flags` y `DamageFlags`.** El parser fusiona esos dos bit a bit
(`skill.cpp:14882-14931`, `set`/`reset` por sub-clave), así que se les puede
añadir un bit suelto sin perder los que pre-re ya tenía. Aquí está el caso que
reportó el dueño: `GC_CLOAKINGEXCEED` tiene `Flags` pero sin `Toggleable`, y sin
ese bit `skill_disable_check` (`skill.cpp:14632`) no la reconoce como activa, así
que **apagarla te vuelve a cobrar el SP**. Igual en `RA_WUGDASH`,
`RA_CAMOUFLAGE` y `KO_YAMIKUMO`.

Con dos frenos, los dos con un caso real detrás:

1. **`NoDamage` nunca.** No es un flag, es un desvío: `skill_get_casttype`
   (`skill.cpp:301-321`) decide con él a qué `castend*` va la skill.
   `SR_TIGERCANNON` lo demuestra — pre-re la define `TargetType: Attack` sin
   `NoDamage`, renewal `TargetType: Self` con él; son **dos configuraciones
   coherentes**. Añadir solo el bit dejaría la mezcla: iría a nodamage, y
   `SkillTigerCannon` solo implementa `castendDamageId`.
2. **Si pre-re tiene sub-claves que renewal no tiene, no se toca nada.** Eso no
   es un hueco a medias, es otra configuración: `RL_D_TAIL` es
   `NoDamage`+`Splash` en pre-re y `IgnoreElement`+`IgnoreDefense` en renewal.

Cuando el campo falta **entero** no pasa por ahí: se copia el de renewal tal
cual, porque pre-re no tiene ninguna configuración que romper.

### R14 — Desvío de casteo hacia un `castend*` vacío

`skill_get_casttype` (`skill.cpp:301-321`) elige por dónde sale la skill:

```
TargetType Ground   -> CAST_GROUND    -> impl->castendPos2
TargetType Support  -> CAST_NODAMAGE  -> impl->castendNoDamageId
TargetType Self     -> CAST_NODAMAGE  (salvo el flag NoTargetSelf)
DamageFlags NoDamage-> CAST_NODAMAGE
resto               -> CAST_DAMAGE    -> impl->castendDamageId
```

Y los tres métodos de `SkillImpl` son **no-op** (`skills/skill_impl.cpp:17-27`).
Si pre-re manda una skill a un `castend*` que su clase no sobreescribe, la skill
se come el cast, el SP y el delay **y no pasa nada, en silencio** — el mismo
patrón que R12.

No es una regla general: es una **tabla revisada a mano**, comprobando en las
factory qué clase recibe cada skill y qué `castend*` sobreescribe.

| id | skill | pre-re | por qué está rota |
|---|---|---|---|
| 2203 | `WL_FROSTMISTY` | Self → NODAMAGE | `SkillFrostyMisty` solo tiene `castendDamageId` y `castendPos2` |
| 2204 | `WL_JACKFROST` | Self → NODAMAGE | `SkillImplRecursiveDamageSplash` = damage + pos2 |
| 2231 | `WL_READING_SB` | Self, 40 SP, 5s | **no tiene ninguna clase** en las factory; renewal la dejó pasiva |
| 2414 | `WM_REVERBERATION` | Ground → pos2 | `SkillReverberation` solo tiene `castendDamageId` |
| 2429 | `WM_SOUND_OF_DESTRUCTION` | Ground → pos2 | `SkillSoundOfDestruction` solo tiene `castendNoDamageId` |
| 2490 | `GN_HELLS_PLANT` | Ground → pos2 | `StatusSkillImpl` solo tiene `castendNoDamageId` |
| 2566 | `RL_D_TAIL` | Self+NoDamage | `SkillImplRecursiveDamageSplash` = damage + pos2 |

Ojo con `WM_REVERBERATION` y `GN_HELLS_PLANT`: **tener un `Unit:` no las salva**.
`skill_castend_pos2` (`skill.cpp:5445-5450`) solo llama al impl; no monta la
unidad por su cuenta.

Las que en pre-re **sí** caen en un handler implementado se quedan como están
aunque renewal las configure de otra forma: `RK_WINDCUTTER`, `LG_OVERBRAND` y
`LG_RAYOFGENESIS` son Ground en pre-re y Self en renewal, y las tres implementan
`castendPos2`; `SR_TIGERCANNON` es Attack en pre-re y Self+NoDamage en renewal,
e implementa los dos; `KO_BAKURETSU` y `KO_HUUMARANKA`, igual. Seis
configuraciones distintas de las de renewal, y las seis funcionan.

El parche se auto-desactiva: si una versión futura de rAthena corrige la entrada
aguas arriba, `skill_casttype_fix` deja de emitirla.

### R15 — El MATK de arma que pre-re nunca lee

`itemdb.cpp:265` lee `MagicAttack` dentro de un `#ifdef RENEWAL`: **bajo pre-re
el campo no se parsea**. No hay warning ni error, simplemente no existe. Las
**829 armas mágicas** de renewal entran con su `Attack` (40–180, ridículo para un
báculo) y cero poder mágico.

pre-re no tiene MATK de arma —el MATK sale del INT— pero sí tiene por dónde
meterlo: `bonus bMatk,N` (`SP_EMATK`) se suma a `matk_min` y `matk_max` en
`status.cpp:6245`, dentro de la rama `#ifndef RENEWAL`. O sea que la mecánica
está ahí; solo faltaba que alguien escribiera el número. Se le añade ese bonus al
`Script` del arma, al final del bloque para no caer dentro de un condicional que
el script ya tuviera abierto (o se le crea un `Script` si no tenía).

La traducción es 1:1 a propósito: aquí no hay nada que aprender de los datos,
porque pre-re no tiene ni un solo ítem con MATK de arma con el que comparar. Lo
que se conserva es la **intención** del ítem, igual que R2 conserva la dureza del
mob. Para suavizarlo está `matk_scale`.

Solo se aplica a `Type: Weapon`: `itemdb.cpp:1172` deja claro que en renewal el
MATK de un ítem que no sea arma se descarta igual.

### R16 — `bonus bAtkRate`, que en pre-re es un error

Este no es silencioso. `pc.cpp:4037-4043` tiene el `case SP_ATK_RATE` dentro de
un `#ifdef RENEWAL`, y la rama `#else` llama a `ShowError`:

```
pc_bonus: SP_ATK_RATE is not supported in Pre-Renewal mode.
```

Como está en `pc_bonus`, no salta al arrancar sino **cada vez que alguien equipa
el ítem**. Son **1.613 usos** repartidos por unos 1.400 ítems de renewal: el
bonus no hace nada y encima ensucia la consola en juego.

El equivalente pre-re no hay que inventarlo, ya se usa: `bonus2 bAddClass,
Class_All,N` es como `db/pre-re/item_db_equip.yml` expresa «+N% de daño físico»
(42 usos), y el propio renewal lo usa también (243 usos) junto al `bAtkRate`.
`pc.cpp:4521` lo atiende sin ninguna guarda de modo.

La sustitución es **sintáctica**: cambia el nombre del bonus y deja la expresión
tal cual, sea un número, `.@r`, un ternario o una llamada a `getskilllv()`. Así
siguen funcionando los 207 casos que calculan el valor según el refine.

No es equivalencia numérica exacta —`bAtkRate` escala el ATK del arma y
`bAddClass` el daño físico final— pero es la única forma que pre-re tiene de
decir lo mismo, y deja el ítem haciendo algo parecido a lo que promete en vez de
nada.

### R17 — `Resistance` / `MagicResistance` de mob

El caso contrario a R15: no es que pre-re no lea el campo, es que **lo lee y no
lo usa**. `mob.cpp:5148-5164` mete los dos valores en `status.res`/`status.mres`
sin ninguna guarda de modo. Pero los dos únicos sitios que los convierten en
reducción de daño están dentro de `#ifdef RENEWAL`:

```
battle.cpp:5582   físico
battle.cpp:6044   mágico
```

y las macros `status_get_res`/`status_get_mres` (`status.hpp:3623`) no las llama
nadie. De los 22 usos que sí se compilan en pre-re, **ninguno toca el daño**: son
el parseo, los getters de script (`getunitdata`, `getmonsterinfo`), el paquete
que manda al cliente sus propias stats y los bonus de jugador.

O sea que el número **no desequilibra nada**. Se quita por higiene, no por
balance, y por eso esta regla se puede apagar sin consecuencias en juego:

- los **143** mobs de renewal que lo traen dirían que tienen 471 de resistencia
  cuando no tienen ninguna, y los **1.004** de pre-re ni traen el campo;
- un script que consulte `getunitdata(UMOB_RES)` leería ese número fantasma;
- si una versión futura de rAthena saca ese cálculo del `#ifdef`, se encendería
  solo y en silencio.

Mismo criterio que R4 aplica al MATK del mob: lo que pre-re no usa, no se copia.

### Cómo se encontraron R15, R16 y R17

Recorriendo el emulador con el estado del preprocesador, igual que hace
`audit.py`, y preguntando dos cosas:

1. **¿Qué campos de db solo se leen bajo `RENEWAL`?** (`nodeExists` dentro de una
   guarda). Respuesta: exactamente dos — `MagicAttack` de ítem (R15) y
   `FixedCastTime` de skill, que ya se omitía a propósito porque sin
   `RENEWAL_CAST` el parser ni lo lee.
2. **¿Qué bonus de script solo existen bajo `RENEWAL`?** (`case SP_*` dentro de
   una guarda). Respuesta: `SP_ATK_RATE` es el único que **da error** (R16); los
   de `RENEWAL_CAST` (`bFixCastRate`, `bAddFixedCast`, `bSkillFixedCast`,
   `bVarCastrate`) existen en los dos modos, pre-re solo los mapea distinto.

3. **¿Qué campos se parsean en los dos modos pero solo se *usan* en uno?** Ahí
   apareció R17: `Resistance`/`MagicResistance` de mob se cargan siempre, pero
   solo reducen daño bajo `RENEWAL`.

Lo que queda fuera a propósito son **sistemas enteros**, no fórmulas: 4th job y
las trait stats (POW/STA/WIS/SPL/CON/CRT). Traerlos no es adaptar un dato, es
portar el sistema.

## Bases renewal-only (`passthrough.py`)

Caso distinto: aquí no hay nada que convertir, el problema es que el archivo **no
se carga**. El punto de entrada raíz las importa marcadas como renewal:

```yaml
# db/item_randomopt_group.yml
Footer:
  Imports:
  - Path: db/re/item_randomopt_group.yml
    Mode: Renewal              # <- bajo pre-re esta línea se salta entera
  - Path: db/import/item_randomopt_group.yml
```

Como el import de `db/import/` **no** lleva `Mode`, ese sí se carga siempre.
Copiando ahí el contenido de `db/re/`, la base entra sin tocar `src/` ni el
archivo raíz.

Hace falta porque los drops de renewal referencian grupos de random option por
nombre (`Group_5`, `AS_WEAPON_1`, `AUTO_IMP_MELEE_2`, `MAGMAN`…). Sin la base,
cada uno soltaba `Unknown random option group X` y el drop entraba sin opciones
(`mob.cpp:4914-4915`) — eran 143 avisos al arrancar. La mecánica funciona en
pre-re: `mob.cpp:2485` aplica el grupo al generar el drop y no está dentro de
ningún `#ifdef RENEWAL`.

## Deshacer la conversión

```bash
python tool/undo.py --repo D:/rathena           # dice lo que quitaría
python tool/undo.py --repo D:/rathena --apply   # lo quita
```

Solo borra archivos con la firma de la herramienta, respeta `items_custom.yml`
si tiene contenido tuyo, y nunca toca `db/pre-re/` ni `db/re/`.

Existe sobre todo por un caso: aplicar la conversión a un servidor que sigue
siendo **RENEWAL**. Ahí la capa de `db/import/` no sobra, estorba — se carga en
los dos modos, así que pisa los valores renewal correctos con los convertidos a
pre-re y vuelve a encolar spawns que ya estaban cargados.

## Diseño

**Los módulos.**

| archivo | qué es |
|---|---|
| `tool/renewal2prere.py` | el programa: el orden de las preguntas y poco más |
| `ui.py` | la consola: los tres pasos, el menú de bloques, el detalle. No decide nada |
| `plan.py` | el catálogo de modificaciones y parámetros — **la fuente única de verdad de qué sabe hacer la herramienta** |
| `convert.py` | items, mobs, drops y la orquestación de todo lo demás |
| `rules.py` | las reglas, como funciones puras con la referencia al código de rAthena |
| `jobs.py`, `spawns.py`, `passthrough.py`, `extras.py` | el resto de conversores |
| `dbfile.py` | lector/escritor por bloques de las db YAML |
| `audit.py` | qué skills importadas funcionan de verdad bajo pre-re |
| `tool/pruebas/` | `test_rules.py` y `test_plan.py`, sin dependencias externas |
| `verify.py` | relee lo escrito con un parser YAML de verdad y comprueba las invariantes del motor (necesita PyYAML, opcional) |

La interfaz lee `plan.py` para pintar el menú y los conversores lo consultan con
`plan.on("su.clave")` antes de tocar nada. **Añadir una regla nueva es añadir una
entrada al catálogo y una consulta en el conversor**: la interfaz, el reporte, el
CLI y la lista de archivos afectados se enteran solos.

Los dos caminos —interactivo y `-y`— acaban llamando a `convert.ejecutar()` con
el mismo `Plan`, así que hacen exactamente lo mismo.

**El formato.** `dbfile.py` trabaja a nivel de **bloque**, no con un parser YAML
completo. Cada
entrada va desde `  - Id: N` hasta justo antes de la siguiente; se copia verbatim
y solo se reescriben las líneas escalares de los campos que se convierten.

Esto es deliberado: las db de rAthena traen scripts embebidos con bloques `|`,
comentarios útiles y un orden de campos que importa para leerlas a mano.
Reparsear y reemitir todo eso lo destruiría y arriesgaría cambios semánticos
sutiles. Con el enfoque por bloques, todo lo no convertido sale byte por byte
igual.

## 3rd jobs (`jobs.py`)

Importa de `db/re/` lo que hace falta para que las clases de 3rd job existan, se
alcancen y aprendan sus skills: `skill_db`, `skill_tree`, `job_exp`, `job_stats`
y `job_basepoints`. Misma regla maestra: **solo lo que no existe en pre-re**.

Dos trampas que hay que conocer:

**Los alias de job no coinciden entre las dos bases.** pre-re escribe
`Supernovice` y renewal `Super_Novice`, y son el mismo job:
`script_constants.hpp` exporta `JOB_SUPER_NOVICE` más el alias explícito
`export_constant2("Job_SuperNovice", …)`, y la búsqueda no distingue mayúsculas.
Comparar los alias tal cual importaría la tabla de exp de renewal **encima** del
Super Novice pre-re. Por eso se comparan normalizados (minúsculas, sin guiones
bajos): evita ese falso positivo en los tres archivos de job y no provoca
ninguna colisión nueva entre los 175 nombres de renewal.

**Hay bloques mixtos.** En `job_exp`/`job_stats`/`job_basepoints` un bloque no es
un job sino un **grupo**, con un sub-mapa `Jobs:` que puede listar varios. 5, 5 y
10 bloques de renewal mezclan jobs pre-re con jobs solo-renewal; copiarlos
enteros pisaría los primeros. Se poda el sub-mapa y se descarta el bloque si se
queda vacío.

`statpoint.yml` **no** se importa: pre-re ya define los niveles 1..275, los
mismos que renewal. Importarlo solo cambiaría 170 niveles por redondeo
(lv106: pre 1434 vs re 1433) sin aportar nada.

Todo se cuelga de `db/job_stats.yml`, que es el punto de entrada de la base
`JOB_STATS` entera —encadena `job_stats`, `job_aspd`, `job_exp` y
`job_basepoints`, todos `Type: JOB_STATS v4`— y deja `db/import/job_stats.yml`
el último.

## Auditoría de skills (`audit.py`)

```bash
python audit.py --repo D:/rathena -o auditoria.md
```

Responde a *¿qué skills de 3rd job funcionan de verdad bajo pre-renewal?*
Recorre `src/map/` manteniendo el estado del preprocesador (con anidamiento) y
clasifica cada línea según si se compila `siempre`, `solo_renewal` o
`solo_prere`. Luego cruza eso con las skills que los árboles importados conceden.

El ámbito es deliberado: **las skills aprendibles**, no las que la herramienta
metió en `skill_db`. Ahí no está el problema — `db/pre-re/skill_db.yml` ya trae
la definición completa de casi todas las skills de 3rd job (`RK_SONICWAVE` viene
con `MaxLevel 10`, `Type`, `Range`…). Lo que faltaba en pre-re era el **árbol**.

Resultado sobre las 735 skills aprendibles: **0 rotas**, 10 simétricas, 25 con
un refinamiento renewal que aquí no aplica, 699 implementadas, 1 data-driven.
Ver `third-job-audit.md`.

Que una skill aparezca dentro de un `#ifdef RENEWAL` **no** significa que esté
degradada: lo normal en rAthena es que pre-re la implemente en otro sitio y a su
manera. `RK_DRAGONTRAINING` se trata en `status.cpp:2397` para renewal y en
`status.cpp:4635` para pre-re, bajo `#ifndef RENEWAL_ASPD`. Por eso el informe
separa **simétrica** de **refinamiento**, y solo la fila *rota* indica un fallo
real.

## Qué NO hace

- No toca `src/`.
- No toca `db/pre-re/` ni `db/re/`.
- No importa quests de renewal (excluidas a propósito).
- No reescribe nombres de ítem dentro de bloques `Script:` (ver limitación en R9).
- No arregla las 35 skills parciales: exigiría tocar `src/`.
- No trae el sistema de 4th job ni las trait stats (POW/STA/… , `Resistance`/`MagicResistance` de mob): son sistemas enteros de renewal, no fórmulas adaptables.
- No rellena `FixedCastTime`: sin `RENEWAL_CAST` el parser ni lo lee.

## Spawns (`spawns.py`)

Los spawns no viven en las db sino en `npc/<modo>/mobs/*.txt`, así que no se
convierten: se resuelven por **configuración de NPC**. `delnpc:`
(`map.cpp:4256` → `npc_delsrcfile`, `npc.cpp:3632`) saca archivos de la cola
antes de que se carguen, y `npc/scripts_custom.conf` se importa al final, así que
llega a tiempo.

Genera `npc/renewal2prere/spawns.conf` y `prere_only_spawns.txt`, y se cablea con
un `import:` al final de `npc/scripts_custom.conf`.

La detección de colisiones es **por cobertura de mapas, no por nombre de
archivo**: `npc/pre-re/mobs/dungeons/gld_dun.txt` cubre `gld_dun01..04`, que
renewal también trae pero repartidos en archivos con otro nombre — por nombre
parecía exclusivo de pre-re y habría duplicado esos 4 mapas.

### Warps y mapflags

Se resuelven igual, con una diferencia que importa: aquí existe un directorio
**compartido** (`npc/warps/`, `npc/mapflag/`) que se carga en **los dos** modos.
Renewal está pensado para convivir con él, así que no se toca. El único choque
posible es entre el directorio exclusivo de pre-re y el de renewal:

| | solo pre-re | solo renewal | en conflicto |
|---|---|---|---|
| warps | 18 archivos | 56 | 116 mapas |
| mapflags | 4 archivos | 21 | 1 archivo |

Dos cosas que hubo que resolver, verificadas arrancando el servidor:

- **`npc/re/warps/guildcastles.txt` no se puede cargar.** Llama a
  `WoeTETimeStart()`, definida en `npc/re/other/Global_Functions.txt`, que pre-re
  no encola — da `parse_simpleexpr: unmatched ')'`. WoE:TE es una modalidad de
  renewal y pre-re ya trae sus warps de castillo, así que se excluye (constante
  `EXCLUIR_RENEWAL`) en vez de arrastrar `Global_Functions.txt` con todas sus
  dependencias renewal.
- **Los warps rescatados pueden repetir el nombre único de otro.** `sign06`
  chocaba con uno de `npc/re/warps/other/sign.txt` aunque estén en mapas
  distintos; `npc_parsename` lo renombra solo pero suelta un warning por cada
  uno. Ahora se filtran por nombre además de por mapa.

## Licencia

MIT — ver [LICENSE](LICENSE).

Esta herramienta es independiente de rAthena: lee y escribe sus archivos de
datos y cita su código fuente para justificar cada regla, pero no contiene
código de rAthena. rAthena es GPL-3.0 y conserva su propia licencia.
