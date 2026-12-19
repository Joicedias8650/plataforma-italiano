"""Área de administração: onde a Isa cadastra lições e alunos sem mexer em código.

Endereço: /admin/
"""

from django import forms
from django.contrib import admin
from django.contrib.auth import get_user_model

from .models import Aluno, Aula, Avaliacao, Licao, Nivel, Unidade

User = get_user_model()

admin.site.site_header = "Plataforma Italiano · Administração"
admin.site.site_title = "Plataforma Italiano"
admin.site.index_title = "O que você quer cadastrar?"


class LicaoInline(admin.TabularInline):
    model = Licao
    fields = ["ordem", "titulo", "objetivo"]
    extra = 0


@admin.register(Nivel)
class NivelAdmin(admin.ModelAdmin):
    list_display = ["codigo", "ordem"]


@admin.register(Unidade)
class UnidadeAdmin(admin.ModelAdmin):
    list_display = ["__str__", "nivel"]
    list_filter = ["nivel"]
    inlines = [LicaoInline]


@admin.register(Licao)
class LicaoAdmin(admin.ModelAdmin):
    list_display = ["titulo", "unidade", "ordem"]
    list_filter = ["unidade__nivel", "unidade"]
    search_fields = ["titulo", "objetivo"]


class AlunoForm(forms.ModelForm):
    """Formulário do aluno com dois campos a mais para criar o login dele."""

    nome_de_usuario = forms.CharField(
        required=False, label="Usuário para o aluno entrar",
        help_text="Ex.: ana.souza. Deixe em branco se o aluno ainda não vai usar a plataforma.",
    )
    senha = forms.CharField(
        required=False, label="Senha",
        widget=forms.PasswordInput(render_value=False),
        help_text="Preencha só para criar o login ou trocar a senha.",
    )

    class Meta:
        model = Aluno
        fields = ["nome", "nivel", "horario", "status"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.usuario:
            self.fields["nome_de_usuario"].initial = self.instance.usuario.username

    def clean(self):
        dados = super().clean()
        usuario = dados.get("nome_de_usuario")
        senha = dados.get("senha")
        login_atual = self.instance.usuario if self.instance.pk else None
        if usuario:
            outro = User.objects.filter(username=usuario)
            if login_atual:
                outro = outro.exclude(pk=login_atual.pk)
            if outro.exists():
                self.add_error("nome_de_usuario", "Esse usuário já existe. Escolha outro.")
            if not login_atual and not senha:
                self.add_error("senha", "Para criar o login, defina uma senha.")
        return dados


@admin.register(Aluno)
class AlunoAdmin(admin.ModelAdmin):
    form = AlunoForm
    list_display = ["nome", "nivel", "horario", "status", "tem_login"]
    list_filter = ["status", "nivel"]
    search_fields = ["nome"]

    @admin.display(boolean=True, description="Tem login?")
    def tem_login(self, aluno):
        return aluno.usuario is not None

    def save_model(self, request, aluno, form, change):
        """Salva o aluno e cria (ou atualiza) o login dele."""
        usuario = form.cleaned_data.get("nome_de_usuario")
        senha = form.cleaned_data.get("senha")
        if usuario:
            login = aluno.usuario or User(username=usuario)
            login.username = usuario
            login.first_name = aluno.nome.split()[0] if aluno.nome else ""
            if senha:
                login.set_password(senha)
            login.save()
            aluno.usuario = login
        super().save_model(request, aluno, form, change)


@admin.register(Aula)
class AulaAdmin(admin.ModelAdmin):
    list_display = ["data", "aluno", "licao", "presente"]
    list_filter = ["presente", "aluno"]
    date_hierarchy = "data"


@admin.register(Avaliacao)
class AvaliacaoAdmin(admin.ModelAdmin):
    list_display = ["aluno", "mes", "fala", "escuta", "leitura", "escrita"]
    list_filter = ["aluno"]
