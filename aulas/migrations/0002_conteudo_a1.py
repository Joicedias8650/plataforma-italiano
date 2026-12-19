"""Carrega os níveis e o conteúdo do nível piloto A1 (de docs/estrutura.md).

Roda sozinha no "python manage.py migrate". Depois, a Isa edita tudo pela biblioteca.
"""

from django.db import migrations

NIVEIS = ["A1", "A2", "B1", "B2", "C1"]

A1 = [
    (1, "Primi contatti", [
        ("Saudações", "Cumprimentar e se despedir em situações formais e informais."),
        ("Apresentar-se", "Dizer nome, idade e de onde é."),
        ("As horas", 'Perguntar e dizer as horas ("Che ore sono?").'),
        ("Pronúncia", "Pronunciar o alfabeto e os sons básicos do italiano."),
    ]),
    (2, "Io e la mia famiglia", [
        ("A família", "Apresentar os membros da família e dizer nome e idade de cada um."),
        ("Descrever pessoas", "Descrever aparência e personalidade de familiares e amigos."),
        ("Possessivos", "Usar mio, tuo, suo corretamente com nomes de família."),
    ]),
]


def carregar(apps, schema_editor):
    Nivel = apps.get_model("aulas", "Nivel")
    Unidade = apps.get_model("aulas", "Unidade")
    Licao = apps.get_model("aulas", "Licao")

    for ordem, codigo in enumerate(NIVEIS, start=1):
        Nivel.objects.get_or_create(codigo=codigo, defaults={"ordem": ordem})

    a1 = Nivel.objects.get(codigo="A1")
    for numero, nome, licoes in A1:
        unidade, _ = Unidade.objects.get_or_create(nivel=a1, numero=numero, defaults={"nome": nome})
        for ordem, (titulo, objetivo) in enumerate(licoes, start=1):
            Licao.objects.get_or_create(
                unidade=unidade, ordem=ordem,
                defaults={"titulo": titulo, "objetivo": objetivo},
            )


def desfazer(apps, schema_editor):
    apps.get_model("aulas", "Nivel").objects.filter(codigo__in=NIVEIS).delete()


class Migration(migrations.Migration):
    dependencies = [("aulas", "0001_initial")]
    operations = [migrations.RunPython(carregar, desfazer)]
