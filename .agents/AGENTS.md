# Regras do Projeto (AGENTS.md)

## Cuidados ao Alterar o Código
- Ao realizar qualquer alteração, ajuste ou incremento no código, focar estritamente no objetivo em pauta.
- Verificar como os arquivos se comunicam e mapear todas as dependências/transferências antes de modificar.
- Nunca desativar, alterar ou quebrar outras funcionalidades, módulos ou integrações (ex: Instagram, YouTube, cronogramas, layouts) que não estejam no escopo da tarefa atual.

## Ecossistema de Repositórios e Ferramentas
- **Motor Principal (`trabalhador1`):** `https://github.com/gustavocapichoni/trabalhador1` — repositório atual onde roda toda a automação (IA, geração de mídia, postagem, analytics, cron).
- **Armazenamento de PDFs (`gustavo_8k`):** `https://github.com/gustavocapichoni/gustavo_8k` — repositório dedicado ao armazenamento e distribuição dos PDFs gerados.
- **Site do Projeto (`codigodasabedoria`):** `https://github.com/gustavocapichoni/codigodasabedoria` — site oficial do projeto.
- **Dashboard (`dashboard/`):** interface web do projeto para análise de métricas, acompanhamento e solicitações (Studio de Criação) — hospedado na Vercel em `https://sistema-op-marketing.vercel.app/`.
- **Banco de Dados (Firebase Firestore):** projeto `sistema-op-marketing` (`https://console.firebase.google.com/project/sistema-op-marketing/firestore`).
