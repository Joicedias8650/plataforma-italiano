"""Modelos (tabelas do banco de dados) da Plataforma Italiano.

Organização do conteúdo: Nível → Unidade → Lição.
Cada aluno tem um nível; cada aula dada fica registrada em "Aula".
"""

from collections import Counter

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Nivel(models.Model):
    """Um nível do quadro europeu: A1, A2, B1, B2, C1."""

    codigo = models.CharField("código", max_length=5, unique=True)
    ordem = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordem"]
        verbose_name = "nível"
        verbose_name_plural = "níveis"

    def __str__(self):
        return self.codigo


class Unidade(models.Model):
    """Uma unidade dentro de um nível. O nome fica em italiano."""

    nivel = models.ForeignKey(Nivel, on_delete=models.CASCADE, related_name="unidades")
    numero = models.PositiveSmallIntegerField("número")
    nome = models.CharField(max_length=100, help_text="Em italiano. Ex.: Primi contatti")

    class Meta:
        ordering = ["nivel__ordem", "numero"]
        unique_together = [("nivel", "numero")]

    def __str__(self):
        return f"{self.nivel} · Unità {self.numero} — {self.nome}"


class Licao(models.Model):
    """Uma lição. Só título, objetivo e ordem são obrigatórios."""

    unidade = models.ForeignKey(Unidade, on_delete=models.CASCADE, related_name="licoes")
    ordem = models.PositiveSmallIntegerField(help_text="Posição da lição dentro da unidade")
    titulo = models.CharField("título", max_length=100)
    objetivo = models.TextField()
    material = models.URLField("link do material", blank=True, help_text="Ex.: link do Google Drive")
    video = models.URLField("link do vídeo", blank=True, help_text="Ex.: link do YouTube")
    audio = models.URLField("link do áudio", blank=True)
    referencia_livro = models.CharField(
        "referência do livro", max_length=200, blank=True,
        help_text="Ex.: Nuovo Espresso 1 · unidade 2, faixa 5",
    )
    dever_padrao = models.TextField(
        "dever de casa padrão", blank=True,
        help_text="Opcional. Já vem preenchido quando a aula é registrada.",
    )
    exercicios_extras = models.TextField("exercícios extras", blank=True)

    class Meta:
        ordering = ["unidade__nivel__ordem", "unidade__numero", "ordem"]
        unique_together = [("unidade", "ordem")]
        verbose_name = "lição"
        verbose_name_plural = "lições"

    def __str__(self):
        return f"Unità {self.unidade.numero} · {self.titulo}"


class Aluno(models.Model):
    """Ficha do aluno. O login (usuário e senha) fica ligado em "usuario"."""

    STATUS = [("ativo", "Ativo"), ("pausado", "Pausado"), ("inativo", "Inativo")]

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="aluno", verbose_name="login",
    )
    nome = models.CharField(max_length=100)
    nivel = models.ForeignKey(Nivel, on_delete=models.PROTECT, verbose_name="nível")
    horario = models.CharField("horário", max_length=50, blank=True, help_text="Ex.: Terças, 19h")
    status = models.CharField(max_length=10, choices=STATUS, default="ativo")

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome

    @property
    def primeiro_nome(self):
        return self.nome.split()[0] if self.nome else ""

    def proxima_licao(self):
        """A trilha: a primeira lição do nível que o aluno ainda não fez.

        Só conta como feita a lição de uma aula em que o aluno estava presente.
        Devolve None quando ele já fez todas as lições do nível.
        """
        feitas = self.aulas.filter(presente=True).values_list("licao_id", flat=True)
        return (
            Licao.objects.filter(unidade__nivel=self.nivel)
            .exclude(id__in=feitas)
            .select_related("unidade")
            .first()
        )

    def ultima_aula(self):
        return self.aulas.order_by("-data", "-id").first()

    def resumo(self):
        """Números da caixa "Resumo" da ficha do aluno."""
        aulas = list(self.aulas.all())
        contagem = Counter()
        for aula in aulas:
            contagem.update(aula.dificuldades())
        mais_dificil = contagem.most_common(1)[0][0] if contagem else None
        return {
            "total": len(aulas),
            "presentes": sum(1 for a in aulas if a.presente),
            "mais_dificil": mais_dificil,
        }


class Aula(models.Model):
    """Registro de uma aula dada (o "diário de aula")."""

    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name="aulas")
    licao = models.ForeignKey(Licao, on_delete=models.PROTECT, verbose_name="lição dada")
    data = models.DateField()
    presente = models.BooleanField("presença", default=True)
    dever = models.TextField("dever de casa", blank=True)
    nota = models.CharField("nota rápida", max_length=200, blank=True)
    dif_pronuncia = models.BooleanField("pronúncia", default=False)
    dif_gramatica = models.BooleanField("gramática", default=False)
    dif_vocabulario = models.BooleanField("vocabulário", default=False)
    dif_conversacao = models.BooleanField("conversação", default=False)

    class Meta:
        ordering = ["-data", "-id"]

    def __str__(self):
        return f"{self.aluno} · {self.data:%d/%m} · {self.licao.titulo}"

    def dificuldades(self):
        """Lista com os nomes das dificuldades marcadas."""
        nomes = []
        if self.dif_pronuncia:
            nomes.append("Pronúncia")
        if self.dif_gramatica:
            nomes.append("Gramática")
        if self.dif_vocabulario:
            nomes.append("Vocabulário")
        if self.dif_conversacao:
            nomes.append("Conversação")
        return nomes


NOTA_1_A_5 = [MinValueValidator(1), MaxValueValidator(5)]


class Avaliacao(models.Model):
    """Avaliação mensal: notas de 1 a 5 em quatro habilidades."""

    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name="avaliacoes")
    mes = models.DateField("mês", help_text="Use o dia 1 do mês avaliado")
    fala = models.PositiveSmallIntegerField(validators=NOTA_1_A_5)
    escuta = models.PositiveSmallIntegerField(validators=NOTA_1_A_5)
    leitura = models.PositiveSmallIntegerField(validators=NOTA_1_A_5)
    escrita = models.PositiveSmallIntegerField(validators=NOTA_1_A_5)

    class Meta:
        ordering = ["-mes"]
        unique_together = [("aluno", "mes")]
        verbose_name = "avaliação"
        verbose_name_plural = "avaliações"

    def __str__(self):
        return f"{self.aluno} · {self.mes:%m/%Y}"
