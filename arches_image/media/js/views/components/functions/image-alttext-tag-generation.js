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
            this.ai_service_provider = params.config.ai_service_provider;
            this.ai_service_endpoint = params.config.ai_service_endpoint;
            this.ai_service_key = params.config.ai_service_key;
            this.ai_api_version = params.config.ai_api_version;
            this.ai_deployment = params.config.ai_deployment;
            this.triggering_nodegroups = params.config.triggering_nodegroups;

            this.isAzureFoundry = ko.computed(function() {
                var provider = (ko.unwrap(self.ai_service_provider) || '').toLowerCase();
                var endpoint = (ko.unwrap(self.ai_service_endpoint) || '').toLowerCase();

                // Extend these checks when additional AI provider-specific fields are introduced.
                if (provider.indexOf('azure') !== -1 && provider.indexOf('foundry') !== -1) {
                    return true;
                }

                return endpoint.indexOf('azure') !== -1 && endpoint.indexOf('foundry') !== -1;
            });

            this.topConcept = params.config.concept_collection;
            var configuredConceptCollections = this.topConcept();
            if (!Array.isArray(configuredConceptCollections)) {
                configuredConceptCollections = configuredConceptCollections ? [configuredConceptCollections] : [];
            }
            this.topConcept(configuredConceptCollections);
            this.initialTopConcept = configuredConceptCollections;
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
                    self.topConcept(self.initialTopConcept);
                }).fail(function(error){
                    console.log(error);
                });
            } else {
                this.conceptCollections(arches.conceptCollections);
            }

            window.setTimeout(function(){$("select[data-bind^=chosen]").trigger("chosen:updated");}, 300);
        },
        template: ImageAltTextTagGenerationTemplate
    });
});