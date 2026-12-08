# Banners 2027 · Ano do Aperfeiçoamento — AD Campinas

Portal para os setores baixarem os banners oficiais do tema 2027 com o padrão **AD CAMPINAS - Nome do Setor**.

- **`index.html`**: portal dos setores. O líder digita um ou vários setores, o portal confere os nomes e libera o download: Telão 1920×1080, Feed 1080×1440, Stories 1080×1920, Capa do YouTube 2560×1440, Capa do Facebook 1640×856, Foto de perfil 1080×1080 e o PDF para gráfica (50,80 × 28,58 cm, 240 dpi). No computador sai em .zip; no celular salva direto nas Fotos/Galeria.
- **`gerador.html`**: editor. Ajusta posição, tamanho e cores do texto e da logo, a lista oficial de setores, e gera um novo portal.
- **`fonte-gerador.html` + `build.py`**: código-fonte. `python build.py` monta as duas páginas a partir de `drive/web/`.

Todas as artes são as do Drive do designer, sem o logo da CONEMAD; no lugar entra o logo da AD Campinas. Nas capas do YouTube e do Facebook o bloco central foi levemente reduzido para o nome caber na área que aparece no celular e no computador.

Tudo roda no navegador, e nenhum dado sai do computador de quem usa.

Para montar de novo, coloque em `drive/web/` os arquivos de fonte `Gilroy-ExtraBold.otf` e `Gilroy-Light.otf`. Eles estão na pasta do designer e não entram no repositório, por causa da licença.
