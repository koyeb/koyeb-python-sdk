# Endpoint


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** |  | [optional] 
**name** | **str** |  | [optional] 
**model** | **str** |  | [optional] 
**flavor** | **str** |  | [optional] 
**region** | **str** |  | [optional] 
**replicas** | **int** |  | [optional] 
**status** | [**EndpointStatus**](EndpointStatus.md) |  | [optional] [default to EndpointStatus.STARTING]
**messages** | **List[str]** |  | [optional] 
**url** | **str** |  | [optional] 
**created_at** | **datetime** |  | [optional] 

## Example

```python
from koyeb.api_async.models.endpoint import Endpoint

# TODO update the JSON string below
json = "{}"
# create an instance of Endpoint from a JSON string
endpoint_instance = Endpoint.from_json(json)
# print the JSON string representation of the object
print(Endpoint.to_json())

# convert the object into a dict
endpoint_dict = endpoint_instance.to_dict()
# create an instance of Endpoint from a dict
endpoint_from_dict = Endpoint.from_dict(endpoint_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


