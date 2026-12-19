# ServiceListItem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** |  | [optional] 
**name** | **str** |  | [optional] 
**type** | [**ServiceType**](ServiceType.md) |  | [optional] [default to ServiceType.INVALID_TYPE]
**organization_id** | **str** |  | [optional] 
**project_id** | **str** |  | [optional] 
**app_id** | **str** |  | [optional] 
**updated_at** | **datetime** |  | [optional] 
**created_at** | **datetime** |  | [optional] 
**status** | [**ServiceStatus**](ServiceStatus.md) |  | [optional] [default to ServiceStatus.STARTING]
**messages** | **List[str]** |  | [optional] 
**version** | **str** |  | [optional] 
**state** | [**ServiceState**](ServiceState.md) |  | [optional] 
**active_deployment_id** | **str** |  | [optional] 
**latest_deployment_id** | **str** |  | [optional] 
**life_cycle** | [**ServiceLifeCycle**](ServiceLifeCycle.md) |  | [optional] 
**service_account_id** | **str** |  | [optional] 
**provisioning_only_service_account** | **bool** | When true, the service account token is mounted only in the init container that fetches secrets at startup; the app and build containers don&#39;t get it. Can&#39;t be changed after creation. | [optional] 

## Example

```python
from koyeb.api_async.models.service_list_item import ServiceListItem

# TODO update the JSON string below
json = "{}"
# create an instance of ServiceListItem from a JSON string
service_list_item_instance = ServiceListItem.from_json(json)
# print the JSON string representation of the object
print(ServiceListItem.to_json())

# convert the object into a dict
service_list_item_dict = service_list_item_instance.to_dict()
# create an instance of ServiceListItem from a dict
service_list_item_from_dict = ServiceListItem.from_dict(service_list_item_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


