# Publicar una obra para una campaña

Cada pieza conserva la dirección que Jekyll genera a partir del nombre de su archivo en `_portfolio/`. Para editarla, conserva el nombre del archivo y modifica su cabecera YAML entre las líneas `---`. Mantén el identificador del certificado.

| Campo | Qué registrar |
| --- | --- |
| `estado_comercial` | `disponible`, `reservada`, `vendida` o `no_en_venta`. Una obra nueva sin estado queda fuera de venta. |
| `precio` | Importe total en unidades de la moneda, positivo y con hasta dos decimales. Escríbelo como número, sin comillas, signo de pesos ni separador de millares. Usa punto decimal. |
| `moneda` | Código de tres letras. Por defecto se usa `MXN`. |
| `url_pago` | Enlace HTTPS de cobro generado para esa pieza en Mercado Pago, entre comillas. |
| `entrega` | Condiciones reales de entrega, cobertura, plazos y gastos incluidos en el precio. |
| `fotos_adicionales` | Lista opcional. Cada elemento lleva `imagen` con el nombre del archivo de `assets/img/` y `alt` con una descripción de la vista. |

La fotografía principal sigue en `imagen_principal`. El registro de autenticidad busca la obra por `certificado_id` y lee su disponibilidad. El campo `estado` del certificado describe la autenticidad.

## La obra en tu vida

En la cabecera de cada ficha, añade dos entradas a `escenas`. Puedes tomar como guía la ficha de *Mi Lugar Seguro*. Describe para qué tendría alguien esta pintura en particular. Imagina un momento cotidiano y un recuerdo o gesto que pueda compartir con otra persona. Evita repetir la ficha técnica.

Cada entrada contiene `para` (el título en infinitivo, sin la palabra «Para»), `texto`, `imagen` (nombre sin extensión del WebP en `assets/img/escenas/`) y `alt` (descripción de lo visible). La `dedicatoria` es opcional y la plantilla añade las comillas. Usa ilustraciones horizontales de 756 × 504 px. Revisa la atribución de las ilustraciones si cambia su procedencia.

Para mostrar la foto original en una pared, añade `cuadro: true` a esa escena y define la posición, el ancho y la proporción de la pintura en `.obra-escena__cuadro--nombre-de-imagen` en `_includes/obra-escenas.css`. Comprueba el encuadre en celular y escritorio. La plantilla omite la sección cuando aún no hay escenas.

## Antes de activar un anuncio

1. Genera un enlace específico para la pieza. Comprueba el destinatario, la obra, la moneda, el importe y la vigencia en Mercado Pago. Para piezas únicas, limita el número de cobros desde el proveedor cuando esté disponible.
2. Completa los campos de la ficha. «Comprar esta obra» requiere disponibilidad, importe y enlace válido. Sin precio, la pieza disponible indica «Precio por confirmar» y ofrece «Consultar precio». Con precio pero sin enlace válido, muestra «Consultar compra». Las consultas abren un correo dirigido a `email_ventas` de `_config.yml`. La ficha y el portafolio ocultan el precio en los otros estados. El portafolio conserva las piezas vendidas.
3. Compila con `jekyll build` y revisa la ficha y el certificado. La validación de `_includes/mercado-pago.html` admite los enlaces cortos de `mpago.la`, los de `link.mercadopago.com.mx`, la ruta `/payment-link/` en `mercadopago.com.mx` con o sin `www`, y la redirección mexicana `/checkout/v1/redirect?pref_id=` en `www.mercadopago.com.mx`. Usa el enlace original con un identificador simple, sin parámetros añadidos. Solo se comprueba el formato. Verifica manualmente el destino y el importe antes de publicar.
4. Tras autorizar y publicar los cambios, usa como destino del anuncio la URL de la ficha. Para Mi Lugar Seguro, la ruta es `/obra/mi-lugar-seguro/`. Añade ahí los parámetros UTM de la campaña. El enlace de pago se conserva intacto.
5. Para reservar o retirar una pieza, desactiva también su enlace en Mercado Pago. Un sitio estático no puede invalidar enlaces ya compartidos ni impedir dos pagos simultáneos. Después de confirmar el cobro en Mercado Pago, cambia el estado a `vendida`, retira el enlace, recompila y publica la actualización. Conserva la ficha y el registro.

## Medición y confirmación

La ficha genera los eventos locales `ViewContent` al abrirse e `InitiateCheckout` solo al pulsar el enlace de Mercado Pago. Las consultas por correo no inician un pago. Los eventos se emiten en el navegador sin guardar ni transmitir datos a terceros. La ruta canónica identifica la obra. Ambos eventos incluyen el título, el importe y la moneda cuando hay precio, y los parámetros presentes entre `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, `utm_term` y `utm_id`. No incluyas información personal en las URL.

Mercado Pago confirma el pago. Nanitre no recoge datos de tarjeta, no interpreta parámetros de retorno como comprobantes y no emite `Purchase` desde el navegador.

### Futuro Checkout Pro

Mantén la presentación en `_includes/venta.html` y sustituye la resolución del enlace por un servicio de servidor que cree la preferencia desde el catálogo autorizado. Asocia una referencia de pedido a la ruta de la obra, el importe y la moneda. Guarda las credenciales fuera del sitio estático.

El servidor deberá validar la firma del webhook, consultar el pago directamente a Mercado Pago y comprobar estado aprobado, cuenta receptora, referencia, moneda e importe. Procesa cada identificador de pago una sola vez. Solo entonces actualiza la disponibilidad y registra `Purchase`, con un identificador de evento estable para evitar duplicados.

## Prueba local

Ejecuta `python _tests/comercio.py` desde la raíz con Jekyll, Python 3, Playwright para Python y Chromium instalados. La prueba compila una copia temporal con obras de ensayo, intercepta la navegación y comprueba los eventos en memoria. No realiza cobros ni envía datos externos.
