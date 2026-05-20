# Arteta & Forero — Web final

One-page estática para **Arteta & Forero**, construida con una dirección editorial
sobria basada en el manual de marca: enfoque, confianza, minimalismo, paleta
marfil/verde/tinta y recursos visuales propios.

## Cómo abrirla

Es HTML estático, sin build:

```bash
python3 -m http.server 4173
# luego abrir http://127.0.0.1:4173
```

También puede abrirse con doble clic en `index.html`.

## Estructura

| Sección | Propósito |
| --- | --- |
| Hero | Posicionamiento principal: estrategia legal con visión de negocio |
| Manifiesto | Voz de marca tomada del manual |
| Enfoque | Cómo entiende la firma el derecho empresarial |
| Servicios | Áreas de práctica presentadas con criterio comercial |
| Método | Diagnóstico, estrategia y ejecución |
| Equipo y red | Modelo de trabajo sin inventar retratos ni bios específicas |
| Criterio legal | Bloque editorial de autoridad |
| Contacto | CTA principal para agendar consulta |

## Diseño

- Paleta del manual: `#1B3521`, `#211F20`, `#FFFDF4`, `#DDD9C5`,
  `#9FB5BB`, `#B6B2CE`.
- Tipografía: EB Garamond para titulares y Geist como sans complementaria.
- Imágenes generadas en `assets/images/`, sin rostros ficticios ni stock externo.
- Preloader con el monograma oficial de Arteta & Forero.

## Tech

- HTML5 semántico
- CSS moderno (`grid`, `clamp()`, custom properties, `text-wrap: balance`)
- JS vanilla para preloader, sticky nav, reveal-on-scroll y contadores si se usan
- Sin frameworks, trackers ni dependencias de build
