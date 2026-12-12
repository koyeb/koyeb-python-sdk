# CreateEndpointRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**model** | **str** |  | [optional] 
**flavor** | **str** |  | [optional] 
**replicas** | **int** |  | [optional] 
**env** | [**List[EndpointEnv]**](EndpointEnv.md) |  | [optional] 

## Example

```python
from koyeb.api_async.models.create_endpoint_request import CreateEndpointRequest

# TODO update the JSON string below
json = "{}"
# create an instance of CreateEndpointRequest from a JSON string
create_endpoint_request_instance = CreateEndpointRequest.from_json(json)
# print the JSON string representation of the object
print(CreateEndpointRequest.to_json())

# convert the object into a dict
create_endpoint_request_dict = create_endpoint_request_instance.to_dict()
# create an instance of CreateEndpointRequest from a dict
create_endpoint_request_from_dict = CreateEndpointRequest.from_dict(create_endpoint_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


