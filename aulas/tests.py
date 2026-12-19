"""Testes automáticos. Rode com: python manage.py test"""

import datetime

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .admin import AlunoForm
from .models import Aluno, Aula, Licao, Nivel

User = get_user_model()


class Base(TestCase):
    """Prepara uma professora, uma aluna com login e o conteúdo do A1."""

    def setUp(self):
        self.a1 = Nivel.objects.get(codigo="A1")
        self.licoes = list(Licao.objects.filter(unidade__nivel=self.a1))
        self.professora = User.objects.create_user("izabella", password="x", is_staff=True, first_name="Izabella")
        login_aluna = User.objects.create_user("ana", password="x")
        self.ana = Aluno.objects.create(nome="Ana Souza", nivel=self.a1, horario="Terças, 19h", usuario=login_aluna)

    def dar_aula(self, licao, presente=True, **extra):
        return Aula.objects.create(aluno=self.ana, licao=licao, data=datetime.date(2026, 12, 1), presente=presente, **extra)


class ConteudoTeste(Base):
    def test_conteudo_do_a1_foi_carregado(self):
        self.assertEqual(Nivel.objects.count(), 5)
        self.assertEqual(len(self.licoes), 7)
        self.assertEqual(self.licoes[0].unidade.nome, "Primi contatti")
        self.assertEqual(self.licoes[0].titulo, "Saudações")
        self.assertEqual(self.licoes[-1].titulo, "Possessivos")


class TrilhaTeste(Base):
    def test_comeca_pela_primeira_licao(self):
        self.assertEqual(self.ana.proxima_licao(), self.licoes[0])

    def test_avanca_depois_da_aula(self):
        self.dar_aula(self.licoes[0])
        self.assertEqual(self.ana.proxima_licao(), self.licoes[1])

    def test_falta_nao_conta_como_licao_feita(self):
        self.dar_aula(self.licoes[0], presente=False)
        self.assertEqual(self.ana.proxima_licao(), self.licoes[0])

    def test_passa_para_a_unidade_2(self):
        for licao in self.licoes[:4]:
            self.dar_aula(licao)
        self.assertEqual(self.ana.proxima_licao().unidade.numero, 2)

    def test_nivel_concluido(self):
        for licao in self.licoes:
            self.dar_aula(licao)
        self.assertIsNone(self.ana.proxima_licao())

    def test_resumo(self):
        self.dar_aula(self.licoes[0], dif_pronuncia=True)
        self.dar_aula(self.licoes[1], presente=False)
        resumo = self.ana.resumo()
        self.assertEqual(resumo["total"], 2)
        self.assertEqual(resumo["presentes"], 1)
        self.assertEqual(resumo["mais_dificil"], "Pronúncia")


class ProfessoraTeste(Base):
    def setUp(self):
        super().setUp()
        self.client.login(username="izabella", password="x")

    def test_telas_abrem(self):
        for url in [
            reverse("painel"),
            reverse("ficha_aluno", args=[self.ana.pk]),
            reverse("registrar_aula", args=[self.ana.pk]),
            reverse("avaliar_aluno", args=[self.ana.pk]),
            reverse("biblioteca"),
            reverse("biblioteca_licao", args=["A1", self.licoes[2].pk]),
            reverse("biblioteca_nivel", args=["B1"]),
        ]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_painel_mostra_proxima_licao(self):
        resposta = self.client.get(reverse("painel"))
        self.assertContains(resposta, "Ana Souza")
        self.assertContains(resposta, "Saudações")

    def test_registrar_aula_ja_sugere_a_licao(self):
        resposta = self.client.get(reverse("registrar_aula", args=[self.ana.pk]))
        self.assertContains(resposta, "Saudações (sugerida)")

    def test_registrar_aula_salva_e_avanca_a_trilha(self):
        resposta = self.client.post(reverse("registrar_aula", args=[self.ana.pk]), {
            "licao": self.licoes[0].pk, "data": "2026-12-19", "presente": "True",
            "dever": "Escrever 5 frases.", "dif_pronuncia": "on",
        })
        self.assertRedirects(resposta, reverse("painel"))
        aula = self.ana.aulas.get()
        self.assertTrue(aula.presente)
        self.assertTrue(aula.dif_pronuncia)
        self.assertEqual(self.ana.proxima_licao(), self.licoes[1])

    def test_registrar_falta(self):
        self.client.post(reverse("registrar_aula", args=[self.ana.pk]), {
            "licao": self.licoes[0].pk, "data": "2026-12-19", "presente": "False",
        })
        self.assertFalse(self.ana.aulas.get().presente)

    def test_avaliacao_mensal(self):
        url = reverse("avaliar_aluno", args=[self.ana.pk])
        self.client.post(url, {"fala": 3, "escuta": 4, "leitura": 4, "escrita": 3})
        self.client.post(url, {"fala": 5, "escuta": 4, "leitura": 4, "escrita": 3})
        self.assertEqual(self.ana.avaliacoes.count(), 1)  # o mesmo mês é atualizado, não duplicado
        self.assertEqual(self.ana.avaliacoes.get().fala, 5)

    def test_nota_fora_de_1_a_5_e_recusada(self):
        self.client.post(reverse("avaliar_aluno", args=[self.ana.pk]), {"fala": 9, "escuta": 4, "leitura": 4, "escrita": 3})
        self.assertEqual(self.ana.avaliacoes.count(), 0)


