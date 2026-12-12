# EndpointEnv


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**key** | **str** |  | [optional] 
**value** | **str** |  | [optional] 
**secret** | **str** |  | [optional] 

## Example

```python
from koyeb.api_async.models.endpoint_env import EndpointEnv

# TODO update the JSON string below
json = "{}"
# create an instance of EndpointEnv from a JSON string
endpoint_env_instance = EndpointEnv.from_json(json)
# print the JSON string representation of the object
print(EndpointEnv.to_json())

# convert the object into a dict
endpoint_env_dict = endpoint_env_instance.to_dict()
# create an instance of EndpointEnv from a dict
endpoint_env_from_dict = EndpointEnv.from_dict(endpoint_env_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


