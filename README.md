# Plataforma Italiano

Plataforma para organizar conteúdo, alunos e diário de aulas de italiano.

## Módulos do MVP

1. **Biblioteca de conteúdo**: material organizado em Nível → Unidade → Lição
2. **Alunos**: ficha com nível, horário e status
3. **Trilha**: a plataforma mostra sozinha a próxima lição de cada aluno
4. **Diário de aula**: botão "Aula dada" com 1 clique
5. **Desenvolvimento do aluno**: histórico e avaliação mensal

## Tecnologias

Python, Django 5.2, SQLite, PythonAnywhere

## Telas

| Endereço | Quem vê | O que é |
|---|---|---|
| `/entrar/` | todos | Login com usuário e senha |
| `/alunos/` | professora | Painel com a próxima lição de cada aluno |
| `/alunos/<n>/aula/` | professora | Registrar aula ("Aula dada") |
| `/alunos/<n>/` | professora | Ficha do aluno: histórico, avaliação e resumo |
| `/alunos/<n>/avaliar/` | professora | Avaliação do mês (notas de 1 a 5) |
| `/biblioteca/` | professora | Biblioteca de lições por nível |
| `/minha-area/` | aluno | Área do aluno (feita para o celular) |
| `/admin/` | professora | Cadastrar e editar lições, alunos e logins |

## Como rodar no computador (Linux)

Na primeira vez:

```bash
cd plataforma-italiano
python3 -m venv .venv                 # cria o ambiente virtual
source .venv/bin/activate             # liga o ambiente virtual
pip install -r requirements.txt       # instala o Django
python manage.py migrate              # cria o banco e já carrega o conteúdo do A1
python manage.py createsuperuser      # cria o login da professora
```

Para testar com alunos de exemplo (nomes inventados), rode também:

```bash
python manage.py carregar_exemplos --senha ESCOLHA_UMA_SENHA
```

Isso cria 4 alunos e o login de aluna `ana.exemplo`, com a senha que você escolheu.

Para abrir o site:

```bash
source .venv/bin/activate
python manage.py runserver
```

Depois abra http://127.0.0.1:8000 no navegador e entre com o login da professora.
Para ver a área do aluno, saia e entre com `ana.exemplo`.

Para rodar os testes automáticos:

```bash
python manage.py test
```

## Como cadastrar um aluno com login

1. Entre em http://127.0.0.1:8000/admin/ com o login da professora.
2. Vá em **Alunos › Adicionar**.
3. Preencha nome, nível, horário e, no final, **usuário** e **senha** do aluno.
4. Salve e passe o usuário e a senha para o aluno.

## Publicar no PythonAnywhere (resumo)

1. Crie uma conta gratuita em pythonanywhere.com.
2. Num console Bash de lá: `git clone https://github.com/Joicedias8650/plataforma-italiano`,
   crie o ambiente virtual e rode `pip install -r requirements.txt`, `python manage.py migrate`,
   `python manage.py collectstatic` e `python manage.py createsuperuser`.
3. Na aba **Web**, crie um app "Manual configuration" com o mesmo Python.
4. No arquivo WSGI de lá, defina antes de carregar o Django:
   `DJANGO_SECRET_KEY` (uma chave longa e secreta), `DJANGO_DEBUG=0` e
   `DJANGO_ALLOWED_HOSTS=seuusuario.pythonanywhere.com`.
5. Em **Static files**, ligue `/static/` à pasta `staticfiles`.

**Nunca** coloque a chave secreta, senhas ou dados de alunos no GitHub: este repositório é público.
