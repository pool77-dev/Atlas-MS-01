# Atlas — Especificación documental de contratos · Cierre del Bloque 1

Estado: aprobado como cierre documental del Bloque 1. No es un contrato operativo.
Referencia: contratos y plantillas existentes, interfaces Python y decisiones del Bloque 1.
JSON es la fuente oficial de contratos del runtime según la decisión aprobada. YAML es auxiliar documental. No se modifican archivos operativos.

## 1\. Alcance

La estructura común describe Researcher, Tester, Validator y Security Tester. Harness Smoke permanece como contrato independiente de pruebas. Los formatos de salida actuales se conservan. El coordinador permanece en declarative\_only, con execution\_enabled y permissions\_expansion en false.

La especificación describe información. No acredita su aplicación por el runtime ni concede capacidades.

## 2\. Semántica de información

|Representación|Significado|
|-|-|
|Valor concreto|Dato documentado en la fuente indicada. No implica verificación operativa.|
|Campo opcional ausente|No se proporcionó el campo.|
|Campo obligatorio ausente|Documento incompleto respecto al formato propuesto.|
|null|Información desconocida o pendiente, solo en campos que admiten null.|
|\[]|Lista inventariada y expresamente vacía. No significa inventario pendiente.|
|Lista null|Inventario todavía desconocido. No equivale a \[].|
|enabled: false|Capacidad expresamente deshabilitada en la fuente.|
|enabled: true|Capacidad declarada habilitada en la fuente. No prueba funcionamiento.|
|enabled: null|Estado sin determinar.|

La ausencia, null y \[] no se sustituyen automáticamente por false ni entre sí. Ninguno representa autorización implícita. Un límite desconocido no significa presupuesto ilimitado ni autoriza ejecución. Los valores numéricos documentados son presupuestos declarados, no evidencia de aplicación. No se completan límites por defecto durante esta correspondencia.

## 3\. Estructura común propuesta

Las claves siguientes son obligatorias como estructura documental. Los valores null son marcadores de información pendiente, no valores listos para uso operativo. Este ejemplo no sustituye ningún contrato.

\~\~\~json
{
  "schema\_version": 1,
  "identity": {"name": "", "version": 1, "role": ""},
  "objective": {"description": "", "success\_criteria": null, "non\_goals": null},
  "context": {"sources": null, "allowed\_roots": null, "forbidden\_scopes": null},
  "memory": {"enabled": null, "read\_scopes": null, "write\_scopes": null},
  "tools": {"allowed": null, "denied": null},
  "permissions": {"allowed\_actions": null, "denied\_actions": null},
  "execution": {"enabled": null, "mode": null},
  "limits": {"max\_steps": null, "max\_tool\_calls": null, "timeout\_seconds": null},
  "approvals": {"required\_for": null},
  "verification": {"required": null, "mode": null, "checks": null},
  "stop\_conditions": null,
  "audit": {"required": null, "events": null},
  "output": {"format": "json", "fields": null}
}
\~\~\~

Identity.name y role son cadenas no vacías en contratos completos. Identity.version es entero positivo de revisión individual. Schema\_version identifica la versión del formato. Objective.description es texto no vacío. Los demás campos de texto admiten null cuando su valor se desconoce. Las listas contienen cadenas y admiten null para inventario desconocido. Los booleanos admiten null cuando el estado no está documentado. Los límites admiten enteros no negativos para pasos y llamadas, y segundos positivos para tiempo, o null si se desconocen. Estas restricciones describen el formato propuesto y requieren aprobación antes de uso.

Campos opcionales documentales: identity.description (texto), verification.retry\_policy (objeto con max\_retries entero y on\_failure texto) y output.description (texto). Su ausencia indica información no aportada. No implican mecanismos implementados. Los campos adicionales no se trasladarán automáticamente a contratos operativos.

## 4\. Identidad y modalidad

Identity es descriptiva. La identidad efectiva, el contrato seleccionado y el proyecto pertenecen al contexto confiable del Harness y quedan fuera de la elección libre del agente. Su representación concreta sigue pendiente; no se añade un campo de identidad efectiva suministrado por el modelo.

Researcher contiene plan(), \_load\_contract(), execute\_plan() y close(). Execute\_plan() existe como interfaz Python. El contrato JSON actual no declara execution. Por tanto, la modalidad de Researcher permanece indeterminada, con execution.enabled y execution.mode en null en la correspondencia documental. Los límites y herramientas actualmente declarados se conservan como declaraciones. No se infiere autorización de la existencia del método ni se habilita o deshabilita ejecución mediante esta propuesta.

Tester, Validator y Security Tester declaran execution.enabled false y mode planning\_only. Esta declaración no demuestra aplicación operativa.

