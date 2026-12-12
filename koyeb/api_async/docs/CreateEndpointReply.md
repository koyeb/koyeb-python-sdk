# CreateEndpointReply


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**endpoint** | [**Endpoint**](Endpoint.md) |  | [optional] 

## Example

```python
from koyeb.api_async.models.create_endpoint_reply import CreateEndpointReply

# TODO update the JSON string below
json = "{}"
# create an instance of CreateEndpointReply from a JSON string
create_endpoint_reply_instance = CreateEndpointReply.from_json(json)
# print the JSON string representation of the object
print(CreateEndpointReply.to_json())

# convert the object into a dict
create_endpoint_reply_dict = create_endpoint_reply_instance.to_dict()
# create an instance of CreateEndpointReply from a dict
create_endpoint_reply_from_dict = CreateEndpointReply.from_dict(create_endpoint_reply_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


