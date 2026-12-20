# Configuração

## 1. Google Cloud / YouTube
1. Crie um projeto em https://console.cloud.google.com/.
2. Ative **YouTube Data API v3**.
3. Configure a tela de consentimento OAuth.
4. Crie uma credencial OAuth do tipo **Desktop app** e baixe o JSON.
5. Em um computador com Python 3.10+, instale `requirements.txt`.
6. Gere o refresh token:
   `python scripts/oauth_setup.py --client-secret /caminho/seguro/client_secret.json`
7. Autorize a conta que administra o canal Universo Animado e copie o refresh token exibido.

Documentação:
- https://developers.google.com/youtube/data/guides/authentication
- https://developers.google.com/youtube/v3/docs/videos/insert

## 2. GitHub Secrets
No repositório: **Settings → Secrets and variables → Actions → New repository secret**.

Crie:
- `YT_CLIENT_SECRET_JSON`: conteúdo JSON completo da credencial OAuth.
- `YT_REFRESH_TOKEN`: refresh token gerado.

Em **Settings → Secrets and variables → Actions → Variables**, crie:
- `YT_PRIVACY_STATUS` = `private` para o primeiro teste.

Não compartilhe nem faça commit desses valores.

## 3. Fila de vídeos
Edite `queue.json`. Cada item contém título, descrição e três cenas. Cada cena precisa de:
- `text`: texto curto exibido.
- `narration`: texto narrado.

Adicione dois itens por dia. O workflow processa um item em cada execução.

## 4. Testar
1. Abra **Actions → Publicar próximo Short → Run workflow**.
2. Confira o vídeo privado no YouTube Studio.
3. Revise áudio, textos, fatos, direitos e enquadramento.
4. Só depois de validar, mude `YT_PRIVACY_STATUS` para `public`, se o projeto Google estiver autorizado a publicar publicamente.

O YouTube pode manter uploads como privados enquanto o projeto API não passar pela auditoria aplicável. Configurar OAuth não garante publicação pública.

## Agenda
12:15 UTC e 21:15 UTC = 09:15 e 18:15 em Brasília (UTC-3). O GitHub pode atrasar execuções agendadas.

## Custo e limitações
Não há Claude API nem gerador de vídeo pago neste MVP. A voz usa Edge TTS por biblioteca comunitária, sem SLA. O pipeline não cria os roteiros, não faz pesquisa factual e não gera animação 3D. Os serviços podem alterar cotas, termos e disponibilidade.
