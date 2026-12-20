# Universo Animado — fábrica inicial de Shorts

Pipeline econômico para produzir e enviar Shorts em português brasileiro pelo YouTube.

## O que esta versão faz
- Executa duas vezes ao dia via GitHub Actions (09:15 e 18:15, horário de Brasília).
- Lê o próximo roteiro de `queue.json`.
- Gera narração pt-BR com Edge TTS e cenas gráficas verticais.
- Monta MP4 com FFmpeg e envia ao canal autorizado pelo YouTube Data API.
- Registra os IDs publicados em `published.json`.

## Limitações do modo gratuito
- Não pesquisa tendências nem escreve roteiros sozinho: os roteiros entram na fila editorial.
- Não gera animação 3D; esta primeira versão usa cartões gráficos.
- Edge TTS é uma integração comunitária com serviço online, sem garantia de disponibilidade ou gratuidade permanente.
- GitHub Actions e YouTube têm cotas e políticas próprias.
- Projetos Google API não auditados podem ter uploads limitados a privado.

## Configuração
Siga [docs/SETUP.md](docs/SETUP.md). Nunca coloque tokens, arquivos OAuth, senhas ou credenciais neste repositório público.
