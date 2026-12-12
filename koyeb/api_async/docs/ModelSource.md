# ModelSource


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**model** | **str** |  | [optional] 
**version** | **str** |  | [optional] 
**flavor** | **str** |  | [optional] 

## Example

```python
from koyeb.api_async.models.model_source import ModelSource

# TODO update the JSON string below
json = "{}"
# create an instance of ModelSource from a JSON string
model_source_instance = ModelSource.from_json(json)
# print the JSON string representation of the object
print(ModelSource.to_json())

# convert the object into a dict
model_source_dict = model_source_instance.to_dict()
# create an instance of ModelSource from a dict
model_source_from_dict = ModelSource.from_dict(model_source_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


