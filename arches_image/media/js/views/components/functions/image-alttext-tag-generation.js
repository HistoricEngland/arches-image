define(['jquery',
    'arches',   
    'knockout',
    'knockout-mapping',
    'underscore',
    'views/list',
    'viewmodels/function',
    'templates/views/components/functions/image-alttext-tag-generation.htm',
    'bindings/chosen'],
function($, arches, ko, koMapping, _,  ListView, FunctionViewModel, ImageAltTextTagGenerationTemplate) {
    return ko.components.register('views/components/functions/image-alttext-tag-generation', {
        viewModel: function(params) {
            FunctionViewModel.apply(this, arguments);
            var self = this;

            this.image_nodes = ko.observableArray([]);

            this.image_node = params.config.image_node;
            this.ai_service_endpoint = params.config.ai_service_endpoint;
            this.ai_service_key = params.config.ai_service_key;
            this.triggering_nodegroups = params.config.triggering_nodegroups;

            this.topConcept = params.config.concept_collection;
            this.initialTopConcept = this.topConcept();
            this.conceptCollections = ko.observableArray([]);

            this.image_node.subscribe(function(new_image_node) {
                _.each(self.image_nodes(),function(node){
                    if (node.datatype === 'extended-file-list') {
                        if (new_image_node === node.nodeid){
                            self.triggering_nodegroups.push(node.nodegroup_id);
                        }
                    }

                });
            });

            
            this.graph.nodes.forEach(function(node){
                if (node.datatype === 'extended-file-list'){
                    self.image_nodes.push(node);
                }
            });

            if (arches.conceptCollections.length === 0) {
                $.ajax({
                    url: arches.urls.get_concept_collections,
                    type: 'json'
                }).done(function(data){
                    arches.conceptCollections = data;
                    self.conceptCollections(data);
                    self.conceptCollections.unshift({
                        'label': null,
                        'id': null
                    });
                    self.topConcept(self.initialTopConcept);
                }).fail(function(error){
                    console.log(error);
                });
            } else {
                this.conceptCollections(arches.conceptCollections);
                if (this.conceptCollections()[0].label != null) {
                    this.conceptCollections.unshift({
                        'label': null,
                        'id': null
                    });
                }
            }

            window.setTimeout(function(){$("select[data-bind^=chosen]").trigger("chosen:updated");}, 300);
        },
        template: ImageAltTextTagGenerationTemplate
    });
});