class AlunoTeste(Base):
    def setUp(self):
        super().setUp()
        self.client.login(username="ana", password="x")

    def test_login_leva_para_a_area_do_aluno(self):
        self.assertRedirects(self.client.get(reverse("inicio")), reverse("area_aluno"))

    def test_area_do_aluno(self):
        self.dar_aula(self.licoes[0], dever="Escrever uma apresentação.")
        resposta = self.client.get(reverse("area_aluno"))
        self.assertContains(resposta, "Ciao, Ana!")
        self.assertContains(resposta, "Apresentar-se")  # próxima aula
        self.assertContains(resposta, "Escrever uma apresentação.")

    def test_aluno_nao_entra_nas_telas_da_professora(self):
        for url in [reverse("painel"), reverse("biblioteca"), reverse("ficha_aluno", args=[self.ana.pk])]:
            self.assertRedirects(self.client.get(url), reverse("area_aluno"))

    def test_aluno_ve_licao_que_ja_fez_e_a_proxima(self):
        self.dar_aula(self.licoes[0])
        self.assertEqual(self.client.get(reverse("licao_aluno", args=[self.licoes[0].pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("licao_aluno", args=[self.licoes[1].pk])).status_code, 200)

    def test_aluno_nao_ve_licao_futura(self):
        self.assertEqual(self.client.get(reverse("licao_aluno", args=[self.licoes[5].pk])).status_code, 404)


class SemLoginTeste(TestCase):
    def test_quem_nao_entrou_vai_para_o_login(self):
        resposta = self.client.get(reverse("painel"))
        self.assertEqual(resposta.status_code, 302)
        self.assertIn(reverse("entrar"), resposta.url)


class CadastroDeAlunoTeste(TestCase):
    def test_formulario_exige_senha_para_criar_login(self):
        a1 = Nivel.objects.get(codigo="A1")
        form = AlunoForm(data={"nome": "Bia", "nivel": a1.pk, "status": "ativo", "nome_de_usuario": "bia"})
        self.assertFalse(form.is_valid())
        self.assertIn("senha", form.errors)

    def test_admin_cria_login_do_aluno(self):
        User.objects.create_superuser("izabella", password="x")
        self.client.login(username="izabella", password="x")
        a1 = Nivel.objects.get(codigo="A1")
        self.client.post(reverse("admin:aulas_aluno_add"), {
            "nome": "Bia Costa", "nivel": a1.pk, "horario": "", "status": "ativo",
            "nome_de_usuario": "bia", "senha": "senha-de-teste-123",
        })
        bia = Aluno.objects.get(nome="Bia Costa")
        self.assertEqual(bia.usuario.username, "bia")
        self.assertTrue(bia.usuario.check_password("senha-de-teste-123"))
        self.assertFalse(bia.usuario.is_staff)
