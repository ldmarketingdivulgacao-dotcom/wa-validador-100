WA Validador — até 100 links por lote
=====================================

Este é um protótipo web com frontend responsivo e API FastAPI + Playwright.
Não está hospedado na internet; precisa ser implantado em um serviço que suporte Docker.

Recursos:
- Limite de 100 links por lote e deduplicação
- Status válido / inválido / inconclusivo
- Até 5 verificações paralelas
- Copiar links classificados como válidos
- Exportar resultados CSV
- Interface para celular/tablet

Executar localmente:
1. Instale Docker Desktop ou Docker Engine com Compose.
2. Na pasta do projeto, rode: docker compose up --build
3. Acesse http://localhost:8000

Para hospedar:
Envie o projeto para um repositório Git e implante como serviço Docker (ex.: Render).
Configure o Dockerfile como arquivo de build.

Limitações importantes:
- A detecção é heurística baseada no conteúdo da página e pode dar falsos positivos/negativos.
- WhatsApp pode aplicar bloqueios, rate limits, mudanças de HTML, login ou variações de idioma.
- Não faz login, não clica em “Entrar” e não entra em grupos.
- “Válido” quer dizer que a página parece carregar um convite ativo, não garante entrada.
- Para listas maiores, rode vários lotes de 100 e evite sobrecarregar o serviço.
