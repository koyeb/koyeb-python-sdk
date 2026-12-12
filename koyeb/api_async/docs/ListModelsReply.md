# ListModelsReply


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**models** | [**List[ModelCatalogModel]**](ModelCatalogModel.md) |  | [optional] 
**limit** | **int** |  | [optional] 
**offset** | **int** |  | [optional] 
**has_next** | **bool** |  | [optional] 

## Example

```python
from koyeb.api_async.models.list_models_reply import ListModelsReply

# TODO update the JSON string below
json = "{}"
# create an instance of ListModelsReply from a JSON string
list_models_reply_instance = ListModelsReply.from_json(json)
# print the JSON string representation of the object
print(ListModelsReply.to_json())

# convert the object into a dict
list_models_reply_dict = list_models_reply_instance.to_dict()
# create an instance of ListModelsReply from a dict
list_models_reply_from_dict = ListModelsReply.from_dict(list_models_reply_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


