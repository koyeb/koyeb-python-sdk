# GetEndpointReply


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**endpoint** | [**Endpoint**](Endpoint.md) |  | [optional] 

## Example

```python
from koyeb.api_async.models.get_endpoint_reply import GetEndpointReply

# TODO update the JSON string below
json = "{}"
# create an instance of GetEndpointReply from a JSON string
get_endpoint_reply_instance = GetEndpointReply.from_json(json)
# print the JSON string representation of the object
print(GetEndpointReply.to_json())

# convert the object into a dict
get_endpoint_reply_dict = get_endpoint_reply_instance.to_dict()
# create an instance of GetEndpointReply from a dict
get_endpoint_reply_from_dict = GetEndpointReply.from_dict(get_endpoint_reply_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


