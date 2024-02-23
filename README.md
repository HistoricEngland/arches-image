# arches-image 
**under development**

This is the code repository for R&D work carried out by Historic England developers to see how a Microsoft Azure vision AI service could be used to generate alt text and tags to make image use within the Arches platform for accessible.

# Requirements

## Arches version 

This Arches project requires Arches 7.5 to run

## AI Service

The Image Alt Text and Tag Generation with Generative AI function uses a Microsoft Azure Computer Vision service.  The credentials to access this service are added via the function configuration UI. 

# Main Extensions Details

## file-extended Widget

The file-extended widget references the new file-widget-extended (itself extendinf the file-widget viewmodel to include tags in the metadata); when applied to a file-list datatype, it will display tags for an image as a comma delineated string in addition to the other metadata that comes out of the box for file widget.

## Image Alt Text and Tag Generation with Generative AI function

The Image Alt Text and Tag Generation with Generative AI function has four inputs for the function's configuration:

- Image Node: This is a drop down list of possible image nodes available in the graph; this is the image node for which the function will generate alt text and tags when an image is uploaded.  At present only one node can be selected.

- AI Service URL: This is the URL endpoint for the Microsoft Azure AI service being used to generate the tags and alt text

- AI Service Secret Key: This is the Secret key required to access the Microsoft Azure AI service being used to generate the tags and alt text

- Concept Collection: This is a drop down list with possible concept collections against which the AI generated tags will be checked.  At present only one collection can be selected.

# Additions to the Out of the Box project files

**datatypes/datatypes.py** - Overwrites FileListDataType's get_search_terms function definition to allow the inclusion of an image's tags values in the application's search terms.  NB❗️ This is a work in progress; at present the tags are handled in a single string and while they show up in the search dropdown, clicking on the option does not bring back the resources.

 **install/requirements.txt** - Addition of the Azure and MSREST packages required for the Image Alt Text and Tag Generation with Generative AI function to work

 **functions/image_alttext_tag_generation.py** - Logic for the function that generates the alt text and tags for an image using an Azure AI service.

**media/js/viewmodels/file-widget-extended.js** - Extends the file-widget viewmodel to allow the inclusion of a tags object in the image's metadata values

**media/js/views/components/functions/image_alttext_tag_generation.js** - View generation for the Image Alt Text and Tag Generation with Generative AI function's configuration UI

**media/js/views/components/widgets/file-extended.js** - View generation for the widget that extends the file-list widget, allowing tags from an image's metadata to be viewed and modified.

**templates/views/components/functions/image_alttext_tag_generation.htm** - Template for the Image Alt Text and Tag Generation with Generative AI function's configuration UI

**templates/views/components/widgets/file-extended.htm** - Template for the extended file-list widget, allowing tags from an image's metadata to be viewed and modified.

**widgets/file-extended.json** - Configuration for the extended file-list widget
