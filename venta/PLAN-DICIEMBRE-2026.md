# Plan de venta · diciembre de 2026

Corte: 24-dic-2026. Sustituye el orden de lanzamiento y el dato de la tienda de los documentos de
septiembre y octubre. La tarifa ratificada no cambia.

## 1 · Lo que se comprobó en la tienda

La cuenta de Gumroad conectada es **<https://sberriozabal.gumroad.com>**, en euros. A 24-dic tiene
diez borradores de libros y recetarios, ningún producto publicado, ninguna skill, cero visitas y
cero ventas. El escaparate enlazaba a `cabina.gumroad.com`, que no es la dirección de esa cuenta.
Las notas de septiembre que daban por dados de alta los quince productos se apoyaban en una
confirmación manual que la fábrica no pudo verificar: **en la cuenta conectada no están**.

Consecuencia: los meses sin ventas no miden ni el precio ni el producto. No había nada que comprar
en la tienda conectada.

## 2 · Lo que se vende ahora

27 productos sueltos. Quince de septiembre, el Kit de operación de octubre y once nuevos:

| Producto | Precio | Razón |
|---|---|---|
| Control del local (4 skills) | 149 € | Tres veces la suelta, como CABINA CORE |
| Fábrica de skills (8) | 99 € | Hay un comparable directo a 49 USD con una sola skill |
| PROJECT MAKER MAGIC (plugin) | 99 € | 12 skills y 2 agentes en un solo flujo |
| De PDF a audiolibro | 79 € | Entrega material de producción, no solo análisis |
| Inventario · Caja · No-shows · Vinos | 49 € cada una | Tarifa de la suelta |
| Prompt Creator (ES y EN) · Escritura · Informe ejecutivo | 49 € cada una | Tarifa de la suelta |

Los once precios nuevos son **propuesta** hasta que el titular los confirme. La ficha, la portada y
el zip de cada uno están en `zeus-entrega` (privado): `catalogo.json`, `portadas/` y `zips/`.

**Señal de mercado a vigilar.** Packs comparables vistos el 24-dic: 26 skills a 59 USD, 30 a 39 USD,
50 a 19 USD, 50 de consultoría a 27,30 USD. La suelta de 49 € está en la parte alta. Si en catorce
días con visitas no hay ventas, se prueba un descuento de lanzamiento por enlace antes de tocar la
tarifa.

## 3 · Canales, por rapidez

| Orden | Canal | Qué va ahí | Condiciones vistas | Estado |
|---|---|---|---|---|
| 1 | **Gumroad** | Todo | 10 % + 0,50 USD y procesamiento; gestiona el IVA | Alta por tandas: máximo diez productos cada 24 horas |
| 2 | **GitHub** `octava-skills` | Fichas, dos skills gratis y enlace a la tienda | Gratis. GitHub no cobra por ti | PR listo; se fusiona al publicar en Gumroad |
| 3 | **Hotmart** | Packs de 79 a 249 € | 9,9 % + fijo; paga en pesos por SPEI | Requiere cuenta del titular |
| 4 | **SkillHQ** | Sueltas de 49 € | 20 %; tope 50 €; PayPal | Requiere cuenta del titular |
| 5 | **Agensi** | Sueltas | 30 %; México cobraría en USDC | Después |
| 6 | **Directorio de Anthropic** | Solo el plugin gratuito | Sin venta; repositorio público | Después de fusionar |
| — | Etsy, AppSumo, Lemon Squeezy | — | Etsy prohíbe packs de prompts, AppSumo rompe el precio, Lemon Squeezy cierra | No |

Las condiciones salen de búsquedas sobre las webs oficiales, no de leer cada página completa: se
confirman al darse de alta.

## 4 · Amazon

- **Una skill no se puede vender en Amazon como archivo.** La tienda de libros (KDP) vende libros, y
  AWS Marketplace pide software o servicios desplegables y un vendedor de un país admitido. No se ha
  podido confirmar si México y España están en esa lista.
- **Lo que sí funciona es KDP con libros.** Desde el 7-jul-2026 la regalía del 70 % llega a
  12,99 USD en Amazon.com (antes 9,99). En México, de 34,99 a 199,99 MXN.
- **Orden:** primero los libros que ya existen como borradores en Gumroad; después un manual por
  línea (control del local, cobro, DJ) que enseñe el método y remita a la skill.
- **Dos reglas:** declarar el contenido generado con IA al publicar, y no entrar en KDP Select si el
  mismo libro electrónico se vende también en Gumroad, porque exige exclusividad digital
  `[confirmar en KDP al darse de alta]`.

## 5 · Lo que no se vende

- Las skills hechas para el puesto actual del titular: llevan datos y procedimientos de un tercero.
- Las internas de OCTAVA: son el método, no el catálogo.
- `valoracion-lote-vino-inversion`: borrador, toca inversión.
- `receta-a-video`: promete voz neural y el script usa otra; se corrige antes.
- Las de terceros instaladas en la misma cuenta.
