# DeploymentDefinition


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**name** | **str** | Service name. Deprecated, set it directly in the Service when creating it. | [optional] 
**type** | [**DeploymentDefinitionType**](DeploymentDefinitionType.md) |  | [optional] [default to DeploymentDefinitionType.INVALID]
**strategy** | [**DeploymentStrategy**](DeploymentStrategy.md) |  | [optional] 
**routes** | [**List[DeploymentRoute]**](DeploymentRoute.md) |  | [optional] 
**ports** | [**List[DeploymentPort]**](DeploymentPort.md) |  | [optional] 
**proxy_ports** | [**List[DeploymentProxyPort]**](DeploymentProxyPort.md) |  | [optional] 
**env** | [**List[DeploymentEnv]**](DeploymentEnv.md) |  | [optional] 
**regions** | **List[str]** |  | [optional] 
**scalings** | [**List[DeploymentScaling]**](DeploymentScaling.md) |  | [optional] 
**instance_types** | [**List[DeploymentInstanceType]**](DeploymentInstanceType.md) |  | [optional] 
**health_checks** | [**List[DeploymentHealthCheck]**](DeploymentHealthCheck.md) |  | [optional] 
**volumes** | [**List[DeploymentVolume]**](DeploymentVolume.md) |  | [optional] 
**config_files** | [**List[ConfigFile]**](ConfigFile.md) |  | [optional] 
**skip_cache** | **bool** |  | [optional] 
**mesh** | [**DeploymentMesh**](DeploymentMesh.md) |  | [optional] [default to DeploymentMesh.DEPLOYMENT_MESH_AUTO]
**network_policy** | [**NetworkPolicy**](NetworkPolicy.md) |  | [optional] 
**kill_timeout_secs** | **int** |  | [optional] 
**container_runtime** | **str** | Container runtime of the workload: \&quot;runc\&quot;, \&quot;kata\&quot; or \&quot;gvisor\&quot;. Empty means the region default runtime. \&quot;runc\&quot; is the cluster default runtime. | [optional] 
**image_volumes** | [**List[DeploymentImageVolume]**](DeploymentImageVolume.md) | Read-only OCI image volumes. Set only when the model catalog renders an INFERENCE deployment; the public API refuses them. | [optional] 
**docker** | [**DockerSource**](DockerSource.md) |  | [optional] 
**git** | [**GitSource**](GitSource.md) |  | [optional] 
**database** | [**DatabaseSource**](DatabaseSource.md) |  | [optional] 
**archive** | [**ArchiveSource**](ArchiveSource.md) |  | [optional] 
**model** | [**ModelSource**](ModelSource.md) |  | [optional] 

## Example

```python
from koyeb.api_async.models.deployment_definition import DeploymentDefinition

# TODO update the JSON string below
json = "{}"
# create an instance of DeploymentDefinition from a JSON string
deployment_definition_instance = DeploymentDefinition.from_json(json)
# print the JSON string representation of the object
print(DeploymentDefinition.to_json())

# convert the object into a dict
deployment_definition_dict = deployment_definition_instance.to_dict()
# create an instance of DeploymentDefinition from a dict
deployment_definition_from_dict = DeploymentDefinition.from_dict(deployment_definition_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


