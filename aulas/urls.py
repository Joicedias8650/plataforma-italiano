"""Endereços (URLs) das telas."""

from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    # Professora
    path("alunos/", views.painel, name="painel"),
    path("alunos/<int:aluno_id>/", views.ficha_aluno, name="ficha_aluno"),
    path("alunos/<int:aluno_id>/aula/", views.registrar_aula, name="registrar_aula"),
    path("alunos/<int:aluno_id>/avaliar/", views.avaliar_aluno, name="avaliar_aluno"),
    path("biblioteca/", views.biblioteca, name="biblioteca"),
    path("biblioteca/<str:codigo_nivel>/", views.biblioteca, name="biblioteca_nivel"),
    path("biblioteca/<str:codigo_nivel>/<int:licao_id>/", views.biblioteca, name="biblioteca_licao"),
    # Aluno
    path("minha-area/", views.area_aluno, name="area_aluno"),
    path("minha-area/licao/<int:licao_id>/", views.licao_aluno, name="licao_aluno"),
]
