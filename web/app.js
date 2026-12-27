"use strict";
const el = id => document.getElementById(id);
const form = document.querySelector("form");
const button = form.querySelector("button");

el("example").onclick = () => {
  el("question").value = "Quem deve indicar o encarregado pelo tratamento?";
  el("question").focus();
};

form.onsubmit = async event => {
  event.preventDefault();
  el("evidence").hidden = true;
  el("status").textContent = "Consultando o acervo…";
  button.disabled = true;
  try {
    const headers = {"Content-Type": "application/json"};
    if (el("key").value) headers["X-API-Key"] = el("key").value;
    const response = await fetch("/v1/consultas", {
      method: "POST", headers,
      body: JSON.stringify({pergunta: el("question").value}),
      signal: AbortSignal.timeout(65000)
    });
    if (response.status === 401) throw Error("Confira a chave da API.");
    if (response.status === 422) throw Error("Digite uma pergunta válida.");
    if (!response.ok) throw Error("Consulta indisponível. Tente novamente.");
    const result = await response.json();
    if (result.status === "evidencia_insuficiente") {
      el("status").textContent = "O acervo não retornou evidência suficiente.";
      return;
    }
    el("status").textContent = "Trecho localizado. Confira a fonte e o contexto.";
    el("title").textContent = result.fonte.title;
    el("quote").textContent = result.citacao;
    el("passage").textContent = "Trecho " + result.fonte.passage;
    const url = /^https?:\/\//i.test(result.fonte.source);
    el("source").hidden = !url;
    el("sourceText").hidden = url;
    if (url) el("source").href = result.fonte.source;
    else el("sourceText").textContent = "Fonte · " + result.fonte.source;
    el("evidence").hidden = false;
  } catch (error) {
    el("status").textContent = error instanceof TypeError ?
      "Falha de conexão com o servidor." : error.message;
  } finally {
    button.disabled = false;
  }
};
