# DeploymentImageVolume

An OCI image mounted read-only in the container, through a Kubernetes image volume.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**image** | **str** |  | [optional] 
**path** | **str** |  | [optional] 

## Example

```python
from koyeb.api_async.models.deployment_image_volume import DeploymentImageVolume

# TODO update the JSON string below
json = "{}"
# create an instance of DeploymentImageVolume from a JSON string
deployment_image_volume_instance = DeploymentImageVolume.from_json(json)
# print the JSON string representation of the object
print(DeploymentImageVolume.to_json())

# convert the object into a dict
deployment_image_volume_dict = deployment_image_volume_instance.to_dict()
# create an instance of DeploymentImageVolume from a dict
deployment_image_volume_from_dict = DeploymentImageVolume.from_dict(deployment_image_volume_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


