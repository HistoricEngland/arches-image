## Inherit from core datatypes.
from arches.app.datatypes import datatypes
from arches.app.datatypes.base import BaseDataType
from arches.app.models.system_settings import settings
from arches.app.search.search_term import SearchTerm

class DataTypeFactory(datatypes.DataTypeFactory):
    pass

class StringDataType(datatypes.StringDataType):
    pass

class BooleanDataType(datatypes.BooleanDataType):
    pass

class DateDataType(datatypes.DateDataType):
    pass

class EDTFDataType(datatypes.EDTFDataType):
    pass

class GeojsonFeatureCollectionDataType(datatypes.GeojsonFeatureCollectionDataType):
    pass

class FileListDataType(datatypes.FileListDataType):
    
    def get_search_terms(self, nodevalue, nodeid):
        
        terms = []
        for file_obj in nodevalue:
            if file_obj["tags"] is not None and isinstance(file_obj["tags"], dict):
                tags_obj = file_obj["tags"]
                for key in tags_obj.keys():
                    try:
                        if settings.WORDS_PER_SEARCH_TERM is None or (len(tags_obj[key]["value"].split(" ")) < settings.WORDS_PER_SEARCH_TERM):
                            for term in tags_obj[key]["value"].split(" "):
                                terms.append(SearchTerm(term, lang=key))
                    except:
                        pass
                    
        ## Perform base class processing.            
        super_terms = super().get_search_terms(nodevalue, nodeid) 
        
        for super_term in super_terms:
            terms.append(super_term)
            
        return terms
    
    
    def append_to_document(self, document, nodevalue, nodeid, tile, provisional=False):
        
        try:
            for f in tile.data[str(nodeid)]:
                if f["tags"] is not None and isinstance(f["tags"], dict):
                    tags_obj = f["tags"]
                    for key in tags_obj.keys():
                        try:
                            for term in tags_obj[key]["value"].split(" "):
                                val = {"string": term, "nodegroup_id": tile.nodegroup_id, "provisional": provisional}
                                document["strings"].append(val)
                        except:
                            pass
        except (KeyError, TypeError) as e:
            for k, pe in tile.provisionaledits.items():
                for f in pe["value"][nodeid]:
                    if f["tags"] is not None and isinstance(f["tags"], dict):
                        tags_obj = f["tags"]
                        for key in tags_obj.keys():
                            try:
                                for term in tags_obj[key]["value"].split(" "):
                                    val = {"string": term, "nodegroup_id": tile.nodegroup_id, "provisional": provisional}
                                    document["strings"].append(val)
                            except:
                                pass
                        
        
        ## Perform base class processing.
        super().append_to_document(document, nodevalue, nodeid, tile, provisional=False)      
    
    pass   

class BaseDomainDataType(datatypes.BaseDomainDataType):
    pass

class DomainDataType(datatypes.DomainDataType):
    pass

class DomainListDataType(datatypes.DomainListDataType):
    pass

class ResourceInstanceDataType(datatypes.ResourceInstanceDataType):
    pass

class ResourceInstanceListDataType(datatypes.ResourceInstanceListDataType):
    pass

class NodeValueDataType(datatypes.NodeValueDataType):
    pass

class AnnotationDataType(datatypes.AnnotationDataType):
    pass

class NumberDataType(datatypes.NumberDataType):

    pass