"""Formulários das telas da professora."""

from django import forms

from .models import Aula, Avaliacao, Licao


class AulaForm(forms.ModelForm):
    """Tela "Registrar aula". Só a lição é obrigatória; o resto é opcional."""

    presente = forms.TypedChoiceField(
        label="Presença",
        choices=[(True, "Presente"), (False, "Faltou")],
        coerce=lambda valor: valor in (True, "True"),
        widget=forms.RadioSelect,
        initial=True,
    )

    class Meta:
        model = Aula
        fields = [
            "licao", "data", "presente", "dever", "nota",
            "dif_pronuncia", "dif_gramatica", "dif_vocabulario", "dif_conversacao",
        ]
        widgets = {
            "data": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "dever": forms.Textarea(attrs={"rows": 3}),
            "nota": forms.TextInput(attrs={"placeholder": 'Ex.: confunde "sono le" e "è l\'"'}),
        }

    def __init__(self, *args, aluno=None, sugerida=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Só aparecem as lições do nível do aluno.
        licoes = Licao.objects.select_related("unidade")
        if aluno is not None:
            licoes = licoes.filter(unidade__nivel=aluno.nivel)
        campo = self.fields["licao"]
        campo.queryset = licoes
        campo.empty_label = None

        def nome_da_opcao(licao):
            texto = str(licao)
            return f"{texto} (sugerida)" if sugerida and licao.pk == sugerida.pk else texto

        campo.label_from_instance = nome_da_opcao


class AvaliacaoForm(forms.ModelForm):
    """Avaliação mensal: notas de 1 a 5."""

    class Meta:
        model = Avaliacao
        fields = ["fala", "escuta", "leitura", "escrita"]
        widgets = {
            campo: forms.NumberInput(attrs={"min": 1, "max": 5})
            for campo in ["fala", "escuta", "leitura", "escrita"]
        }
