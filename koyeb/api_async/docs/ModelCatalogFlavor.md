# ModelCatalogFlavor

A flavor is a way to run a model: an instance type, a quantization and an optional profile.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** |  | [optional] 
**name** | **str** |  | [optional] 
**instance_type** | **str** |  | [optional] 
**quantization** | **str** |  | [optional] 
**profile** | **str** |  | [optional] 

## Example

```python
from koyeb.api_async.models.model_catalog_flavor import ModelCatalogFlavor

# TODO update the JSON string below
json = "{}"
# create an instance of ModelCatalogFlavor from a JSON string
model_catalog_flavor_instance = ModelCatalogFlavor.from_json(json)
# print the JSON string representation of the object
print(ModelCatalogFlavor.to_json())

# convert the object into a dict
model_catalog_flavor_dict = model_catalog_flavor_instance.to_dict()
# create an instance of ModelCatalogFlavor from a dict
model_catalog_flavor_from_dict = ModelCatalogFlavor.from_dict(model_catalog_flavor_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