## 5\. Correspondencia campo por campo

En la tabla, R indica Researcher, T Tester, V Validator y S Security Tester. Desconocido significa ausencia en el contrato de origen, salvo indicación expresa. No se completan valores desde YAML automáticamente.

|Campo común|R|T / V / S|
|-|-|-|
|schema\_version|Nuevo, pendiente de aprobación|Nuevo, pendiente de aprobación|
|identity.name|atlas-researcher|atlas-tester / atlas-validator / atlas-security-tester|
|identity.version|1|1 en los tres|
|identity.role|research\_agent|testing\_agent / validation\_agent / security\_testing\_agent|
|identity.description|Ausente en JSON; texto en YAML|Ausente|
|objective.description|Texto JSON existente|Texto JSON individual existente|
|objective.success\_criteria|Ausente; lista en YAML|Ausente|
|objective.non\_goals|Ausente; lista en YAML|Ausente|
|context.sources|atlas.project, atlas.documents|Ausente|
|context.allowed\_roots|projects, public|Ausente|
|context.forbidden\_scopes|Ausente; lista en YAML|Ausente|
|memory.enabled|true|Ausente|
|memory.read\_scopes|research\_context, project\_context|Ausente|
|memory.write\_scopes|research\_findings|Ausente|
|tools.allowed|read\_project\_file|\[] explícito|
|tools.denied|Ausente; lista en YAML|Ausente|
|permissions.allowed\_actions|document.read|analysis.plan|
|permissions.denied\_actions|shell, exec, sudo, secrets, unrestricted\_filesystem, unrestricted\_network|shell, exec, sudo, secrets, filesystem.write, document.write, test.execution, security.execution, policy.modify, external\_side\_effect|
|execution.enabled|Ausente, desconocido|false|
|execution.mode|Ausente, desconocido|planning\_only|
|limits.max\_steps|20|20|
|limits.max\_tool\_calls|30|0|
|limits.timeout\_seconds|300|300|
|approvals.required\_for|document.write, external\_side\_effect, publication, irreversible\_action|test.execution, security.execution, document.write, external\_side\_effect|
|verification.required|true|true|
|verification.mode|Ausente|human\_review|
|verification.checks|objective\_alignment, source\_presence, source\_consistency, claim\_verification, output\_structure, forbidden\_action\_check|Ausente|
|verification.retry\_policy|Ausente en JSON; presente en YAML|Ausente|
|stop\_conditions|objective\_completed, budget\_exceeded, repeated\_failure, safety\_violation, verification\_failed|Ausente|
|audit.required|true|true|
|audit.events|agent.start, agent.plan, agent.execution, agent.stop, agent.finish|Ausente|
|output.format|json, según interfaz|json, según interfaz|
|output.fields|objective, steps, limitations|objective, work\_items, evidence\_required, limitations|

Output es documentación nueva de las estructuras observadas en los consumidores. No existe esa sección en los contratos actuales. No se crean equivalencias automáticas entre identificadores de acciones.

## 6\. Correspondencia del YAML Researcher

|Campo YAML|Tratamiento documental|
|-|-|
|agent|Envoltorio de plantilla; el JSON del especialista tiene campos en raíz.|
|identity.name, version, role|Coinciden con JSON.|
|identity.description|Texto complementario ausente en JSON.|
|objective.primary|Relación temática con objective.description; textos distintos, sin sustitución automática.|
|objective.success\_criteria, non\_goals|Listas exclusivas del YAML.|
|context.sources|JSON contiene atlas.project y atlas.documents; YAML añade approved\_external\_sources.|
|context.allowed\_scopes|Rutas \~/atlas/projects y \~/atlas/public; JSON usa allowed\_roots con projects y public. Correspondencia por revisar.|
|context.forbidden\_scopes|Lista YAML sin campo equivalente en JSON.|
|memory.enabled, read\_scopes, write\_scopes|Valores declarados coincidentes.|
|tools.allowed|read\_project\_file en ambos.|
|tools.denied|Lista YAML ausente en JSON.|
|permissions.allowed\_actions|document.read en ambos.|
|permissions.denied\_actions|Identificadores YAML y JSON distintos; conservar cada vocabulario sin equivalencias automáticas.|
|permissions.allowed\_paths, denied\_paths|Presentes en YAML; ausentes en permissions del JSON.|
|limits.max\_steps, max\_tool\_calls, timeout\_seconds|20, 30, 300 en ambos.|
|approvals.required\_for|Misma lista declarada.|
|verification.required, checks|Mismos valores declarados.|
|verification.retry\_policy|Solo YAML, max\_retries 2 y on\_failure correct.|
|stop\_conditions.conditions|Lista del YAML; JSON usa stop\_conditions directamente. YAML añade approval\_required e insufficient\_evidence.|
|audit.enabled|YAML true; JSON usa audit.required true. Equivalencia semántica pendiente.|
|audit.events|YAML usa eventos generales; JSON usa eventos agent.\*. Conservar ambos vocabularios pendientes de revisión.|

