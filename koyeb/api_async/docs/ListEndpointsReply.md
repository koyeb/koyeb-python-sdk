# ListEndpointsReply


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**endpoints** | [**List[Endpoint]**](Endpoint.md) |  | [optional] 
**limit** | **int** |  | [optional] 
**offset** | **int** |  | [optional] 
**count** | **int** |  | [optional] 
**has_next** | **bool** |  | [optional] 

## Example

```python
from koyeb.api_async.models.list_endpoints_reply import ListEndpointsReply

# TODO update the JSON string below
json = "{}"
# create an instance of ListEndpointsReply from a JSON string
list_endpoints_reply_instance = ListEndpointsReply.from_json(json)
# print the JSON string representation of the object
print(ListEndpointsReply.to_json())

# convert the object into a dict
list_endpoints_reply_dict = list_endpoints_reply_instance.to_dict()
# create an instance of ListEndpointsReply from a dict
list_endpoints_reply_from_dict = ListEndpointsReply.from_dict(list_endpoints_reply_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


