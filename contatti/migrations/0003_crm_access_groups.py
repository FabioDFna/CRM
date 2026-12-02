from django.conf import settings
from django.db import migrations


def create_access_groups(apps, schema_editor):
    # I gruppi vengono creati durante migrate, così sono disponibili nel sito e nei test.
    Group = apps.get_model("auth", "Group")
    Dipendente = apps.get_model("contatti", "Dipendente")
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    database = schema_editor.connection.alias

    Group.objects.using(database).get_or_create(name="CRM Admin")
    gruppo_dipendente, _ = Group.objects.using(database).get_or_create(
        name="CRM Dipendente"
    )

    # Gli account già collegati a un dipendente ricevono il gruppo dipendente.
    utenti_dipendenti = Dipendente.objects.using(database).filter(
        utente_id__isnull=False
    ).values_list("utente_id", flat=True)
    for utente_id in utenti_dipendenti:
        utente = User.objects.using(database).filter(pk=utente_id).first()
        if utente is None:
            continue

        gruppo_dipendente.user_set.db_manager(database).add(utente)
        # Gli account del CRM non devono ottenere accesso al Django admin.
        if not utente.is_superuser and utente.is_staff:
            utente.is_staff = False
            utente.save(update_fields=["is_staff"])


class Migration(migrations.Migration):
    dependencies = [
        ("contatti", "0002_alter_attivita_options_alter_cliente_options_and_more"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(create_access_groups, migrations.RunPython.noop),
    ]
