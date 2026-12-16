/* SGR Móvil v3.2: instalación de la app, aviso sin conexión y carga de
   evidencias con la cámara (las fotos grandes se achican antes de enviarse). */
(function () {
  'use strict';
  var cuerpo = document.body;

  // 1) Service worker: hace instalable la app (requiere HTTPS o localhost).
  if ('serviceWorker' in navigator && window.isSecureContext && cuerpo.dataset.sw) {
    navigator.serviceWorker.register(cuerpo.dataset.sw, { scope: cuerpo.dataset.alcance }).catch(function () {});
  }

  // 2) Botón "Instalar" (Android / Chrome / Edge).
  var botonInstalar = document.querySelector('[data-instalar]');
  var aviso = null;
  window.addEventListener('beforeinstallprompt', function (evento) {
    evento.preventDefault();
    aviso = evento;
    if (botonInstalar) botonInstalar.hidden = false;
  });
  if (botonInstalar) {
    botonInstalar.addEventListener('click', function () {
      if (!aviso) return;
      aviso.prompt();
      aviso.userChoice.finally(function () { aviso = null; botonInstalar.hidden = true; });
    });
  }

  // 3) Aviso cuando el teléfono pierde la señal.
  var barra = document.querySelector('[data-offline]');
  function revisarConexion() { if (barra) barra.hidden = navigator.onLine; }
  window.addEventListener('online', revisarConexion);
  window.addEventListener('offline', revisarConexion);
  revisarConexion();

  // 4) Evidencias: foto o archivo, vista previa, achicar y enviar.
  var form = document.querySelector('[data-form-evidencia]');
  if (!form) return;
  var maxBytes = (parseInt(form.dataset.maxMb, 10) || 5) * 1024 * 1024;
  var camara = form.querySelector('[data-archivo]');
  var otro = form.querySelector('[data-archivo-alt]');
  var previa = form.querySelector('[data-previa]');
  var previaImg = form.querySelector('[data-previa-img]');
  var previaNombre = form.querySelector('[data-previa-nombre]');
  var enviar = form.querySelector('[data-enviar]');
  var elegido = null;

  function achicar(archivo) {
    // Fotos JPG/PNG de más de 1,5 MB: se reducen a 1600 px de lado mayor (JPG 85 %).
    if (!/^image\/(jpeg|png)$/.test(archivo.type) || archivo.size <= 1.5 * 1024 * 1024 || !window.createImageBitmap) {
      return Promise.resolve(archivo);
    }
    return createImageBitmap(archivo).then(function (imagen) {
      var escala = Math.min(1, 1600 / Math.max(imagen.width, imagen.height));
      var lienzo = document.createElement('canvas');
      lienzo.width = Math.round(imagen.width * escala);
      lienzo.height = Math.round(imagen.height * escala);
      lienzo.getContext('2d').drawImage(imagen, 0, 0, lienzo.width, lienzo.height);
      return new Promise(function (resolver) {
        lienzo.toBlob(function (blob) {
          var nombre = archivo.name.replace(/\.[^.]+$/, '') + '.jpg';
          resolver(blob ? new File([blob], nombre, { type: 'image/jpeg' }) : archivo);
        }, 'image/jpeg', 0.85);
      });
    }).catch(function () { return archivo; });
  }

  function alElegir(evento) {
    var archivo = evento.target.files && evento.target.files[0];
    if (!archivo) return;
    enviar.disabled = true;
    previaNombre.textContent = 'Preparando…';
    previa.hidden = false;
    achicar(archivo).then(function (listo) {
      elegido = listo;
      if (/^image\//.test(listo.type)) {
        previaImg.src = URL.createObjectURL(listo);
        previaImg.hidden = false;
      } else {
        previaImg.hidden = true;
      }
      var mb = (listo.size / 1024 / 1024).toFixed(1).replace('.', ',');
      previaNombre.textContent = listo.name + ' · ' + mb + ' MB';
      if (listo.size > maxBytes) {
        previaNombre.textContent += ' (supera el máximo permitido)';
        return;
      }
      enviar.disabled = false;
    });
  }
  camara.addEventListener('change', alElegir);
  otro.addEventListener('change', alElegir);

  form.addEventListener('submit', function (evento) {
    if (!elegido || !window.fetch || !window.FormData) return;   // sin JS moderno: envío normal
    evento.preventDefault();
    enviar.disabled = true;
    enviar.textContent = 'Subiendo…';
    var datos = new FormData(form);
    datos.set('archivo', elegido, elegido.name);
    fetch(form.action || window.location.href, { method: 'POST', body: datos, credentials: 'same-origin' })
      .then(function (respuesta) {
        if (respuesta.redirected) { window.location.href = respuesta.url; return null; }
        return respuesta.text();
      })
      .then(function (html) {
        if (html === null) return;
        document.open(); document.write(html); document.close();
      })
      .catch(function () {
        enviar.disabled = false;
        enviar.textContent = 'Subir evidencia';
        previaNombre.textContent = 'No se pudo subir: revise la conexión e intente de nuevo.';
      });
  });
})();
