# ModelCatalogModel

A model of the catalog, with the flavors it can be deployed with.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** |  | [optional] 
**slug** | **str** |  | [optional] 
**display_name** | **str** |  | [optional] 
**capabilities** | **List[str]** |  | [optional] 
**flavors** | [**List[ModelCatalogFlavor]**](ModelCatalogFlavor.md) |  | [optional] 

## Example

```python
from koyeb.api_async.models.model_catalog_model import ModelCatalogModel

# TODO update the JSON string below
json = "{}"
# create an instance of ModelCatalogModel from a JSON string
model_catalog_model_instance = ModelCatalogModel.from_json(json)
# print the JSON string representation of the object
print(ModelCatalogModel.to_json())

# convert the object into a dict
model_catalog_model_dict = model_catalog_model_instance.to_dict()
# create an instance of ModelCatalogModel from a dict
model_catalog_model_from_dict = ModelCatalogModel.from_dict(model_catalog_model_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


