# Atlas — Contrato de seguridad del intermediario MCP de Graphify

- Estado: PROPUESTA PARA REVISION
- Version: 1.0
- Fecha: 2026-12-06
- Proyecto: Atlas
- Componente: Atlas Graphify MCP Bridge

## 1. Objetivo

Crear un intermediario MCP propio de Atlas entre los clientes autorizados
(por ejemplo, Codex) y el servidor MCP original de Graphify.

El intermediario será una frontera de seguridad obligatoria. Los clientes
no podrán conectarse directamente al MCP original ni elegir qué grafo carga.

## 2. Arquitectura

Cliente autorizado
    -> Atlas Graphify MCP Bridge
        -> Policy / validación
        -> Cliente MCP persistente
            -> Graphify MCP original
                -> Grafo exclusivo de Atlas

Atlas controla la autorización. Graphify proporciona consultas sobre el grafo.
El intermediario no concede permisos de ejecución ni acceso general al sistema.

## 3. Grafo autorizado

Grafo único de esta instancia:

Ruta en el host:
  /home/atlas/atlas/graphify-out/graph.json

Ruta dentro del aislamiento:
  /graph/graph.json

El proceso Graphify se iniciará con esa ruta fija.

Reglas:
- El cliente externo no puede seleccionar ni cambiar el grafo.
- project_path no forma parte del contrato público.
- Cualquier argumento project_path recibido se rechazará.
- No se aceptará una ruta alternativa, aunque apunte a otro directorio
  dentro del repositorio Atlas.
- El intermediario no descubrirá ni recorrerá otros proyectos.
- El grafo se montará en solo lectura.

## 4. Lista blanca de herramientas

Se autoriza inicialmente exclusivamente la exposición de estas herramientas:

1. query_graph
2. affected
3. get_node
4. get_section
5. get_neighbors
6. get_community
7. god_nodes
8. graph_stats
9. shortest_path
10. import_cycles

La lista real se comprobará contra las herramientas anunciadas por la
versión instalada de Graphify. Si falta alguna, no se inventará ni se
sustituirá automáticamente por otra.

## 5. Herramientas bloqueadas

No se expondrán:

- list_prs
- get_pr_impact
- triage_prs

Motivo: estas funciones incorporan operaciones relacionadas con GitHub,
repositorios, pull requests o acceso externo que quedan fuera del objetivo
de este servidor local de consulta.

Cualquier herramienta no incluida expresamente en la lista blanca se
considerará no autorizada por defecto.

## 6. Validación de llamadas

Antes de reenviar una llamada, el intermediario deberá:

1. Comprobar que la herramienta está en la lista blanca.
2. Comprobar que los argumentos cumplen el esquema permitido.
3. Rechazar argumentos desconocidos o no autorizados.
4. Rechazar expresamente cualquier presencia de project_path.
5. Aplicar límites de tamaño y tiempo de ejecución.
6. Reenviar únicamente los argumentos validados.
7. Convertir los fallos internos en respuestas MCP controladas.

No se permitirán:
- Selección dinámica de grafos.
- Rutas de archivos proporcionadas por el cliente.
- Ejecución de comandos de sistema.
- Escritura o modificación del grafo.
- Acceso a herramientas GitHub desde este servidor.

Los rechazos no se convertirán en llamadas alternativas ni se ignorarán
silenciosamente.

## 7. Conexión y ciclo de vida

El intermediario actuará como cliente MCP de Graphify y como servidor MCP
frente al cliente externo.

Durante cada sesión:
- Abrirá una conexión interna con Graphify.
- Inicializará el cliente MCP.
- Comprobará las herramientas disponibles.
- Mantendrá viva la conexión durante toda la sesión externa.
- Reutilizará esa sesión para las llamadas autorizadas.
- Cerrará ordenadamente los recursos al terminar la sesión.

Si Graphify deja de responder:
- No se permitirá eludir el intermediario.
- Se devolverá un error controlado.
- Se registrará el fallo.
- Se intentará recuperar la conexión conforme a la política de reintentos.
- No se expondrá una conexión parcial como si estuviera saludable.

Los fallos del intermediario no deberán derribar el resto de Atlas.

## 8. Aislamiento

El proceso Graphify y el intermediario se ejecutarán bajo aislamiento
Bubblewrap, con estas restricciones:

