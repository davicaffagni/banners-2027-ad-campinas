# Botão "Gerar pasta no Drive" — como instalar

Leva uns 5 minutos. Faça **na conta Google da igreja**: as pastas e o espaço usado ficam nela.

## 1. Criar o script

1. Entre em <https://script.google.com> com a conta da igreja.
2. Clique em **Novo projeto**.
3. Apague o que estiver escrito e cole todo o conteúdo do arquivo [`Code.gs`](Code.gs).
4. No alto, troque o nome "Projeto sem título" para **Banners 2027 - Drive**.
5. Clique no disquete (**Salvar**).

## 2. Publicar como app da Web

1. Clique em **Implantar → Nova implantação**.
2. Na engrenagem ao lado de "Selecionar tipo", escolha **App da Web**.
3. Preencha:
   - **Descrição:** Banners 2027
   - **Executar como:** Eu (a conta da igreja)
   - **Quem pode acessar:** Qualquer pessoa
4. Clique em **Implantar**.
5. O Google pede autorização: **Autorizar acesso**, escolha a conta da igreja.
   - Se aparecer "O Google não verificou este app", clique em **Avançado → Acessar Banners 2027 - Drive (não seguro)**. O aviso aparece porque o script é da própria igreja e não passou pela verificação do Google.
   - Clique em **Permitir**. O script só mexe nas pastas que ele mesmo cria.
6. Copie a **URL do app da Web**. Ela começa com `https://script.google.com/macros/s/` e termina com `/exec`.

## 3. Ligar no portal

Mande essa URL para o Claude. Ele coloca o endereço no portal, e o botão **Gerar pasta no Drive** aparece nas abas AD Campinas e CONEMAD-GO.

## Como funciona

- No Drive da conta aparece a pasta **Banners 2027 - Portal**, com uma subpasta por aba (AD Campinas, CONEMAD-GO) e, dentro dela, uma pasta por nome gerado, por exemplo "AD CAMPINAS GOIÂNIA - VILA ROSA".
- Cada pasta tem os 6 formatos em PNG e o PDF para gráfica, cerca de 19 MB.
- A pasta fica aberta para **qualquer pessoa com o link**, só para ver e baixar. O portal mostra os botões **Abrir pasta**, **Copiar link** e **WhatsApp**.
- Gerar de novo o mesmo nome reaproveita a pasta e troca os arquivos, sem duplicar.

## Espaço no Drive

A conta gratuita tem 15 GB, o suficiente para umas 700 pastas. Para liberar espaço automaticamente:

1. No script, clique no relógio (**Acionadores**) → **Adicionar acionador**.
2. Função: `limparPastasAntigas` · Origem: **Baseado no tempo** · **Contador de dias** · qualquer horário.
3. Salve. Pastas sem mudança há mais de 90 dias vão para a lixeira. Para mudar o prazo, altere `DIAS_GUARDAR` no código.

## Se mudar o código depois

**Implantar → Gerenciar implantações → lápis → Versão: Nova versão → Implantar.** A URL continua a mesma.
