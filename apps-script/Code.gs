/**
 * Banners 2027 — pasta no Drive para cada banner gerado no portal.
 *
 * O portal manda as artes já prontas (PNG e PDF) e este script:
 *   1) cria a pasta  "Banners 2027 - Portal / <aba> / <nome>"  no Drive desta conta
 *   2) deixa a pasta aberta para "qualquer pessoa com o link" (somente ver/baixar)
 *   3) devolve o link para o portal mostrar à pessoa
 * Gerar de novo o mesmo nome reaproveita a pasta e troca os arquivos (não duplica).
 *
 * Instalação: veja COMO-INSTALAR.md (mesma pasta).
 */

const PASTA_RAIZ = 'Banners 2027 - Portal';
const TIPOS = { 'image/png': true, 'application/pdf': true };
const MAX_MB = 15;            // tamanho máximo de cada arquivo
const MAX_ARQUIVOS = 12;      // por pasta (6 formatos + PDF, com folga)
const DIAS_GUARDAR = 90;      // limparPastasAntigas() apaga pastas mais velhas que isso

function doGet() {
  return json_({ ok: true, servico: 'Banners 2027 - pastas no Drive' });
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  try {
    const q = JSON.parse(e.postData.contents);

    if (q.acao === 'pasta') {
      const aba = limpa_(q.portal) || 'Portal';
      const nome = limpa_(q.pasta);
      if (!nome) throw 'Nome da pasta vazio.';
      lock.waitLock(20000); // evita criar duas pastas iguais ao mesmo tempo
      const pasta = sub_(sub_(raiz_(), aba), nome);
      pasta.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
      return json_({ ok: true, id: pasta.getId(), url: pasta.getUrl() });
    }

    if (q.acao === 'arquivo') {
      const pasta = DriveApp.getFolderById(q.id);
      if (!doPortal_(pasta)) throw 'Pasta inválida.';
      if (!TIPOS[q.tipo]) throw 'Tipo de arquivo não permitido.';
      const bytes = Utilities.base64Decode(q.dados);
      if (bytes.length > MAX_MB * 1024 * 1024) throw 'Arquivo grande demais.';
      const nome = limpa_(q.nome);
      if (!nome) throw 'Nome do arquivo vazio.';
      const antigos = pasta.getFilesByName(nome);           // gerar de novo = substituir
      while (antigos.hasNext()) antigos.next().setTrashed(true);
      let total = 0; const it = pasta.getFiles(); while (it.hasNext()) { it.next(); total++; }
      if (total >= MAX_ARQUIVOS) throw 'Limite de arquivos da pasta atingido.';
      const arq = pasta.createFile(Utilities.newBlob(bytes, q.tipo, nome));
      return json_({ ok: true, id: arq.getId() });
    }

    throw 'Ação desconhecida.';
  } catch (err) {
    return json_({ ok: false, erro: String(err) });
  } finally {
    try { lock.releaseLock(); } catch (e) {}
  }
}

/** Opcional: rode à mão ou crie um acionador diário para apagar (lixeira) pastas antigas e liberar espaço. */
function limparPastasAntigas() {
  const limite = Date.now() - DIAS_GUARDAR * 24 * 3600 * 1000;
  const abas = raiz_().getFolders();
  while (abas.hasNext()) {
    const ps = abas.next().getFolders();
    while (ps.hasNext()) {
      const p = ps.next();
      if (p.getLastUpdated().getTime() < limite) p.setTrashed(true);
    }
  }
}

// ---------- auxiliares ----------
function raiz_() {
  const props = PropertiesService.getScriptProperties();
  const id = props.getProperty('RAIZ');
  if (id) { try { const f = DriveApp.getFolderById(id); if (!f.isTrashed()) return f; } catch (e) {} }
  const f = DriveApp.createFolder(PASTA_RAIZ);
  props.setProperty('RAIZ', f.getId());
  return f;
}
function sub_(pai, nome) {
  const it = pai.getFoldersByName(nome);
  return it.hasNext() ? it.next() : pai.createFolder(nome);
}
/** Só aceita arquivos em pastas criadas por este script: Raiz / aba / pasta. */
function doPortal_(pasta) {
  const raiz = raiz_().getId();
  const pais = pasta.getParents();
  while (pais.hasNext()) {
    const avos = pais.next().getParents();
    while (avos.hasNext()) if (avos.next().getId() === raiz) return true;
  }
  return false;
}
function limpa_(s) {
  return String(s || '').replace(/[\\/:*?"<>|#\u0000-\u001f]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 90);
}
function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
