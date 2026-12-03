// Página do cliente /pagar/<tag_id> — plano, seção 5.1
//
// Regras do contrato seguidas aqui:
// - A página nunca decide o estado sozinha: toda tela vem de uma resposta do servidor.
// - fetch só com caminhos relativos (/api/...), nunca com IP.
// - Dinheiro chega em centavos; quem formata é a página.
// - Erros chegam como {"erro": "...", "mensagem": "..."}; mostramos a "mensagem".

(function () {
  "use strict";

  // ---------------------------------------------------------------------------
  // Configuração
  // ---------------------------------------------------------------------------

  var TAG_ID = document.body.dataset.tagId;
  var INTERVALO_ESPERA_MS = 1000;      // consulta enquanto espera a liberação (seção 5.1)
  var LIMITE_ESPERA_MS = 15000;        // depois disso, tela "Demorou"
  var LIMITE_ESPERA_EXTRA_MS = 120000; // na tela "Demorou", continua olhando em silêncio
  var INTERVALO_TELA_PARADA_MS = 2000; // atualiza produto/offline/sem peça sozinho
  var TIMEOUT_FETCH_MS = 5000;

  var NOMES_METODO = { pix: "Pix", cartao: "Cartão de crédito" };

  // ---------------------------------------------------------------------------
  // Estado local da página (só o que a página precisa lembrar entre telas)
  // ---------------------------------------------------------------------------

  var etiquetaAtual = null;   // última Etiqueta recebida do servidor
  var produtoPago = null;     // produto no momento do pagamento (para o comprovante)
  var pagamento = null;       // resposta do POST .../pagamentos
  var pagando = false;        // trava contra clique duplo
  var timerConsulta = null;   // setTimeout da consulta periódica
  var inicioEspera = 0;
  var telaAtual = null;
  var leitura = null;         // Promise do registro desta abertura da página

  // ---------------------------------------------------------------------------
  // Utilitários
  // ---------------------------------------------------------------------------

  function $(id) { return document.getElementById(id); }

  function formatarPreco(centavos) {
    return (centavos / 100).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
  }

  function formatarHora(iso) {
    var data = new Date(iso);
    if (isNaN(data.getTime())) return iso;
    return data.toLocaleString("pt-BR", {
      day: "2-digit", month: "2-digit", year: "numeric",
      hour: "2-digit", minute: "2-digit", second: "2-digit"
    });
  }

  // Erro com o formato do contrato. "rede: true" quando nem chegou resposta.
  function ErroApi(codigo, mensagem, status, rede) {
    this.codigo = codigo;
    this.mensagem = mensagem;
    this.status = status;
    this.rede = !!rede;
  }

  // fetch com timeout, JSON nos dois sentidos e erros no formato do contrato
  function chamarApi(metodo, caminho, corpo) {
    var controle = new AbortController();
    var timer = setTimeout(function () { controle.abort(); }, TIMEOUT_FETCH_MS);

    var opcoes = {
      method: metodo,
      headers: { "Accept": "application/json" },
      cache: "no-store",
      signal: controle.signal
    };
    if (corpo !== undefined) {
      opcoes.headers["Content-Type"] = "application/json";
      opcoes.body = JSON.stringify(corpo);
    }

    return fetch(caminho, opcoes)
      .catch(function () {
        throw new ErroApi("sem_rede",
          "Não foi possível falar com o servidor. Confira se o celular está no Wi-Fi da loja.",
          0, true);
      })
      .then(function (resposta) {
        return resposta.json()
          .catch(function () { return null; })
          .then(function (dados) {
            if (resposta.ok) return dados;
            if (dados && dados.mensagem) {
              throw new ErroApi(dados.erro, dados.mensagem, resposta.status, false);
            }
            throw new ErroApi("erro_servidor",
              "O servidor respondeu com um erro (" + resposta.status + "). Tente de novo.",
              resposta.status, false);
          });
      })
      .finally(function () { clearTimeout(timer); });
  }

  function buscarEtiqueta() {
    return chamarApi("GET", "/api/etiquetas/" + encodeURIComponent(TAG_ID));
  }

  function pararConsulta() {
    if (timerConsulta) clearTimeout(timerConsulta);
    timerConsulta = null;
  }

  // ---------------------------------------------------------------------------
  // Registro da leitura (nunca trava o pagamento se falhar)
  // ---------------------------------------------------------------------------

  var CAMINHO_LEITURAS = "/api/etiquetas/" + encodeURIComponent(TAG_ID) + "/leituras";

  function registrarLeitura() {
    if (leitura) return;       // uma vez por abertura da página
    leitura = chamarApi("POST", CAMINHO_LEITURAS, {}).catch(function () { return null; });
  }

  function enviarTelefone() {
    var telefone = $("telefone").value.trim();
    if (!telefone || !leitura) return;
    leitura.then(function (dados) {
      if (!dados) return;
      return chamarApi("PUT", CAMINHO_LEITURAS + "/" + dados.leitura_id + "/telefone",
        { telefone: telefone });
    }).catch(function () { /* campo opcional: ignora o erro */ });
  }

  // ---------------------------------------------------------------------------
  // Telas
  // ---------------------------------------------------------------------------

  var TELAS = ["carregando", "produto", "aviso", "metodo", "espera", "sucesso", "demorou", "erro"];

  function mostrarTela(nome) {
    TELAS.forEach(function (t) { $("tela-" + t).hidden = (t !== nome); });
    telaAtual = nome;
    window.scrollTo(0, 0);
  }

  function mostrarAviso(icone, titulo, texto, comBotaoDesabilitado) {
    $("aviso-icone").textContent = icone;
    $("aviso-titulo").textContent = titulo;
    $("aviso-texto").textContent = texto;
    $("botao-pagar-desabilitado").hidden = !comBotaoDesabilitado;
    mostrarTela("aviso");
  }

  function mostrarErro(erro) {
    pararConsulta();
    pagando = false;
    $("erro-texto").textContent = (erro && erro.mensagem) ||
      "Erro inesperado. Tente de novo.";
    mostrarTela("erro");
  }

  function preencherProduto(produto) {
    $("produto-nome").textContent = produto.nome;
    $("produto-tamanho").textContent = produto.tamanho || "—";
    $("produto-cor").textContent = produto.cor || "—";
    $("produto-preco").textContent = formatarPreco(produto.preco_centavos);

    var foto = $("produto-foto");
    var reserva = $("produto-foto-reserva");
    // Só troca a imagem se mudou, para não piscar a cada atualização
    if (foto.dataset.src !== (produto.imagem_url || "")) {
      foto.dataset.src = produto.imagem_url || "";
      foto.alt = produto.nome;
      foto.hidden = false;
      reserva.hidden = true;
      reserva.textContent = (produto.nome || "?").charAt(0).toUpperCase();
      if (produto.imagem_url) {
        foto.src = produto.imagem_url;
      } else {
        foto.hidden = true;
        reserva.hidden = false;
      }
    }
  }

  // Se a foto não existir em static/produtos/, mostra a inicial do produto
  $("produto-foto").addEventListener("error", function () {
    $("produto-foto").hidden = true;
    $("produto-foto-reserva").hidden = false;
  });

  // Decide a tela a partir da Etiqueta que o servidor mandou (tela inicial)
  function mostrarEtiqueta(etiqueta) {
    etiquetaAtual = etiqueta;

    if (etiqueta.estado === "paga" || etiqueta.estado === "liberada") {
      mostrarAviso("✓", "Esta peça já foi paga.",
        "Se você acabou de pagar, pode retirar a peça. Em caso de dúvida, procure um atendente.");
      return; // não precisa continuar consultando
    }
    if (!etiqueta.online) {
      mostrarAviso("!", "Etiqueta sem conexão",
        "Etiqueta sem conexão. Procure um atendente.", true);
    } else if (etiqueta.estado === "livre") {
      mostrarAviso("?", "Sem peça",
        "Esta etiqueta não está presa a nenhuma peça.");
    } else if (!etiqueta.produto) {
      mostrarAviso("?", "Produto não cadastrado",
        "Esta etiqueta não tem produto associado. Procure um atendente.");
    } else {
      // estado "travada" e online
      preencherProduto(etiqueta.produto);
      mostrarTela("produto");
    }

    // Telas paradas se atualizam sozinhas (ex.: etiqueta volta a ficar online)
    agendarAtualizacao();
  }

  function agendarAtualizacao() {
    pararConsulta();
    timerConsulta = setTimeout(function () {
      // Só atualiza se o cliente ainda está numa tela "parada"
      if (telaAtual !== "produto" && telaAtual !== "aviso") return;
      buscarEtiqueta()
        .then(function (etiqueta) {
          if (telaAtual === "produto" || telaAtual === "aviso") mostrarEtiqueta(etiqueta);
        })
        .catch(function () {
          // Falha momentânea: tenta de novo na próxima, sem assustar o cliente
          agendarAtualizacao();
        });
    }, INTERVALO_TELA_PARADA_MS);
  }

  // ---------------------------------------------------------------------------
  // Fluxo
  // ---------------------------------------------------------------------------

  function carregar() {
    pararConsulta();
    pagando = false;
    mostrarTela("carregando");
    buscarEtiqueta()
      .then(function (etiqueta) {
        registrarLeitura();
        mostrarEtiqueta(etiqueta);
      })
      .catch(mostrarErro);
  }

  function abrirMetodo() {
    var etiqueta = etiquetaAtual;
    if (!etiqueta || !etiqueta.produto) return;
    pararConsulta();
    enviarTelefone();
    $("resumo-nome").textContent = etiqueta.produto.nome;
    $("resumo-preco").textContent = formatarPreco(etiqueta.produto.preco_centavos);
    desenharQrPix(TAG_ID + "|" + etiqueta.produto.sku + "|" + etiqueta.produto.preco_centavos);
    $("pix-codigo").textContent = codigoPixFicticio(etiqueta.produto);
    escolherAba("pix");
    mostrarTela("metodo");
  }

  function escolherAba(metodo) {
    var pix = metodo === "pix";
    $("aba-pix").classList.toggle("ativa", pix);
    $("aba-cartao").classList.toggle("ativa", !pix);
    $("aba-pix").setAttribute("aria-selected", String(pix));
    $("aba-cartao").setAttribute("aria-selected", String(!pix));
    $("painel-pix").hidden = !pix;
    $("painel-cartao").hidden = pix;
  }

  function pagar(metodo) {
    if (pagando) return;          // evita pagar duas vezes (teste 3 da seção 10)
    pagando = true;
    $("botao-confirmar-pix").disabled = true;
    $("botao-confirmar-cartao").disabled = true;

    produtoPago = etiquetaAtual && etiquetaAtual.produto;
    $("espera-titulo").textContent = "Processando pagamento…";
    $("espera-texto").textContent = "Não feche esta página.";
    mostrarTela("espera");

    chamarApi("POST", "/api/etiquetas/" + encodeURIComponent(TAG_ID) + "/pagamentos",
      { metodo: metodo })
      .then(function (resposta) {
        pagamento = resposta;
        $("espera-titulo").textContent = "Pagamento aprovado";
        $("espera-texto").textContent = "Liberando a etiqueta…";
        inicioEspera = Date.now();
        esperarLiberacao();
      })
      .catch(function (erro) {
        // Sem resposta do servidor: o pagamento pode ou não ter sido registrado.
        // "Tentar de novo" recarrega o estado; se já foi pago, aparece "já foi paga".
        mostrarErro(erro);
      })
      .finally(function () {
        $("botao-confirmar-pix").disabled = false;
        $("botao-confirmar-cartao").disabled = false;
      });
  }

  // Consulta a cada 1 s até "liberada" (seção 5.1)
  function esperarLiberacao() {
    pararConsulta();
    var passou = Date.now() - inicioEspera;

    if (passou > LIMITE_ESPERA_MS && telaAtual === "espera") {
      $("demorou-pagamento").textContent = pagamento
        ? "Pagamento nº " + pagamento.pagamento_id + " · " +
          formatarPreco(pagamento.valor_centavos) + " · " + NOMES_METODO[pagamento.metodo]
        : "";
      mostrarTela("demorou");
    }
    if (passou > LIMITE_ESPERA_EXTRA_MS) return; // desiste de vez

    buscarEtiqueta()
      .then(function (etiqueta) {
        etiquetaAtual = etiqueta;
        if (etiqueta.estado === "liberada") {
          mostrarSucesso();
          return;
        }
        timerConsulta = setTimeout(esperarLiberacao, INTERVALO_ESPERA_MS);
      })
      .catch(function () {
        // Pagamento já aprovado: uma falha de rede aqui não vira tela de erro,
        // só tenta de novo. Se passar de 15 s, cai em "Demorou".
        timerConsulta = setTimeout(esperarLiberacao, INTERVALO_ESPERA_MS);
      });
  }

  function mostrarSucesso() {
    pararConsulta();
    pagando = false;
    $("comp-produto").textContent = produtoPago ? produtoPago.nome : "—";
    $("comp-valor").textContent = pagamento ? formatarPreco(pagamento.valor_centavos) : "—";
    $("comp-metodo").textContent = pagamento ? (NOMES_METODO[pagamento.metodo] || pagamento.metodo) : "—";
    $("comp-hora").textContent = pagamento ? formatarHora(pagamento.criado_em) : "—";
    $("comp-id").textContent = pagamento ? String(pagamento.pagamento_id) : "—";
    mostrarTela("sucesso");
  }

  // ---------------------------------------------------------------------------
  // QR Pix ilustrativo (desenhado aqui, sem biblioteca: não é um Pix de verdade)
  // ---------------------------------------------------------------------------

  function geradorAleatorio(semente) {
    var h = 2166136261;
    for (var i = 0; i < semente.length; i++) {
      h ^= semente.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return function () {
      h ^= h << 13; h ^= h >>> 17; h ^= h << 5;
      return ((h >>> 0) % 1000) / 1000;
    };
  }

  function desenharQrPix(semente) {
    var N = 25;
    var aleatorio = geradorAleatorio(semente);
    var celulas = [];

    function ehLocalizador(x, y) {
      return (x < 7 && y < 7) || (x >= N - 7 && y < 7) || (x < 7 && y >= N - 7);
    }
    function pintaLocalizador(x, y) {
      var lx = x >= N - 7 ? x - (N - 7) : x;
      var ly = y >= N - 7 ? y - (N - 7) : y;
      var borda = lx === 0 || lx === 6 || ly === 0 || ly === 6;
      var miolo = lx >= 2 && lx <= 4 && ly >= 2 && ly <= 4;
      return borda || miolo;
    }
    function ehSeparador(x, y) {
      return (x === 7 && (y < 8 || y >= N - 8)) || (y === 7 && (x < 8 || x >= N - 8)) ||
             (x === N - 8 && y < 8) || (y === N - 8 && x < 8);
    }

    for (var y = 0; y < N; y++) {
      for (var x = 0; x < N; x++) {
        var preto;
        if (ehLocalizador(x, y)) preto = pintaLocalizador(x, y);
        else if (ehSeparador(x, y)) preto = false;
        else preto = aleatorio() < 0.5;
        if (preto) celulas.push('<rect x="' + x + '" y="' + y + '" width="1" height="1"/>');
      }
    }

    $("pix-qr").innerHTML =
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 ' + (N + 4) + ' ' + (N + 4) +
      '" shape-rendering="crispEdges"><rect x="-2" y="-2" width="' + (N + 4) + '" height="' +
      (N + 4) + '" fill="#fff"/><g fill="#0f3d2e">' + celulas.join("") + "</g></svg>";
  }

  function codigoPixFicticio(produto) {
    var valor = (produto.preco_centavos / 100).toFixed(2);
    return "00020126DEMO0014BR.GOV.BCB.PIX0114TAGANDGO-DEMO52040000530398654" +
      String(valor.length).padStart(2, "0") + valor + "5802BR5913TAG E GO DEMO6009SAO PAULO" +
      "62070503" + TAG_ID.replace("-", "") + "6304DEMO";
  }

  // ---------------------------------------------------------------------------
  // Eventos
  // ---------------------------------------------------------------------------

  $("botao-pagar").addEventListener("click", abrirMetodo);
  $("aba-pix").addEventListener("click", function () { escolherAba("pix"); });
  $("aba-cartao").addEventListener("click", function () { escolherAba("cartao"); });
  $("botao-confirmar-pix").addEventListener("click", function () { pagar("pix"); });
  $("botao-confirmar-cartao").addEventListener("click", function () { pagar("cartao"); });
  $("botao-voltar").addEventListener("click", carregar);
  $("botao-tentar").addEventListener("click", carregar);
  $("form-cartao").addEventListener("submit", function (e) { e.preventDefault(); });

  // Voltar com o botão do navegador (Safari guarda a página em cache): recarrega o estado
  window.addEventListener("pageshow", function (e) {
    if (e.persisted) carregar();
  });

  $("topo-tag").textContent = TAG_ID;
  carregar();
})();