- Grafo montado en solo lectura.
- Sin acceso a los directorios de otros proyectos.
- Sin acceso a los archivos personales de FamiliaLS.
- Sin acceso a secretos del host.
- Sin privilegios sudo.
- Sin acceso de escritura al repositorio Atlas.
- Sin red en el proceso aislado.
- Directorios temporales limitados a /tmp.

El aislamiento deberá verificarse mediante pruebas reales. La configuración
declarada no se considerará prueba suficiente por sí sola.

## 9. Auditoría

Ubicación de los registros:

  ~/atlas/security/audit/logs/

Formato:
- JSON Lines (JSONL).
- Un evento por línea.
- Codificación UTF-8.
- Timestamps UTC en formato ISO 8601.

Campos mínimos previstos:

- timestamp
- component
- event
- session_id
- request_id
- tool
- decision
- reason
- duration_ms
- outcome

Eventos que deben registrarse:
- Inicio y cierre de sesión.
- Inicialización y cierre de Graphify.
- Herramienta autorizada.
- Herramienta rechazada.
- Parámetro project_path rechazado.
- Error de validación.
- Timeout.
- Pérdida o recuperación de conexión.
- Fallo de salud del proceso.

Privacidad:
- No registrar contraseñas, tokens, claves ni secretos.
- No registrar el contenido completo de las consultas del usuario.
- No registrar argumentos completos de herramientas por defecto.
- No registrar contenido completo de resultados del grafo.
- Registrar únicamente los metadatos necesarios para auditoría.

Los registros deberán tener permisos restrictivos y no estarán disponibles
para el proceso Graphify en modo escritura.

## 10. Límites operativos

Valores iniciales propuestos, sujetos a validación durante las pruebas:

- Una sesión Graphify persistente por instancia del intermediario.
- Timeout de inicialización: 30 segundos.
- Timeout por llamada: 60 segundos.
- Máximo de 3 intentos de recuperación consecutivos.
- Espera progresiva entre reintentos.
- Sin reintentos ilimitados.
- Sin duplicar llamadas que puedan producir efectos no verificados.

Si se alcanza el límite de recuperación, la instancia quedará marcada como
degradada o no disponible. El resto de Atlas continuará funcionando.

## 11. Pruebas de aceptación obligatorias

A. Consulta válida:
   Una herramienta autorizada devuelve un resultado coherente con Graphify.

B. Herramienta no autorizada:
   La llamada se rechaza mediante una respuesta MCP controlada.

C. Manipulación de project_path:
   La llamada se rechaza y el intento queda auditado.
   El valor proporcionado nunca llega a Graphify.

D. Herramienta GitHub:
   No aparece en la lista de herramientas pública y no puede invocarse.

E. Aislamiento de archivos:
   No se puede leer otro proyecto ni modificar el grafo.

F. Aislamiento de red:
   El proceso aislado no puede establecer conexiones de red.

G. Persistencia:
   Varias llamadas dentro de una sesión reutilizan la conexión MCP interna.

H. Caída de Graphify:
   Se produce un error controlado y el intermediario no derriba Atlas.

I. Recuperación:
   La instancia puede recuperar la conexión sin reiniciar el resto de Atlas.

J. Auditoría:
   Los eventos relevantes aparecen en JSONL sin secretos ni contenido
   sensible innecesario.

## 12. Reutilización por proyecto

Este contrato define la instancia de Atlas.

La implementación común podrá reutilizarse en otros proyectos, pero cada
proyecto tendrá:
- Su propio grafo Graphify.
- Su propia instancia MCP aislada.
- Su propia configuración fija.
- Su propio ámbito de permisos y auditoría.

No se permitirá que una instancia cambie de proyecto durante una sesión.

Atlas centralizará la autorización entre agentes y proyectos.

## 13. Fuera de alcance

Este componente no:
- Ejecuta cambios en código.
- Modifica grafos.
- Ejecuta comandos de shell.
- Administra GitHub.
- Autoriza por sí mismo a agentes.
- Sustituye el sistema global de políticas y guardrails de Atlas.

## 14. Condición para integrar con Codex

Codex no se conectará al MCP original de Graphify.

La integración solo se autorizará cuando todas las pruebas de aceptación
de este contrato se hayan superado y el resultado haya sido revisado.
