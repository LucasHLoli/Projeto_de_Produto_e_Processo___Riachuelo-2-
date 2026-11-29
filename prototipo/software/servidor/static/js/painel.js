// Painel do vendedor /painel — plano, seção 5.2
//
// - Tabela de etiquetas (GET /api/etiquetas), atualizada a cada 2 s
// - Resetar (POST /api/etiquetas/<id>/resetar)
// - Trocar produto (GET /api/produtos + PUT /api/etiquetas/<id>/produto)
// - Histórico (GET /api/eventos)
// - Link para o QR (/qr/<id>)
//
// Todo texto vindo do servidor entra com textContent (nunca innerHTML).

(function () {
  "use strict";

  var INTERVALO_MS = 2000;
  var INTERVALO_PRODUTOS_MS = 30000;
  var LIMITE_EVENTOS = 50;
  var TIMEOUT_FETCH_MS = 5000;

  var produtos = [];            // lista de Produtos (para os seletores)
  var produtosCarregadosEm = 0;
  var linhas = {};              // tag_id -> elementos da linha (atualizados no lugar)
  var ultimoIdEventoVisto = null;
  var assinaturaEventos = "";
  var etiquetasConhecidas = [];

  function $(id) { return document.getElementById(id); }

  function el(tag, classe, texto) {
    var e = document.createElement(tag);
    if (classe) e.className = classe;
    if (texto !== undefined && texto !== null) e.textContent = texto;
    return e;
  }

  function formatarPreco(centavos) {
    return (centavos / 100).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
  }

  function formatarHora(iso) {
    var d = new Date(iso);
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
  }

  function formatarDataHora(iso) {
    var d = new Date(iso);
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleString("pt-BR");
  }

  function haQuantoTempo(iso) {
    if (!iso) return "nunca";
    var s = Math.round((Date.now() - new Date(iso).getTime()) / 1000);
    if (isNaN(s)) return iso;
    if (s < 1) return "agora";
    if (s < 60) return "há " + s + " s";
    if (s < 3600) return "há " + Math.floor(s / 60) + " min";
    return formatarDataHora(iso);
  }

  // ---------------------------------------------------------------------------
  // API
  // ---------------------------------------------------------------------------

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
        throw { erro: "sem_rede", mensagem: "Servidor sem resposta." };
      })
      .then(function (r) {
        return r.json().catch(function () { return null; }).then(function (dados) {
          if (r.ok) return dados;
          var erro = (dados && dados.mensagem) ? dados
            : { erro: "erro_servidor", mensagem: "Erro " + r.status + " no servidor." };
          erro.status = r.status;
          throw erro;
        });
      })
      .finally(function () { clearTimeout(timer); });
  }

  // ---------------------------------------------------------------------------
  // Avisos rápidos
  // ---------------------------------------------------------------------------

  function avisar(texto, ehErro) {
    var a = el("div", "aviso" + (ehErro ? " erro" : ""), texto);
    $("avisos").appendChild(a);
    setTimeout(function () { a.remove(); }, ehErro ? 6000 : 3000);
  }

  function statusServidor(ok) {
    $("status-ponto").className = "ponto " + (ok ? "ok" : "falha");
    $("status-texto").textContent = ok
      ? "Atualizado às " + new Date().toLocaleTimeString("pt-BR")
      : "Servidor sem resposta";
  }

  // ---------------------------------------------------------------------------
  // Tabela de etiquetas
  // ---------------------------------------------------------------------------

  function criarLinha(tagId) {
    var tr = el("tr");

    var tdTag = el("td", "mono", tagId);

    var tdEstado = el("td");
    var estado = el("span", "estado");
    var led = el("span", "led");
    var estadoTexto = el("span");
    estado.appendChild(led);
    estado.appendChild(estadoTexto);
    tdEstado.appendChild(estado);

    var tdConexao = el("td");
    var selo = el("span", "selo");
    tdConexao.appendChild(selo);

    var tdProduto = el("td");
    var seletor = el("select");
    seletor.setAttribute("aria-label", "Produto da " + tagId);
    seletor.addEventListener("change", function () { trocarProduto(tagId, seletor); });
    tdProduto.appendChild(seletor);

    var tdPreco = el("td", "direita");
    var tdContato = el("td", "suave");

    var tdAcoes = el("td");
    var acoes = el("div", "acoes");
    var botaoReset = el("button", "botao botao-reset", "Resetar");
    botaoReset.type = "button";
    botaoReset.addEventListener("click", function () { resetar(tagId, botaoReset); });
    var botaoDestravar = el("button", "botao botao-destravar", "Destravar");
    botaoDestravar.type = "button";
    botaoDestravar.addEventListener("click", function () { destravar(tagId, botaoDestravar); });
    var linkQr = el("a", "botao", "QR");
    linkQr.href = "/qr/" + encodeURIComponent(tagId);
    linkQr.target = "_blank";
    linkQr.title = "Abrir o QR para imprimir";
    var linkPagina = el("a", "botao", "Página do cliente");
    linkPagina.href = "/pagar/" + encodeURIComponent(tagId);
    linkPagina.target = "_blank";
    acoes.appendChild(botaoReset);
    acoes.appendChild(botaoDestravar);
    acoes.appendChild(linkQr);
    acoes.appendChild(linkPagina);
    tdAcoes.appendChild(acoes);

    [tdTag, tdEstado, tdConexao, tdProduto, tdPreco, tdContato, tdAcoes]
      .forEach(function (td) { tr.appendChild(td); });

    return {
      tr: tr, led: led, estadoTexto: estadoTexto, selo: selo, seletor: seletor,
      preco: tdPreco, contato: tdContato, destravar: botaoDestravar,
      ocupado: false, destravando: false
    };
  }

  function preencherSeletor(seletor, skuAtual) {
    // Recria as opções só se a lista de produtos mudou
    var assinatura = produtos.map(function (p) { return p.sku; }).join(",") + "|" + (skuAtual ? "" : "vazio");
    if (seletor.dataset.assinatura !== assinatura) {
      seletor.textContent = "";
      if (!skuAtual) {
        var vazio = el("option", null, "— sem produto —");
        vazio.value = "";
        vazio.disabled = true;
        seletor.appendChild(vazio);
      }
      produtos.forEach(function (p) {
        var op = el("option", null, p.sku + " · " + p.nome + " (" + p.tamanho + ", " + p.cor + ")");
        op.value = p.sku;
        seletor.appendChild(op);
      });
      seletor.dataset.assinatura = assinatura;
    }
    seletor.value = skuAtual || "";
  }

  function atualizarLinha(linha, etiqueta) {
    var estadoLed = etiqueta.online ? etiqueta.estado : "offline";
    linha.led.className = "led led-" + estadoLed;
    linha.estadoTexto.textContent = etiqueta.estado;

    linha.selo.className = "selo " + (etiqueta.online ? "selo-online" : "selo-offline");
    linha.selo.textContent = etiqueta.online ? "online" : "offline";

    // Não mexe no seletor enquanto o vendedor está escolhendo ou salvando
    if (document.activeElement !== linha.seletor && !linha.ocupado) {
      preencherSeletor(linha.seletor, etiqueta.produto && etiqueta.produto.sku);
      // Com o estado "paga" o servidor recusa a troca (409 etiqueta_em_uso)
      linha.seletor.disabled = etiqueta.estado === "paga";
      linha.seletor.title = linha.seletor.disabled
        ? "Não dá para trocar o produto enquanto a etiqueta está liberando" : "";
    }

    // Destravar só faz sentido com peça presa, etiqueta travada e ESP32 online.
    // O servidor confere de novo; isto só evita cliques que seriam recusados.
    if (!linha.destravando) {
      var podeDestravar = etiqueta.online && etiqueta.estado === "travada";
      linha.destravar.disabled = !podeDestravar;
      linha.destravar.title = podeDestravar
        ? "Soltar a peça sem pagamento"
        : !etiqueta.online ? "Etiqueta offline"
        : etiqueta.estado === "livre" ? "Não há peça presa"
        : "A etiqueta já está liberando ou liberada";
    }

    linha.preco.textContent = etiqueta.produto ? formatarPreco(etiqueta.produto.preco_centavos) : "—";
    linha.contato.textContent = haQuantoTempo(etiqueta.ultimo_contato);
    linha.contato.title = etiqueta.ultimo_contato ? formatarDataHora(etiqueta.ultimo_contato) : "";
  }

  function desenharEtiquetas(lista) {
    var corpo = $("corpo-etiquetas");

    if (lista.length === 0) {
      corpo.textContent = "";
      linhas = {};
      var tr = el("tr", "linha-vazia");
      var td = el("td", null, "Nenhuma etiqueta cadastrada.");
      td.colSpan = 7;
      tr.appendChild(td);
      corpo.appendChild(tr);
      return;
    }

    var vazia = corpo.querySelector(".linha-vazia");
    if (vazia) vazia.remove();

    var vistos = {};
    lista.forEach(function (etiqueta) {
      vistos[etiqueta.tag_id] = true;
      var linha = linhas[etiqueta.tag_id];
      if (!linha) {
        linha = linhas[etiqueta.tag_id] = criarLinha(etiqueta.tag_id);
      }
      corpo.appendChild(linha.tr); // mantém a ordem do servidor
      atualizarLinha(linha, etiqueta);
    });

    Object.keys(linhas).forEach(function (tagId) {
      if (!vistos[tagId]) { linhas[tagId].tr.remove(); delete linhas[tagId]; }
    });

    atualizarFiltro(lista.map(function (e) { return e.tag_id; }));
  }

  function atualizarFiltro(tags) {
    if (tags.join(",") === etiquetasConhecidas.join(",")) return;
    etiquetasConhecidas = tags;
    var filtro = $("filtro-tag");
    var atual = filtro.value;
    filtro.textContent = "";
    var todas = el("option", null, "Todas");
    todas.value = "";
    filtro.appendChild(todas);
    tags.forEach(function (t) {
      var op = el("option", null, t);
      op.value = t;
      filtro.appendChild(op);
    });
    filtro.value = tags.indexOf(atual) >= 0 ? atual : "";
  }

  // ---------------------------------------------------------------------------
  // Ações
  // ---------------------------------------------------------------------------

  function resetar(tagId, botao) {
    botao.disabled = true;
    chamarApi("POST", "/api/etiquetas/" + encodeURIComponent(tagId) + "/resetar", {})
      .then(function (etiqueta) {
        if (linhas[tagId]) atualizarLinha(linhas[tagId], etiqueta);
        avisar(tagId + " resetada: " + etiqueta.estado + ".");
        atualizarEventos();
      })
      .catch(function (e) { avisar(tagId + ": " + e.mensagem, true); })
      .finally(function () { botao.disabled = false; });
  }

  // Liberação manual: POST /api/etiquetas/<id>/liberar (rota proposta, plano v0.2)
  function destravar(tagId, botao) {
    if (!window.confirm("Destravar " + tagId + " sem pagamento?\n\nA peça será solta e isso fica registrado no histórico.")) {
      return;
    }
    var linha = linhas[tagId];
    if (linha) linha.destravando = true;
    botao.disabled = true;

    chamarApi("POST", "/api/etiquetas/" + encodeURIComponent(tagId) + "/liberar", {})
      .then(function (etiqueta) {
        avisar(tagId + ": comando de destravar enviado. A etiqueta abre em até 1 s.");
        if (linha) { linha.destravando = false; atualizarLinha(linha, etiqueta); }
        atualizarEventos();
      })
      .catch(function (e) {
        if (linha) linha.destravando = false;
        if (e.status === 404 && e.erro !== "etiqueta_nao_encontrada") {
          avisar("O servidor ainda não tem a rota de destravar (POST /api/etiquetas/<id>/liberar). " +
                 "Ela precisa ser adicionada no app.py e no db.py.", true);
        } else {
          avisar(tagId + ": " + e.mensagem, true);
        }
        atualizarEtiquetas();
      });
  }

  function trocarProduto(tagId, seletor) {
    var sku = seletor.value;
    if (!sku) return;
    var linha = linhas[tagId];
    if (linha) linha.ocupado = true;
    seletor.disabled = true;
    seletor.blur();

    chamarApi("PUT", "/api/etiquetas/" + encodeURIComponent(tagId) + "/produto", { sku: sku })
      .then(function (etiqueta) {
        avisar(tagId + " agora está com " + (etiqueta.produto ? etiqueta.produto.nome : sku) + ".");
        if (linha) { linha.ocupado = false; atualizarLinha(linha, etiqueta); }
        atualizarEventos();
      })
      .catch(function (e) {
        avisar(tagId + ": " + e.mensagem, true);
        if (linha) linha.ocupado = false;
        seletor.disabled = false;
        atualizarEtiquetas(); // volta o seletor para o produto que o servidor tem
      });
  }

  // ---------------------------------------------------------------------------
  // Histórico
  // ---------------------------------------------------------------------------

  function desenharEventos(eventos) {
    var assinatura = eventos.map(function (e) { return e.id; }).join(",");
    if (assinatura === assinaturaEventos) return;
    assinaturaEventos = assinatura;

    var corpo = $("corpo-eventos");
    corpo.textContent = "";

    if (eventos.length === 0) {
      var tr = el("tr", "linha-vazia");
      var td = el("td", null, "Nenhum evento ainda.");
      td.colSpan = 4;
      tr.appendChild(td);
      corpo.appendChild(tr);
      return;
    }

    var limiteNovo = ultimoIdEventoVisto;
    eventos.forEach(function (ev) {
      var tr = el("tr", limiteNovo !== null && ev.id > limiteNovo ? "novo" : "");
      var tdHora = el("td", "suave", formatarHora(ev.criado_em));
      tdHora.title = formatarDataHora(ev.criado_em);
      tr.appendChild(tdHora);
      tr.appendChild(el("td", "mono", ev.tag_id));
      var tdTipo = el("td");
      tdTipo.appendChild(el("span", "tipo tipo-" + ev.tipo, ev.tipo));
      tr.appendChild(tdTipo);
      tr.appendChild(el("td", null, ev.detalhe || ""));
      corpo.appendChild(tr);
    });

    var maior = eventos.reduce(function (m, e) { return Math.max(m, e.id); }, 0);
    if (ultimoIdEventoVisto === null || maior > ultimoIdEventoVisto) ultimoIdEventoVisto = maior;
  }

  function atualizarEventos() {
    var tag = $("filtro-tag").value;
    var caminho = "/api/eventos?limite=" + LIMITE_EVENTOS + (tag ? "&tag_id=" + encodeURIComponent(tag) : "");
    return chamarApi("GET", caminho).then(desenharEventos);
  }

  // ---------------------------------------------------------------------------
  // Ciclo de atualização
  // ---------------------------------------------------------------------------

  function atualizarProdutosSePreciso() {
    if (produtos.length && Date.now() - produtosCarregadosEm < INTERVALO_PRODUTOS_MS) {
      return Promise.resolve();
    }
    return chamarApi("GET", "/api/produtos").then(function (lista) {
      produtos = lista;
      produtosCarregadosEm = Date.now();
    });
  }

  function atualizarEtiquetas() {
    return chamarApi("GET", "/api/etiquetas").then(desenharEtiquetas);
  }

  function ciclo() {
    atualizarProdutosSePreciso()
      .then(function () { return Promise.all([atualizarEtiquetas(), atualizarEventos()]); })
      .then(function () { statusServidor(true); })
      .catch(function () { statusServidor(false); })
      .finally(function () { setTimeout(ciclo, INTERVALO_MS); }); // próxima só depois desta terminar
  }

  $("filtro-tag").addEventListener("change", function () {
    assinaturaEventos = "";
    ultimoIdEventoVisto = null; // ao trocar o filtro, nada aparece como "novo"
    atualizarEventos().catch(function () { statusServidor(false); });
  });

  ciclo();
})();
