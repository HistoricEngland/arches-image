import uuid
import os
from arches.app.functions.base import BaseFunction
from arches.app.models.system_settings import settings
from arches.app.models.concept import Concept, ConceptValue
from arches.app.models.tile import Tile
from arches.app.models.resource import Resource
from django.db import connection, transaction
from arches.app.models import models
import json
from datetime import datetime
from arches_image.ai_backends import (
    DEFAULT_AI_SERVICE_PROVIDER,
    IMAGE_AI_BACKENDS,
    infer_ai_service_provider_from_endpoint,
)

ALLOWED_IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".bmp",
    ".webp",
    ".tiff",
    ".tif",
}

details = {
    "name": "Image Alt Text and Tag Generation with Generative AI",
    "type": "node",
    "description": "Uses AI to generate alt text and tags for images",
    "defaultconfig": {
        "image_node": "",
        "triggering_nodegroups": [],
        "ai_service_provider": "",
        "ai_service_endpoint": "",
        "ai_service_key": "",
        "ai_api_version": "",
        "ai_deployment": "",
        "concept_collection": [],
    },
    "classname": "ImageAltTextTagAIGeneration",
    "component": "views/components/functions/image-alttext-tag-generation",
    "functionid": "2acb6577-64e4-4aea-8a6e-225ec68516f0",
}


class ImageAltTextTagAIGeneration(BaseFunction):

    def _get_configured_concept_collection_ids(self):
        configured_collections = self.config.get("concept_collection", [])
        if isinstance(configured_collections, str):
            if not configured_collections.strip():
                return []
            return [configured_collections]
        if isinstance(configured_collections, (list, tuple, set)):
            return [
                collection_id
                for collection_id in configured_collections
                if collection_id
            ]
        return []

    def return_image_ai_attributes(self, request, image_stream, ai_endpoint, ai_key):
        configured_provider = (self.config.get("ai_service_provider") or "").strip()
        provider = (
            configured_provider
            or infer_ai_service_provider_from_endpoint(ai_endpoint)
            or DEFAULT_AI_SERVICE_PROVIDER
        )
        backend_class = IMAGE_AI_BACKENDS.get(provider)
        if backend_class is None:
            raise ValueError(
                f"Unknown ai_service_provider '{provider}'. Available: {list(IMAGE_AI_BACKENDS)}"
            )

        additional_service_details = {}
        api_version = (self.config.get("ai_api_version") or "").strip()
        deployment = (self.config.get("ai_deployment") or "").strip()
        if api_version:
            additional_service_details["api_version"] = api_version
        if deployment:
            additional_service_details["deployment"] = deployment
        backend = backend_class(
            endpoint=ai_endpoint, key=ai_key, **additional_service_details
        )
        raw = backend.analyze(image_stream)

        returned_ai_generated_attributes = {}

        if "alt_text" in raw:
            returned_ai_generated_attributes["alt_text"] = raw["alt_text"]

        if "tags" in raw:
            returned_ai_generated_attributes["tags"] = ", ".join(
                self.check_tags_against_concepts(request, raw["tags"]) or []
            )

        return returned_ai_generated_attributes

    def check_tags_against_concepts(self, request, tags):

        try:
            query = request.GET.get("query", "")
            page = int(request.GET.get("page", 1))
            limit = 10000
            offset = (page - 1) * limit

            concept_values_list = []
            configured_collection_ids = self._get_configured_concept_collection_ids()

            for collection_id in configured_collection_ids:
                concept_values = Concept().get_child_collections_hierarchically(
                    collection_id,
                    offset=offset,
                    limit=limit,
                    query=query,
                )
                concept_values_list.extend(
                    [
                        concept_item[0]["value"]
                        for concept_item in concept_values
                        if concept_item and concept_item[0].get("value")
                    ]
                )

            filtered_tags = []
            concept_values_dict = {
                concept_value.lower(): concept_value
                for concept_value in concept_values_list
            }
            filtered_tags = [
                concept_values_dict[tag.lower()]
                for tag in tags
                if tag.lower() in concept_values_dict
            ]

            return filtered_tags

        except Exception as e:
            print(e)
            return []

    def check_existing_tags(self, request, tags):
        try:
            split_tags = tags.split(", ")
            filtered_tags = self.check_tags_against_concepts(request, split_tags)
            if filtered_tags != None:
                tags_as_string = ", ".join(filtered_tags)
                return tags_as_string
            else:
                return ""

        except Exception as e:
            print(e)
            return

    def save_image_ai_attributes(
        self, tile, request, context=None, is_function_save_method=True
    ):

        if request is None and is_function_save_method == True:
            return

        image_node = self.config["image_node"]

        image_object_array = tile.data[image_node]

        for image_object in image_object_array:
            _, ext = os.path.splitext(image_object.get("name", ""))
            if ext.lower() not in ALLOWED_IMAGE_EXTENSIONS:
                continue

            image_object_alt_text = ""
            image_object_tags = ""

            try:
                image_object_alt_text = (
                    next(iter(image_object["altText"].values()), None)
                )["value"]
            except:
                pass

            try:
                image_object_tags = (next(iter(image_object["tags"].values()), None))[
                    "value"
                ]
            except:
                pass

            image = next(iter(request.FILES.values()), None)
            if image != None:
                if image.name == image_object["name"]:
                    image_in_memory = image.file

                    image_object_ai_attributes = self.return_image_ai_attributes(
                        request,
                        image_in_memory,
                        self.config["ai_service_endpoint"],
                        self.config["ai_service_key"],
                    )
                    if image_object_alt_text == "":
                        (next(iter(image_object["altText"].values()), None))[
                            "value"
                        ] = image_object_ai_attributes["alt_text"]
                    if image_object_tags == "":
                        (next(iter(image_object["tags"].values()), None))["value"] = (
                            image_object_ai_attributes["tags"]
                        )
            else:
                if image_object["status"] == "uploaded":
                    altTextValue = (next(iter(image_object["altText"].values()), None))[
                        "value"
                    ]
                    tagValue = (next(iter(image_object["tags"].values()), None))[
                        "value"
                    ]
                    if (altTextValue == "") or (tagValue == ""):
                        image_in_memory = open(
                            os.path.join(settings.MEDIA_ROOT, image_object["path"]),
                            "rb",
                        )
                        image_object_ai_attributes = self.return_image_ai_attributes(
                            request,
                            image_in_memory,
                            self.config["ai_service_endpoint"],
                            self.config["ai_service_key"],
                        )
                        if altTextValue == "":
                            (next(iter(image_object["altText"].values()), None))[
                                "value"
                            ] = image_object_ai_attributes["alt_text"]
                            if tagValue != "":
                                (next(iter(image_object["tags"].values()), None))[
                                    "value"
                                ] = self.check_existing_tags(request, tagValue)
                        if tagValue == "":
                            (next(iter(image_object["tags"].values()), None))[
                                "value"
                            ] = image_object_ai_attributes["tags"]
                    else:
                        (next(iter(image_object["tags"].values()), None))["value"] = (
                            self.check_existing_tags(request, tagValue)
                        )

        tile.save()

    def get(self):
        raise NotImplementedError

    def save(self, tile, request, context=None):

        self.save_image_ai_attributes(
            tile=tile, request=request, context=context, is_function_save_method=True
        )

        return

    def delete(self, tile, request):
        raise NotImplementedError

    def on_import(self, tile):
        raise NotImplementedError

    def after_function_save(self, functionxgraph, request):
        raise NotImplementedError
