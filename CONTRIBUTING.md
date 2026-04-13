# Cómo Contribuir

## Cómo reportar un bug

- Abrir un issue en GitHub.
- Incluir: versión de Docker, sistema operativo, output completo del error.
- Incluir pasos exactos para reproducirlo.

## Cómo proponer una mejora

- Abrir un issue antes de hacer el PR.
- Describir el problema que resuelve.

## Cómo hacer un Pull Request

1. Fork del repo.
2. `git checkout -b feature/nombre-descriptivo`.
3. Hacer cambios.
4. `make test && make lint` deben pasar.
5. `git commit` usando conventional commits: `feat:`, `fix:`, `docs:`, `test:`, `chore:`.
6. Abrir PR con descripción de qué cambia y por qué.
7. El CI debe pasar antes de pedir review.

## Lo que NO aceptamos

- Cambios que introduzcan APIs de pago.
- Código nuevo sin tests.
- Dependencias sin justificación en el PR.
