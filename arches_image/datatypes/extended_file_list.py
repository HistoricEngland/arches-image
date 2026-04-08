from arches.app.datatypes.datatypes import FileListDataType as CoreFileListDataType
from arches.app.models import models
from arches.app.models.system_settings import settings
from arches.app.search.search_term import SearchTerm


def get_default_widget():
    # Avoid import-time failures when widgets are not loaded or DB is not ready.
    try:
        widget = models.Widget.objects.filter(name="file-extended").first()
        if widget is None:
            widget = models.Widget.objects.filter(name="file-list").first()
        return widget
    except Exception:
        return None


file_widget = get_default_widget()

details = {
    "datatype": "extended-file-list",
    "iconclass": "fa fa-file-image-o",
    "modulename": "extended_file_list.py",
    "classname": "ExtendedFileListDataType",
    "defaultwidget": file_widget,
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
}


class ExtendedFileListDataType(CoreFileListDataType):
    def _iter_tag_terms(self, file_obj, enforce_word_limit=False):
        tags = file_obj.get("tags")
        if not isinstance(tags, dict):
            return

        for language, localized_value in tags.items():
            if not isinstance(localized_value, dict):
                continue

            value = localized_value.get("value")
            if not isinstance(value, str):
                continue

            terms = value.split()
            if enforce_word_limit and settings.WORDS_PER_SEARCH_TERM is not None:
                if len(terms) >= settings.WORDS_PER_SEARCH_TERM:
                    continue

            for term in terms:
                yield language, term

    def _get_tile_files(self, tile, nodeid):
        node_key = str(nodeid)

        try:
            return tile.data[node_key]
        except (KeyError, TypeError):
            pass

        provisional_edits = getattr(tile, "provisionaledits", {}) or {}
        files = []
        for provisional_edit in provisional_edits.values():
            values = provisional_edit.get("value", {})
            provisional_files = values.get(nodeid, values.get(node_key, []))
            if provisional_files:
                files.extend(provisional_files)
        return files

    def get_search_terms(self, nodevalue, nodeid):
        terms = []

        for file_obj in nodevalue or []:
            for language, term in self._iter_tag_terms(
                file_obj, enforce_word_limit=True
            ):
                terms.append(SearchTerm(term, lang=language))

        terms.extend(super().get_search_terms(nodevalue, nodeid))
        return terms

    def append_to_document(self, document, nodevalue, nodeid, tile, provisional=False):
        for file_obj in self._get_tile_files(tile, nodeid):
            for _, term in self._iter_tag_terms(file_obj):
                document["strings"].append(
                    {
                        "string": term,
                        "nodegroup_id": tile.nodegroup_id,
                        "provisional": provisional,
                    }
                )

        super().append_to_document(
            document, nodevalue, nodeid, tile, provisional=provisional
        )
