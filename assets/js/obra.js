(() => {
  const obra = document.querySelector(".obra");
  for (const precio of document.querySelectorAll("[data-precio]")) {
    const valor = Number(precio.dataset.precio);
    const moneda = precio.dataset.moneda;
    if (/^[A-Z]{3}$/.test(moneda)) {
      const formato = new Intl.NumberFormat("es-MX", {
        style: "currency", currency: moneda, currencyDisplay: "narrowSymbol",
        minimumFractionDigits: Number.isInteger(valor) ? 0 : 2,
        maximumFractionDigits: 2
      });
      precio.querySelector("span").textContent = formato.format(valor);
    }
  }
  if (!obra) return;

  const principal = obra.querySelector(".obra-image");
  const miniaturas = obra.querySelectorAll(".obra-thumbs a");
  for (const foto of miniaturas) {
    foto.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      principal.src = foto.href;
      principal.alt = foto.querySelector("img").alt;
      for (const otra of miniaturas) otra.removeAttribute("aria-current");
      foto.setAttribute("aria-current", "true");
    });
  }

  const compra = obra.querySelector(".obra-purchase");
  if (compra && "ResizeObserver" in window) {
    const medirBarra = new ResizeObserver(() => {
      const alto = getComputedStyle(compra).position === "fixed" ? compra.offsetHeight : 0;
      document.documentElement.style.setProperty("--barra", alto + "px");
    });
    medirBarra.observe(compra);
  }

  // El seguimiento es opcional y nunca interviene en la navegación al pago.
  const pixel = obra.dataset.pixel;
  if (!/^\d+$/.test(pixel)) return;
  if (!window.fbq) {
    const fbq = window.fbq = function () {
      if (fbq.callMethod) fbq.callMethod.apply(fbq, arguments);
      else fbq.queue.push(arguments);
    };
    window._fbq = fbq;
    fbq.queue = [];
    fbq.push = fbq;
    fbq.loaded = true;
    fbq.version = "2.0";
    const script = document.createElement("script");
    script.async = true;
    script.src = "https://connect.facebook.net/es_LA/fbevents.js";
    document.head.appendChild(script);
  }
  window.fbq("init", pixel);

  const params = new URLSearchParams(location.search);
  const datos = {
    content_ids: [obra.dataset.obra],
    content_name: obra.querySelector("h1").textContent,
    content_type: "product"
  };
  const precio = obra.querySelector("[data-precio]");
  if (precio) {
    datos.value = Number(precio.dataset.precio);
    datos.currency = precio.dataset.moneda;
  }
  for (const key of ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "utm_id"]) {
    if (params.has(key)) datos[key] = params.get(key);
  }
  window.fbq("track", "ViewContent", datos);
  if (compra) {
    compra.querySelector("a").addEventListener("click", () => {
      window.fbq("track", "InitiateCheckout", datos);
    });
  }
})();
