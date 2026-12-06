# CatalogInstanceListItem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** |  | [optional] 
**description** | **str** |  | [optional] 
**vcpu** | **int** | The number of cpus. Deprecated. Use vcpu_shares instead. | [optional] 
**memory** | **str** |  | [optional] 
**disk** | **str** |  | [optional] 
**price_per_second** | **str** |  | [optional] 
**price_hourly** | **str** |  | [optional] 
**price_monthly** | **str** |  | [optional] 
**regions** | **List[str]** |  | [optional] 
**status** | **str** |  | [optional] 
**require_plan** | **List[str]** |  | [optional] 
**vcpu_shares** | **float** | The number of vcpu shares reserved for the instance. | [optional] 
**display_name** | **str** |  | [optional] 
**aliases** | **List[str]** |  | [optional] 
**type** | **str** |  | [optional] 
**gpu** | [**CatalogGPUDetails**](CatalogGPUDetails.md) |  | [optional] 
**service_types** | **List[str]** |  | [optional] 
**volumes_enabled** | **bool** |  | [optional] 
**light_sleep_enabled** | **bool** |  | [optional] 
**container_runtimes** | **List[str]** | The container runtimes allowed for this instance type, in preference order. Only populated when the runtime-choice feature is enabled, and only for instance types that narrow the region defaults. | [optional] 

## Example

```python
from koyeb.api_async.models.catalog_instance_list_item import CatalogInstanceListItem

# TODO update the JSON string below
json = "{}"
# create an instance of CatalogInstanceListItem from a JSON string
catalog_instance_list_item_instance = CatalogInstanceListItem.from_json(json)
# print the JSON string representation of the object
print(CatalogInstanceListItem.to_json())

# convert the object into a dict
catalog_instance_list_item_dict = catalog_instance_list_item_instance.to_dict()
# create an instance of CatalogInstanceListItem from a dict
catalog_instance_list_item_from_dict = CatalogInstanceListItem.from_dict(catalog_instance_list_item_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


