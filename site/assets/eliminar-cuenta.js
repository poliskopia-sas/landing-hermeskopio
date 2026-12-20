// Formulario web para eliminar la cuenta (A.8.6 del plan; R61 en la app).
// Lo usa quien ya no puede entrar a la app. Dos páginas:
//
//  - /eliminar-cuenta/: pide el correo y llama a request-account-deletion,
//    que responde siempre lo mismo, exista o no la cuenta.
//  - /eliminar-cuenta/confirmar/?token=…: la del enlace del correo. Revisa el
//    enlace y, tras un clic, llama a confirm-account-deletion.
//
// Reglas de seguridad, las mismas de recuperar.js (README.md):
//  - Los hosts de Supabase son SIEMPRE los de la lista cerrada ENVS, nunca de
//    la URL. ?env=stg elige staging para probar.
//  - Ningún dato de la URL ni de la respuesta se escribe como HTML: solo con
//    textContent.
//  - La eliminación solo ocurre tras un clic, para que los escáneres de
//    correo que abren los enlaces no la disparen.
//  - En un iframe ajeno no se habilita nada.
(function () {
  'use strict';

  var ENVS = {
    prod: 'https://vvcbnrfudvdradakxdtr.supabase.co/functions/v1/',
    stg: 'https://hqbbhsqyvvdgzfgfqfes.supabase.co/functions/v1/',
  };
  var TOKEN_PATTERN = /^[0-9a-f]{64}$/;
  var CORREO_PATTERN = /^[^\s@]{1,64}@[^\s@]{1,255}\.[^\s@]{2,}$/;

  var params = new URLSearchParams(window.location.search);
  var envKey = params.get('env') || 'prod';
  var base = Object.prototype.hasOwnProperty.call(ENVS, envKey)
    ? ENVS[envKey]
    : null;
  if (base === null || window.top !== window.self) return;

  function $(id) {
    return document.getElementById(id);
  }

  function llamar(funcion, cuerpo) {
    return fetch(base + funcion, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(cuerpo),
    }).then(function (res) {
      return res
        .json()
        .catch(function () {
          return {};
        })
        .then(function (data) {
          return { status: res.status, data: data };
        });
    });
  }

  // --- /eliminar-cuenta/ -----------------------------------------------------
  var botonPedir = $('pedir');
  if (botonPedir) {
    var correo = $('correo');
    var errorPedido = $('pedido-error');
    var mostrarError = function (texto) {
      errorPedido.textContent = texto;
      errorPedido.hidden = false;
    };
    botonPedir.addEventListener('click', function () {
      var valor = correo.value.trim();
      errorPedido.hidden = true;
      if (!CORREO_PATTERN.test(valor)) {
        mostrarError('Escribe un correo válido.');
        return;
      }
      botonPedir.disabled = true;
      llamar('request-account-deletion', { correo: valor })
        .then(function (r) {
          if (r.status === 200) {
            $('form-pedido').hidden = true;
            $('pedido-ok').hidden = false;
          } else {
            botonPedir.disabled = false;
            mostrarError('Escribe un correo válido.');
          }
        })
        .catch(function () {
          botonPedir.disabled = false;
          mostrarError('No pudimos enviar el pedido. Revisa tu conexión e intenta de nuevo.');
        });
    });
    return;
  }

  // --- /eliminar-cuenta/confirmar/ ------------------------------------------
  var botonConfirmar = $('confirmar');
  if (!botonConfirmar) return;

  var token = params.get('token') || '';
  // Saca el token de la barra de direcciones y del historial.
  try {
    var limpia = window.location.pathname + (envKey === 'prod' ? '' : '?env=' + envKey);
    window.history.replaceState(null, '', limpia);
  } catch (e) {
    // Sin History API: el flujo sigue igual.
  }

  var mostrar = function (id) {
    ['estado-cargando', 'estado-confirmar', 'estado-hecho', 'estado-error'].forEach(
      function (otro) {
        $(otro).hidden = otro !== id;
      }
    );
  };

  if (!TOKEN_PATTERN.test(token)) {
    mostrar('estado-error');
    return;
  }

  llamar('confirm-account-deletion', { token: token, accion: 'revisar' })
    .then(function (r) {
      if (!r.data || r.data.valida !== true) {
        mostrar('estado-error');
        return;
      }
      var negocios = Array.isArray(r.data.negocios) ? r.data.negocios : [];
      if (negocios.length > 0) {
        var lista = $('lista-negocios');
        negocios.forEach(function (nombre) {
          var li = document.createElement('li');
          li.textContent = String(nombre);
          lista.appendChild(li);
        });
        $('negocios').hidden = false;
      }
      mostrar('estado-confirmar');
    })
    .catch(function () {
      mostrar('estado-error');
    });

  botonConfirmar.addEventListener('click', function () {
    var error = $('confirmar-error');
    error.hidden = true;
    botonConfirmar.disabled = true;
    llamar('confirm-account-deletion', { token: token, accion: 'confirmar' })
      .then(function (r) {
        if (r.status === 200 && r.data && r.data.eliminada === true) {
          mostrar('estado-hecho');
        } else if (r.status === 400) {
          mostrar('estado-error');
        } else if (r.status === 409) {
          error.textContent =
            'Esta cuenta es de un administrador y no se puede eliminar por aquí. Escríbenos a contacto@hermeskopio.com.';
          error.hidden = false;
        } else {
          error.textContent =
            'No pudimos eliminar tu cuenta. Pide un enlace nuevo e intenta otra vez, o escríbenos a contacto@hermeskopio.com.';
          error.hidden = false;
        }
      })
      .catch(function () {
        botonConfirmar.disabled = false;
        error.textContent = 'No pudimos conectarnos. Revisa tu conexión e intenta de nuevo.';
        error.hidden = false;
      });
  });
})();
