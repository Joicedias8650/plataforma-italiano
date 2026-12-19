#!/usr/bin/env bash
# Instala ou atualiza a plataforma no PythonAnywhere.
#
# Uso, num console Bash do PythonAnywhere, dentro da pasta do projeto:
#     bash deploy/pythonanywhere.sh
#
# Pode rodar quantas vezes quiser: ele só cria o que ainda não existe.
# Antes da primeira vez, crie o web app na aba "Web" (Manual configuration).
set -euo pipefail

PYTHON="${PYTHON:-python3.12}"
PROJETO="$(cd "$(dirname "$0")/.." && pwd)"
HOST="${USER}.pythonanywhere.com"
WSGI="/var/www/${USER}_pythonanywhere_com_wsgi.py"
CHAVE="${HOME}/.plataforma_chave_secreta"

cd "$PROJETO"
echo "==> Projeto em $PROJETO"

# 1. Ambiente virtual com o Django
if [ ! -d .venv ]; then
    echo "==> Criando o ambiente virtual com $PYTHON"
    "$PYTHON" -m venv .venv
fi
source .venv/bin/activate
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

# 2. Chave secreta: gerada aqui no servidor, fica fora do GitHub
if [ ! -f "$CHAVE" ]; then
    echo "==> Gerando a chave secreta"
    python -c "import secrets; print(secrets.token_urlsafe(50))" > "$CHAVE"
    chmod 600 "$CHAVE"
fi

export DJANGO_SECRET_KEY="$(cat "$CHAVE")"
export DJANGO_DEBUG=0
export DJANGO_ALLOWED_HOSTS="$HOST"

# 3. Banco de dados e arquivos de estilo
python manage.py migrate --noinput
python manage.py collectstatic --noinput --verbosity 0

# 4. Login da professora (sem senha: a senha é criada depois, por ela mesma)
if ! python manage.py shell -c "from django.contrib.auth.models import User; import sys; sys.exit(0 if User.objects.filter(username='izabella').exists() else 1)"; then
    echo "==> Criando o login da professora: izabella"
    python manage.py createsuperuser --noinput --username izabella --email ""
    python manage.py shell -c "from django.contrib.auth.models import User; u = User.objects.get(username='izabella'); u.first_name = 'Izabella'; u.save()"
fi

# 5. Arquivo WSGI: é ele que liga o site ao Django
if [ -f "$WSGI" ]; then
    echo "==> Configurando $WSGI"
    cat > "$WSGI" <<EOF
# Arquivo criado por deploy/pythonanywhere.sh
import os
import sys

caminho = "$PROJETO"
if caminho not in sys.path:
    sys.path.insert(0, caminho)

with open("$CHAVE") as arquivo:
    os.environ["DJANGO_SECRET_KEY"] = arquivo.read().strip()
os.environ["DJANGO_DEBUG"] = "0"
os.environ["DJANGO_ALLOWED_HOSTS"] = "$HOST"
os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
EOF
else
    echo "!! Não achei $WSGI. Crie o web app na aba Web (Manual configuration) e rode de novo."
fi

echo
echo "Pronto! Na aba Web, confira:"
echo "  Virtualenv:   $PROJETO/.venv"
echo "  Static files: URL /static/  ->  $PROJETO/staticfiles"
echo "Depois clique em Reload e abra https://$HOST"
