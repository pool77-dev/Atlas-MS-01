# Atlas Architecture

## Purpose

Atlas is the central local AI infrastructure platform running on MS-01.

Its purpose is to provide a secure, modular, portable and reproducible foundation for multiple independent AI/data projects.

## Core principles

1. Security by design.
2. Guardrails from the beginning.
3. Projects remain independently deployable.
4. Infrastructure is separated from project code.
5. AI runtimes and models are replaceable.
6. Data is separated from application code.
7. Services communicate through explicit interfaces.
8. Secrets never belong in Git.
9. Infrastructure changes are documented and versioned.
10. Hardware must remain replaceable.
11. Prefer simplicity when it does not compromise security or capability.
12. Every important change must be verifiable and reversible.

## Logical architecture

```text
                         ATLAS
                           |
        +------------------+------------------+
        |                  |                  |
 Infrastructure         Services           Security
        |                  |                  |
        +------------------+------------------+
                           |
                       Data Layer
                           |
                     AI Runtime Layer
                           |
                       Guardrails
                           |
                         Agents
                           |
              +------------+------------+
              |                         |
        Escudo Digital             Analytics

```
