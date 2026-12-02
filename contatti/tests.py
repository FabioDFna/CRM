from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse

from .admin import DipendenteAdmin
from .models import (
    Attivita,
    Cliente,
    Contatto,
    Dipendente,
    Offerta,
    Progetto,
    RuoloDipendente,
    StatoAttivita,
    StatoOfferta,
    StatoProgetto,
)
from .permissions import ADMIN_GROUP_NAME, EMPLOYEE_GROUP_NAME


class AccessoCrmTests(TestCase):
    # Crea un account amministratore di prova separato dal database reale.
    def setUp(self):
        modello_utente = get_user_model()
        self.utente = modello_utente.objects.create_user(
            username="utente-prova",
            password="password-di-prova",
        )
        gruppo_admin, _ = Group.objects.get_or_create(name=ADMIN_GROUP_NAME)
        self.utente.groups.add(gruppo_admin)

    def test_pagine_e_api_richiedono_accesso(self):
        # Le API sono protette quanto le pagine perché possono contenere dati CRM.
        for nome_url in (
            "dashboard",
            "elenco_contatti",
            "api_dashboard",
            "api_notizie_finanziarie",
        ):
            risposta = self.client.get(reverse(nome_url))
            self.assertRedirects(
                risposta,
                f"{reverse('login')}?next={reverse(nome_url)}",
            )

    def test_login_valido_apre_la_dashboard(self):
        risposta = self.client.post(
            reverse("login"),
            {
                "username": "utente-prova",
                "password": "password-di-prova",
            },
        )

        self.assertRedirects(risposta, reverse("dashboard"))
        risposta_dashboard = self.client.get(reverse("dashboard"))
        self.assertEqual(risposta_dashboard.status_code, 200)

    def test_logout_termina_la_sessione(self):
        self.client.force_login(self.utente)

        risposta = self.client.post(reverse("logout"))

        self.assertRedirects(risposta, reverse("login"))
        risposta_dashboard = self.client.get(reverse("dashboard"))
        self.assertRedirects(
            risposta_dashboard,
            f"{reverse('login')}?next={reverse('dashboard')}",
        )