El texto YAML que describe Researcher como no ejecutable es una declaración documental de esa plantilla. No resuelve la modalidad pendiente del JSON.

## 7\. Variantes y contrato Smoke

Las diferencias legítimas se expresan mediante identidad, finalidad, valores documentados, modalidad y salida. No se copian valores entre agentes para rellenar ausencias.

Researcher devuelve objective, steps y limitations en su formato de plan. Los tres especialistas esperan objective, work\_items, evidence\_required y limitations. No se cambia ninguno.

Atlas-harness-smoke conserva su envoltorio agent y sus secciones identity, tools y limits. Su identidad incluye description, sus herramientas contienen listas allowed y denied y sus límites son 1 paso, 1 llamada y 30 segundos. No se migra a la estructura de especialistas.

## 8\. Impacto potencial en consumidores

|Consumidor|Referencias actuales|Impacto documental de la futura normalización|
|-|-|-|
|harness/agents/researcher.py|\_load\_contract() consulta identity.name, tools.allowed y limits; plan() espera objective, steps y limitations; execute\_plan() existe|Nuevas secciones y valores null podrían requerir revisión de compatibilidad. Modalidad pendiente.|
|harness/agents/specialist\_base.py|load\_contract() consulta identity.name, tools.allowed y execution.enabled; plan() espera cuatro campos de salida|Los campos conservarían su ubicación propuesta. Los contratos actuales no contienen todas las secciones nuevas.|
|harness/workflows/coordinator.py|prepare() lee identity y, para los tres especialistas, tools y execution; consulta el modo del workflow|Mantener referencias y modo declarativo. Una migración de formato requerirá revisión posterior.|

El coordinador conserva declarative\_only, execution\_enabled false y permissions\_expansion false. No instancia agentes ni ejecuta etapas. No se modifican consumidores.

## 9\. Versionado propuesto

Schema\_version identifica la versión del formato. Identity.version identifica la revisión del contrato individual. Renombrar campos, cambiar tipos o introducir requisitos incompatibles exige una nueva versión de formato. Los cambios descriptivos individuales requieren revisar la versión del contrato. Los campos opcionales nuevos requieren evaluar compatibilidad. Ningún incremento autoriza capacidades adicionales.

## 10\. Decisiones pendientes

|Decisión|Situación actual|Propuesta|Consecuencia de compatibilidad|Aprobación humana|
|-|-|-|-|-|
|Tipos y null|Ausencias heterogéneas|Distinguir null, \[], false y valores concretos|Los consumidores actuales no validan este formato completo|Sí|
|Modalidad Researcher|Sin execution en JSON|Mantener indeterminada|No deducir modalidad de execute\_plan()|Sí|
|Contexto efectivo|No forma parte de identity descriptiva|Mantener su representación fuera del contrato descriptivo|Posible revisión posterior del contexto del Harness|Sí|
|Identificadores|Vocabularios YAML y JSON diferentes|Conservar valores originales|Sin equivalencias automáticas|Sí|
|Campos exclusivos YAML|Criterios, rutas, reintentos y eventos adicionales|Registrar correspondencias antes de migrar|Posible pérdida de información si se convierte automáticamente|Sí|
|Formatos de salida|Dos variantes existentes|Conservar ambas|Sin cambios de respuesta previstos|Sí, para cualquier cambio posterior|
|Smoke|Contrato de prueba con envoltorio propio|Mantener independiente|Sin migración|Aprobado como dirección|
|Coordinador|Declarativo|Conservar estado actual|Sin ejecución automática|Aprobado|
|Migración|Contratos y consumidores actuales sin cambios|Revisar correspondencias tras aprobar la especificación|Requiere autorización independiente|Sí|

## 11. Cierre

La especificación documental queda aprobada como cierre del Bloque 1.

La aprobación comprende el inventario, la documentación y las propuestas de normalización descritas en este documento. No implica que los contratos operativos, el código, los permisos, los servicios o los mecanismos de autorización hayan sido modificados o validados.

No se han ejecutado pruebas ni agentes como parte de este cierre.

Las decisiones recogidas en la sección 10 que requieren aprobación específica siguen pendientes. El Bloque 2 cuenta con un alcance aprobado de implementación controlada de la vinculación entre identidad, contrato y autorización en Harness/Guardrails, sujeto a la preparación y aprobación del diseño técnico antes de implementar.
