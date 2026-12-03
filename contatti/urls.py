from django.urls import path
from . import views
from .permissions import crm_admin_required, crm_user_required

# Indirizzi dell'app contatti.
# path vuoto: /contatti/ chiama la vista elenco_contatti.
# Il nome serve per ritrovare questo indirizzo dal codice, senza scriverlo a mano.
# I decoratori verificano i permessi anche quando si apre direttamente un URL.
urlpatterns = [
    path("", crm_admin_required(views.elenco_contatti), name="elenco_contatti"),
    # <int:contatto_id> prende il numero nell'indirizzo, per esempio 1 in /contatti/1/.
    path(
        "<int:contatto_id>/",
        crm_admin_required(views.scheda_contatto),
        name="scheda_contatto",
    ),
    # Il modulo dell'elenco invia qui sia il contatto nuovo sia la modifica.
    path("salva/", crm_admin_required(views.salva_contatto), name="salva_contatto"),
    # /contatti/1/elimina/ riceve la conferma e lo segna come eliminato.
    path(
        "<int:contatto_id>/elimina/",
        crm_admin_required(views.elimina_contatto),
        name="elimina_contatto",
    ),
    # /contatti/1/rendi-cliente/ riceve la conferma e crea il cliente.
    path(
        "<int:contatto_id>/rendi-cliente/",
        crm_admin_required(views.rendi_cliente),
        name="rendi_cliente",
    ),
    # /contatti/clienti/3/ è la scheda del cliente 3.
    path(
        "clienti/<int:cliente_id>/",
        crm_admin_required(views.scheda_cliente),
        name="scheda_cliente",
    ),
    # /contatti/clienti/3/progetto/ riceve il titolo e crea il progetto di quel cliente.
    path(
        "clienti/<int:cliente_id>/progetto/",
        crm_admin_required(views.salva_progetto),
        name="salva_progetto",
    ),
    # /contatti/clienti/3/offerta/ crea l'offerta sul progetto indicato nel modulo.
    path(
        "clienti/<int:cliente_id>/offerta/",
        crm_admin_required(views.salva_offerta),
        name="salva_offerta",
    ),
    # /contatti/clienti/3/offerta/8/stato/ cambia lo stato dell'offerta 8.
    path(
        "clienti/<int:cliente_id>/offerta/<int:offerta_id>/stato/",
        crm_admin_required(views.aggiorna_stato_offerta),
        name="aggiorna_stato_offerta",
    ),
    # pagine elenchi
    path(
        "progetti/",
        crm_admin_required(views.elenco_progetti),
        name="elenco_progetti",
    ),
    path(
        "progetti/crea/",
        crm_admin_required(views.crea_progetto),
        name="crea_progetto",
    ),
    path(
        "progetti/<int:progetto_id>/modifica/",
        crm_admin_required(views.modifica_progetto),
        name="modifica_progetto",
    ),
    path(
        "offerte/",
        crm_admin_required(views.sezione),
        {"titolo": "Offerte"},
        name="elenco_offerte",
    ),
    path(
        "attivita/",
        crm_user_required(views.elenco_attivita),
        name="elenco_attivita",
    ),
    path(
        "attivita/<int:attivita_id>/stato/",
        crm_user_required(views.aggiorna_stato_attivita),
        name="aggiorna_stato_attivita",
    ),
    path(
        "dipendenti/",
        crm_admin_required(views.sezione),
        {"titolo": "Dipendenti"},
        name="elenco_dipendenti",
    ),
    # Pagine di configurazione riservate agli amministratori del CRM.
    path(
        "impostazioni/ruoli/",
        crm_admin_required(views.elenco_impostazione),
        {"chiave": "ruoli"},
        name="impostazioni_ruoli",
    ),
    path(
        "impostazioni/stati-progetto/",
        crm_admin_required(views.elenco_impostazione),
        {"chiave": "stati-progetto"},
        name="impostazioni_stati_progetto",
    ),
    path(
        "impostazioni/stati-offerta/",
        crm_admin_required(views.elenco_impostazione),
        {"chiave": "stati-offerta"},
        name="impostazioni_stati_offerta",
    ),
    path(
        "impostazioni/stati-attivita/",
        crm_admin_required(views.elenco_impostazione),
        {"chiave": "stati-attivita"},
        name="impostazioni_stati_attivita",
    ),
    # L'elenco clienti e le assegnazioni restano riservati agli amministratori.
    path("clienti/", crm_admin_required(views.elenco_clienti), name="elenco_clienti"),
    path(
        "clienti/<int:cliente_id>/attivita/<int:attivita_id>/assegna/",
        crm_admin_required(views.assegna_attivita),
        name="assegna_attivita",
    ),
]