class PermessiRuoliTests(TestCase):
    def setUp(self):
        modello_utente = get_user_model()
        self.utente_dipendente = modello_utente.objects.create_user(
            username="dipendente",
            email="dipendente@example.test",
            password="password-di-prova",
        )
        gruppo_dipendente, _ = Group.objects.get_or_create(
            name=EMPLOYEE_GROUP_NAME
        )
        self.utente_dipendente.groups.add(gruppo_dipendente)

        self.utente_admin = modello_utente.objects.create_user(
            username="admin-crm",
            password="password-di-prova",
        )
        gruppo_admin, _ = Group.objects.get_or_create(name=ADMIN_GROUP_NAME)
        self.utente_admin.groups.add(gruppo_admin)

        self.ruolo_dipendente = RuoloDipendente.objects.create(nome="Commerciale")
        self.stato_progetto = StatoProgetto.objects.create(nome="In corso")
        self.stato_offerta = StatoOfferta.objects.create(nome="Accettata")
        self.stato_attivita = StatoAttivita.objects.create(nome="Da fare")
        self.stato_completata = StatoAttivita.objects.create(nome="Completata")

        self.attivita_dipendente = self.crea_attivita(
            self.utente_dipendente,
            "Attività assegnata",
        )
        self.attivita_altra = self.crea_attivita(
            modello_utente.objects.create_user(
                username="altro-dipendente",
                email="altro@example.test",
                password="password-di-prova",
            ),
            "Attività di un altro dipendente",
        )

    def crea_attivita(self, utente, titolo):
        # Costruisce i collegamenti minimi richiesti dal modello Attivita.
        dipendente = Dipendente.objects.create(
            nome=utente.username,
            cognome="Prova",
            email=utente.email,
            ruolo=self.ruolo_dipendente,
            utente=utente,
        )
        contatto = Contatto.objects.create(
            nome="Cliente",
            cognome=titolo,
            email=f"{utente.username}@clienti.example.test",
            telefono="000",
        )
        cliente = Cliente.objects.create(
            nome=contatto.nome,
            cognome=contatto.cognome,
            email=contatto.email,
            telefono=contatto.telefono,
            indirizzo="",
            citta="",
            provincia="",
            cap="",
            contatto=contatto,
        )
        progetto = Progetto.objects.create(
            titolo=f"Progetto {titolo}",
            cliente=cliente,
            stato=self.stato_progetto,
        )
        offerta = Offerta.objects.create(
            progetto=progetto,
            titolo=f"Offerta {titolo}",
            importo="100.00",
            stato=self.stato_offerta,
        )
        return Attivita.objects.create(
            offerta=offerta,
            progetto=progetto,
            dipendente=dipendente,
            titolo=titolo,
            stato=self.stato_attivita,
        )

    def test_dipendente_vede_solo_le_attivita_assegnate(self):
        self.client.force_login(self.utente_dipendente)

        risposta = self.client.get(reverse("elenco_attivita"))

        self.assertEqual(risposta.status_code, 200)
        self.assertContains(risposta, "Attività assegnata")
        self.assertNotContains(risposta, "Attività di un altro dipendente")

    def test_dipendente_non_apre_le_pagine_amministrative(self):
        self.client.force_login(self.utente_dipendente)

        for nome_url in (
            "elenco_clienti",
            "api_dashboard",
            "api_notizie_finanziarie",
        ):
            risposta = self.client.get(reverse(nome_url))
            self.assertEqual(risposta.status_code, 403)

    def test_dipendente_aggiorna_solo_la_propria_attivita(self):
        self.client.force_login(self.utente_dipendente)

        risposta_propria = self.client.post(
            reverse(
                "aggiorna_stato_attivita",
                args=[self.attivita_dipendente.pk],
            ),
            {"stato_id": self.stato_completata.pk},
        )
        risposta_altrui = self.client.post(
            reverse("aggiorna_stato_attivita", args=[self.attivita_altra.pk]),
            {"stato_id": self.stato_completata.pk},
        )

        self.assertRedirects(risposta_propria, reverse("elenco_attivita"))
        self.assertEqual(risposta_altrui.status_code, 404)
        self.attivita_dipendente.refresh_from_db()
        self.attivita_altra.refresh_from_db()
        self.assertEqual(self.attivita_dipendente.stato, self.stato_completata)
        self.assertEqual(self.attivita_altra.stato, self.stato_attivita)

    def test_admin_crm_puo_aprire_le_pagine_amministrative(self):
        self.client.force_login(self.utente_admin)

        risposta = self.client.get(reverse("elenco_clienti"))

        self.assertEqual(risposta.status_code, 200)

    def test_account_senza_ruolo_non_puo_aprire_il_crm(self):
        utente_senza_ruolo = get_user_model().objects.create_user(
            username="senza-ruolo",
            password="password-di-prova",
        )
        self.client.force_login(utente_senza_ruolo)

        risposta = self.client.get(reverse("elenco_clienti"))

        self.assertEqual(risposta.status_code, 403)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_creazione_dipendente_assegna_il_gruppo_e_non_abilita_admin(self):
        richiesta = RequestFactory().post("/admin/contatti/dipendente/add/")
        richiesta.user = self.utente_admin
        dipendente = Dipendente(
            nome="Nuovo",
            cognome="Dipendente",
            email="nuovo@example.test",
            ruolo=self.ruolo_dipendente,
        )
        amministrazione_dipendenti = DipendenteAdmin(Dipendente, admin.site)

        amministrazione_dipendenti.save_model(
            richiesta,
            dipendente,
            form=None,
            change=False,
        )

        dipendente.utente.refresh_from_db()
        self.assertTrue(
            dipendente.utente.groups.filter(name=EMPLOYEE_GROUP_NAME).exists()
        )
        self.assertFalse(dipendente.utente.is_staff)
