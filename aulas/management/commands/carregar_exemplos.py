"""Cria alunos de exemplo (nomes inventados) para testar a plataforma no computador.

Uso:
    python manage.py carregar_exemplos --senha UMA_SENHA_QUALQUER

Cria 4 alunos com algumas aulas registradas. A aluna "Ana Souza" ganha o login
"ana.exemplo" com a senha informada, para testar a área do aluno.
Só funciona com o modo de desenvolvimento ligado (DEBUG), nunca no servidor.
"""

from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from aulas.models import Aluno, Aula, Avaliacao, Licao, Nivel

EXEMPLOS = [
    # nome, horário, quantas lições já fez
    ("Ana Souza", "Terças, 19h", 2),
    ("Marcos Lima", "Quartas, 18h", 4),
    ("Júlia Rocha", "Quintas, 20h", 3),
    ("Pedro Alves", "Sábados, 10h", 6),
]


class Command(BaseCommand):
    help = "Cria alunos de exemplo para testar a plataforma (só em desenvolvimento)."

    def add_arguments(self, parser):
        parser.add_argument("--senha", required=True, help="Senha do login de teste ana.exemplo")

    def handle(self, *args, senha, **options):
        if not settings.DEBUG:
            raise CommandError("Este comando só roda em desenvolvimento (DEBUG ligado).")

        a1 = Nivel.objects.get(codigo="A1")
        licoes = list(Licao.objects.filter(unidade__nivel=a1))
        hoje = timezone.localdate()

        for nome, horario, feitas in EXEMPLOS:
            aluno, criado = Aluno.objects.get_or_create(
                nome=nome, defaults={"nivel": a1, "horario": horario}
            )
            if not criado:
                continue
            for i, licao in enumerate(licoes[:feitas]):
                Aula.objects.create(
                    aluno=aluno, licao=licao,
                    data=hoje - timedelta(days=7 * (feitas - i)),
                    dever="Revisar o vocabulário da lição." if i % 2 == 0 else "",
                    dif_pronuncia=(i == 1),
                )
            Avaliacao.objects.create(
                aluno=aluno, mes=hoje.replace(day=1), fala=3, escuta=4, leitura=4, escrita=3
            )

        User = get_user_model()
        login, _ = User.objects.get_or_create(username="ana.exemplo", defaults={"first_name": "Ana"})
        login.set_password(senha)
        login.save()
        ana = Aluno.objects.get(nome="Ana Souza")
        ana.usuario = login
        ana.save()

        self.stdout.write(self.style.SUCCESS(
            "Pronto! 4 alunos de exemplo criados. Login de aluna para teste: ana.exemplo"
        ))
