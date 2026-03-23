from django.db import migrations
from django.utils.translation import gettext as _
from django.contrib.contenttypes.models import ContentType
from django.contrib.auth.models import Permission
from django.db import connection


class Migration(migrations.Migration):
    """
    As this is an initial migration for the Bulk HTML From CSV Exporter ETL Module, you need to run the following to reverse the migrations within it:
    python manage.py migrate arches_he_data_transformation zero
    For more information read the Django documentation on migrations: https://docs.djangoproject.com/en/4.2/topics/migrations/
    """

    initial = True

    dependencies = [
        ("models", "11499_add_editlog_resourceinstance_idx"),
        ("guardian", "0001_initial"),
    ]

    def add_extended_file_datatype(apps, schema_editor):
        '''Registers the ExtendedFileListDataType datatype.'''
        DDataType = apps.get_model("models", "DDataType")
        Widget = apps.get_model("models", "Widget")

        try:
            widget = Widget.objects.get(name="file-extended")
        except Widget.DoesNotExist:
            widget = None

        DDataType.objects.get_or_create(
            datatype="extended-file-list-datatype",
            defaults={
                "iconclass": "fa fa-file-image-o",
                "modulename": "extended_file_list_datatype.py",
                "classname": "ExtendedFileListDataType",
                "defaultwidget": widget,
                "defaultconfig": {
                    "maxFiles": 1,
                    "imagesOnly": False,
                    "activateMax": False,
                    "maxFileSize": None,
                },
                "configcomponent": "views/components/datatypes/file-list",
                "configname": "file-list-datatype-config",
                "isgeometric": False,
                "issearchable": True,
            },
        )
        

    def remove_extended_file_datatype(apps, schema_editor):
        '''Removes the ExtendedFileListDataType datatype.'''
        DDataType = apps.get_model("models", "DDataType")
        DDataType.objects.filter(datatype="extended-file-list-datatype").delete()

    def migrate(apps, schema_editor, with_create_permissions=True):
        Migration.add_extended_file_datatype(apps, schema_editor)


    def reverse_migrate(apps, schema_editor, with_create_permissions=True):
        Migration.remove_extended_file_datatype(apps, schema_editor)


    operations = [migrations.RunPython(migrate, reverse_code=reverse_migrate)]