# Plataforma de Italiano da Isa

Instruções para o Claude Code trabalhar neste repositório.

## O que é
Plataforma web no estilo Google Sala de Aula para as aulas de italiano da professora
Izabella Campagnol (Campagnol Idiomas). Ela dá cerca de 20 h de aula por semana, do
básico ao avançado, com material próprio. Usa links do YouTube e referências do
Nuovo Espresso e do Nuovo Contatto.

O objetivo é ser simples: a professora não deve precisar alimentar muita coisa.

## Onde está cada coisa
- `README.md`: módulos do MVP e tecnologias.
- `NOTAS.md`: diário das sessões de trabalho. Leia antes de começar e atualize ao terminar.
- `docs/estrutura.md`: níveis, unidades e lições do nível piloto (A1).
- `docs/*.png`: rascunhos aprovados das 5 telas:
  1. Painel da professora
  2. Registrar aula
  3. Ficha do aluno
  4. Biblioteca
  5. Área do aluno (celular)

## Módulos do MVP
1. **Biblioteca de conteúdo**: Nível → Unidade → Lição.
2. **Alunos**: ficha com nível, horário e status.
3. **Trilha**: a plataforma mostra sozinha a próxima lição de cada aluno.
4. **Diário de aula**: botão "Aula dada" com 1 clique.
5. **Desenvolvimento do aluno**: histórico e avaliação mensal.

## Decisões já tomadas (não mudar sem perguntar)
- Tecnologias: **Python, Django, SQLite**, hospedagem no **PythonAnywhere**.
- Nível piloto: **A1** (Unidade 1 "Primi contatti" e Unidade 2 "Io e la mia famiglia").
- Nomes das unidades em **italiano**.
- Dever de casa **opcional**.
- Mídia por **links** (YouTube, Google Drive), sem upload de arquivos.
- Custo mínimo: tudo gratuito.
- As telas e o escopo do MVP foram aprovados pela Izabella sem mudanças.

## Toda lição tem
título, objetivo, material (link) e ordem dentro da unidade.
Às vezes tem: dever de casa, áudio, vídeo, exercícios extras.

## Como trabalhar neste projeto
- Quem programa está aprendendo Django (seguiu o Django Girls). Explique as
  decisões em português simples.
- Antes de programar, proponha um plano curto e espere aprovação.
- Depois de aprovado, construa a funcionalidade inteira, sem parar a cada passo.
- Siga os rascunhos das telas em `docs/`.
- Mantenha o código simples e comentado em português.
- O repositório é **público**: nunca coloque senhas, chaves ou dados reais de alunos.
- Ao terminar, diga como rodar e testar no computador e registre a sessão em `NOTAS.md`.
