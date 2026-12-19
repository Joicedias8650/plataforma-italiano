"""Telas da plataforma.

Professora (usuário "equipe", is_staff): painel, registrar aula, ficha do aluno,
avaliação mensal e biblioteca.
Aluno (login ligado a uma ficha de Aluno): área do aluno e lições.
"""

from functools import wraps

from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import AulaForm, AvaliacaoForm
from .models import Aluno, Avaliacao, Licao, Nivel


def so_professora(view):
    """Deixa entrar só quem é da equipe (a professora). Aluno volta para a área dele."""

    @wraps(view)
    @login_required
    def verificar(request, *args, **kwargs):
        if not request.user.is_staff:
            return redirect("area_aluno")
        return view(request, *args, **kwargs)

    return verificar


def saudacao():
    """Buongiorno de manhã, Buonasera depois do meio-dia."""
    return "Buongiorno" if timezone.localtime().hour < 12 else "Buonasera"


@login_required
def inicio(request):
    """Depois do login: professora vai para o painel, aluno vai para a área dele."""
    if request.user.is_staff:
        return redirect("painel")
    return redirect("area_aluno")


# ---------- Telas da professora ----------


@so_professora
def painel(request):
    """Tela 1: lista de alunos ativos com a próxima lição já calculada."""
    alunos = Aluno.objects.filter(status="ativo").select_related("nivel")
    linhas = [
        {"aluno": aluno, "proxima": aluno.proxima_licao(), "ultima": aluno.ultima_aula()}
        for aluno in alunos
    ]
    nome = request.user.first_name or request.user.username
    return render(request, "aulas/painel.html", {
        "linhas": linhas,
        "saudacao": f"{saudacao()}, {nome}",
        "menu": "alunos",
    })


@so_professora
def registrar_aula(request, aluno_id):
    """Tela 2: registrar a aula. A próxima lição da trilha já vem escolhida."""
    aluno = get_object_or_404(Aluno, pk=aluno_id)
    sugerida = aluno.proxima_licao()

    if request.method == "POST":
        form = AulaForm(request.POST, aluno=aluno, sugerida=sugerida)
        if form.is_valid():
            aula = form.save(commit=False)
            aula.aluno = aluno
            aula.save()
            return redirect("painel")
    else:
        form = AulaForm(
            aluno=aluno,
            sugerida=sugerida,
            initial={
                "licao": sugerida,
                "data": timezone.localdate(),
                "dever": sugerida.dever_padrao if sugerida else "",
            },
        )
    return render(request, "aulas/registrar_aula.html", {
        "aluno": aluno, "form": form, "menu": "alunos",
    })


@so_professora
def ficha_aluno(request, aluno_id):
    """Tela 3: ficha do aluno com histórico, avaliação do mês e resumo."""
    aluno = get_object_or_404(Aluno.objects.select_related("nivel"), pk=aluno_id)
    return render(request, "aulas/ficha_aluno.html", {
        "aluno": aluno,
        "proxima": aluno.proxima_licao(),
        "aulas": aluno.aulas.select_related("licao"),
        "avaliacao": aluno.avaliacoes.first(),
        "resumo": aluno.resumo(),
        "menu": "alunos",
    })


@so_professora
def avaliar_aluno(request, aluno_id):
    """Avaliação mensal: cria ou atualiza as notas do mês atual."""
    aluno = get_object_or_404(Aluno, pk=aluno_id)
    mes = timezone.localdate().replace(day=1)
    existente = Avaliacao.objects.filter(aluno=aluno, mes=mes).first()

    if request.method == "POST":
        form = AvaliacaoForm(request.POST, instance=existente)
        if form.is_valid():
            avaliacao = form.save(commit=False)
            avaliacao.aluno = aluno
            avaliacao.mes = mes
            avaliacao.save()
            return redirect("ficha_aluno", aluno_id=aluno.pk)
    else:
        form = AvaliacaoForm(instance=existente)
    return render(request, "aulas/avaliar.html", {
        "aluno": aluno, "form": form, "mes": mes, "menu": "alunos",
    })


@so_professora
def biblioteca(request, codigo_nivel="A1", licao_id=None):
    """Tela 4: biblioteca, com as unidades do nível à esquerda e a lição à direita."""
    niveis = Nivel.objects.all()
    nivel = get_object_or_404(Nivel, codigo=codigo_nivel)
    unidades = nivel.unidades.prefetch_related("licoes")
    if licao_id:
        licao = get_object_or_404(Licao, pk=licao_id, unidade__nivel=nivel)
    else:
        licao = Licao.objects.filter(unidade__nivel=nivel).first()
    return render(request, "aulas/biblioteca.html", {
        "niveis": niveis, "nivel": nivel, "unidades": unidades,
        "licao": licao, "menu": "biblioteca",
    })


# ---------- Telas do aluno ----------


def aluno_logado(request):
    """Devolve a ficha do aluno que entrou, ou None se o login não for de aluno."""
    return getattr(request.user, "aluno", None)


@login_required
def area_aluno(request):
    """Tela 5: área do aluno (pensada para o celular)."""
    aluno = aluno_logado(request)
    if aluno is None:
        if request.user.is_staff:
            return redirect("painel")
        return render(request, "aulas/sem_ficha.html")

    vistas = aluno.aulas.filter(presente=True).select_related("licao")
    # O dever que aparece é o da última aula (se a última aula não teve dever, não aparece nada).
    ultima = aluno.ultima_aula()
    return render(request, "aulas/area_aluno.html", {
        "aluno": aluno,
        "proxima": aluno.proxima_licao(),
        "dever": ultima.dever if ultima else "",
        "vistas": vistas,
    })


@login_required
def licao_aluno(request, licao_id):
    """O aluno abre uma lição que já viu (ou a próxima) para rever vídeo e material."""
    aluno = aluno_logado(request)
    if aluno is None:
        raise Http404
    licao = get_object_or_404(Licao.objects.select_related("unidade"), pk=licao_id)
    ja_viu = aluno.aulas.filter(presente=True, licao=licao).exists()
    proxima = aluno.proxima_licao()
    if not ja_viu and licao != proxima:
        raise Http404
    return render(request, "aulas/licao_aluno.html", {"licao": licao})
