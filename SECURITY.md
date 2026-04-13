# Security

## Alcance

- El proyecto procesa PDFs que pueden contener contenido malicioso.
- Los endpoints no tienen autenticación por defecto.
- Diseñado para uso local o red privada, NO para exposición pública.

## Cómo reportar una vulnerabilidad

- NO abrir un issue público.
- Enviar email a [YOUR_EMAIL] con asunto [SECURITY].
- Incluir descripción, pasos para reproducir e impacto.
- Respuesta en máximo 72 horas.

## Riesgos conocidos para producción

- Agregar autenticación antes de deployar en red pública.
- Validar tipo MIME real del archivo, no solo extensión.
- Los PDFs se almacenan sin cifrado en disco.
