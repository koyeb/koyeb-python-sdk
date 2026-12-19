# CreateService


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**app_id** | **str** |  | [optional] 
**definition** | [**DeploymentDefinition**](DeploymentDefinition.md) |  | [optional] 
**life_cycle** | [**ServiceLifeCycle**](ServiceLifeCycle.md) |  | [optional] 
**instance_snapshot_id** | **str** |  | [optional] 
**name** | **str** |  | [optional] 
**service_account_id** | **str** | (Optional) The Albe service account ID to associate with the service. Immutable after creation. | [optional] 
**provisioning_only_service_account** | **bool** | (Optional) When true, the service account token is mounted only in the init container that fetches secrets at startup; the app and build containers don&#39;t get it. Requires service_account_id. Can&#39;t be changed after creation. | [optional] 

## Example

```python
from koyeb.api_async.models.create_service import CreateService

# TODO update the JSON string below
json = "{}"
# create an instance of CreateService from a JSON string
create_service_instance = CreateService.from_json(json)
# print the JSON string representation of the object
print(CreateService.to_json())

# convert the object into a dict
create_service_dict = create_service_instance.to_dict()
# create an instance of CreateService from a dict
create_service_from_dict = CreateService.from_dict(create_service_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


