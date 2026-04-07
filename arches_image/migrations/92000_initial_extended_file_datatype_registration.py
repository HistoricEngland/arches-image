import uuid
from django.db import migrations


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

        widget, _ = Widget.objects.update_or_create(
            component="views/components/widgets/file-extended",
            defaults={
                "widgetid": "f80cc592-a20e-468d-badf-c5e6bf0b7bd5",
                "name": "file-extended",
                "defaultconfig": {
                    "maxFiles": 1,
                    "imagesOnly": False,
                    "activateMax": False,
                    "maxFileSize": None,
                },
                "helptext": None,
                "datatype": "extended-file-list",
            },
        )

        DDataType.objects.update_or_create(
            datatype="extended-file-list",
            defaults={
                "iconclass": "fa fa-file-image-o",
                "modulename": "extended_file_list.py",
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
        

    def add_image_ai_function(apps, schema_editor):
        '''Registers the ImageAltTextTagAIGeneration function.'''
        Function = apps.get_model("models", "Function")
        Function.objects.update_or_create(
            functionid="2acb6577-64e4-4aea-8a6e-225ec68516f0",
            defaults={
                "name": "Image Alt Text and Tag Generation with Generative AI",
                "functiontype": "node",
                "description": "Uses AI to generate alt text and tags for images",
                "defaultconfig": {
                    "image_node": "",
                    "triggering_nodegroups": [],
                    "ai_service_provider": "",
                    "ai_service_endpoint": "",
                    "ai_service_key": "",
                    "concept_collection": "",
                },
                "modulename": "image_alttext_tag_generation.py",
                "classname": "ImageAltTextTagAIGeneration",
                "component": "views/components/functions/image-alttext-tag-generation",
            },
        )

    def remove_image_ai_function(apps, schema_editor):
        '''Removes the ImageAltTextTagAIGeneration function.'''
        Function = apps.get_model("models", "Function")
        for fn in Function.objects.filter(
            pk__in=["2acb6577-64e4-4aea-8a6e-225ec68516f0"]
        ):
            fn.delete()

    def remove_extended_file_datatype(apps, schema_editor):
        '''Removes the ExtendedFileListDataType datatype.'''
        DDataType = apps.get_model("models", "DDataType")
        Widget = apps.get_model("models", "Widget")
        DDataType.objects.filter(datatype="extended-file-list").delete()

        for w in Widget.objects.filter(
            pk__in=["f80cc592-a20e-468d-badf-c5e6bf0b7bd5"]
        ):
            w.delete()

    def migrate(apps, schema_editor, with_create_permissions=True):
        Migration.add_extended_file_datatype(apps, schema_editor)
        Migration.add_image_ai_function(apps, schema_editor)

    def reverse_migrate(apps, schema_editor, with_create_permissions=True):
        Migration.remove_image_ai_function(apps, schema_editor)
        Migration.remove_extended_file_datatype(apps, schema_editor)


    operations = [migrations.RunPython(migrate, reverse_code=reverse_migrate)]