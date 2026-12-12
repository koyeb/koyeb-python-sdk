# coding: utf-8

"""
    Koyeb Rest API

    Welcome to the Koyeb API documentation.  The Koyeb API allows you to interact with the Koyeb platform in a simple, programmatic way using conventional HTTP requests. The API has predictable resource-oriented URLs, allowing you to request, retrieve and execute actions on resources efficiently.  The API returns JSON-encoded responses and uses standard HTTP response codes, and verbs.  All of the functionality available in the Koyeb Control Panel is also available via the API, allowing you to automate repetitive and complex actions as required.  All production API requests are made to:  - https://app.koyeb.com/<version>  All data is sent and received as JSON.  ## Constructing Requests  Requests are made of three components:  - Base URL: `https://app.koyeb.com` - API Version: `v1` - Resource path: `apps`  To construct a proper request, you need to format the URL as follows:  `https://app.koyeb.com/{version}/{resource}`  Example: `https://app.koyeb.com/v1/apps`  The following code is an example request to retrieve the list of Apps.  ``` $ curl -H 'Authorization: Bearer 1111-1111-1111-1111-1111' https://app.koyeb.com/v1/apps {   \"apps\": [     {       \"id\": \"e267e09d-a2ef-4672-95c7-bf88d787a274\",       \"name\": \"demo\",       \"organization_id\": \"c402bcad-d06d-4fd6-8af2-08b790c0e249\",       \"updated_at\": \"2021-04-26T08:28:59.221274Z\",       \"created_at\": \"2021-04-26T08:28:59.221274Z\",       \"domains\": [         {           \"name\": \"demo-koyeb.koyeb.app\",           \"deployment_group\": \"prod\"         }       ]     },     {       \"id\": \"e38caea5-5acb-4fec-aa65-81749546b470\",       \"name\": \"www\",       \"organization_id\": \"c402bcad-d06d-4fd6-8af2-08b790c0e249\",       \"updated_at\": \"2021-05-04T08:56:40.557792Z\",       \"created_at\": \"2021-05-04T08:56:40.557792Z\",       \"domains\": [         {           \"name\": \"www-koyeb.koyeb.app\",           \"deployment_group\": \"prod\"         }       ]     }   ],   \"limit\": 20,   \"offset\": 0,   \"count\": 2 } ```  # Authentication  The Koyeb API uses API keys to authenticate requests. You can view and manage your API keys in the Koyeb Control Panel.  Your API keys carry many privileges. Take care to keep them secure! Do not share your secret API keys in publicly accessible areas such as GitHub, Slack, client-side code, and so forth.  To make an authenticated request, include a bearer-type Authorization header containing your API key, prefixed with `Bearer `:  ``` Authorization: Bearer <your-api-key> ```  All API requests must be made over HTTPS. Calls made over plain HTTP will fail. API requests without authentication will also fail.  # Errors  We use conventional HTTP response codes to indicate the success or failure of an API request.  In general, codes in the 2xx range indicate success, codes in the 4xx range indicate an error that resulted from the provided information (e.g., a required parameter is missing, resource not found), and codes in the 5xx range indicate an error with our servers.  ## HTTP Status Code Summary  - `200 OK` - Everything worked as expected. - `400 Bad Request` - Often missing a required parameter. - `401 Unauthorized` - No valid API key provided. - `402 Request Failed` - Parameters were valid, but the request failed. - `403 Forbidden` - Insufficient privileges to access the requested resource. - `404 Not Found` - The requested item doesn't exist. - `50x` Server errors - Something went wrong on the API domain's end.  Input and output data must be valid JSON with the appropriate Content-Type header set.  ## Attributes  - code:    - `invalid_argument`: Occur when your request has invalid parameters.   - `unknown_resource`: Occur when the resource doesn't exist.   - `authentication_error`: Arise when there is a problem with authentication.   - `rate_limit_error`: Too many requests hit the API too quickly.   - `authorization_required`: You don't have sufficient right to access the resource.   - `api_error`: API errors use in case of a problem with api domain's servers (extremely uncommon).  - message:    - A human-readable error giving more details about the error  - status:    - The HTTP code returned by the server.  - fields (Optional):    - An array of parameters with a human-readable message giving more details about the error.  ## Errors responses example  Response 400 (application/json)  ``` {   \"status\": 400,   \"code\": \"invalid_argument\",   \"message\": \"Invalid argument\",   \"fields\": [     {       \"field\": \"definition.docker.image\",       \"description\": \"cannot be blank\"     }   ] } ```  Response 401 (application/json)  ``` {   \"status\": 401,   \"code\": \"authentication_error\",   \"message\": \"Request unauthenticated with bearer\" } ```  Response 403 (application/json)  ``` {   \"status\": 403,   \"code\": \"authentication_required\",   \"message\": \"You don't have the requested permission to access to resource.\" } ```   Response 404 (application/json)  ``` {   \"status\": 404,   \"code\": \"unknown_resource\",   \"message\": \"App not found\" } ```  # Pagination  All top-level API resources receive a paginated response. For instance, list Apps, list Services, and others share a standard structure, taking two parameters: limit and offset.  **Paginated request**  Requests against paginated endpoints accept two query string arguments:  * *limit*, a positive integer lower or equal to 100 to select the number of items to display. * *offset*, an integer to indicate the position to start at.  Paginated endpoints usually also accept filters to search and sort results. These filters are documented along with each endpoint documentation. 

    The version of the OpenAPI document: 1.0.0
    Generated by OpenAPI Generator (https://openapi-generator.tech)

    Do not edit the class manually.
"""  # noqa: E501


from __future__ import annotations
import pprint
import re  # noqa: F401
import json

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, StrictStr
from typing import Any, ClassVar, Dict, List, Optional
from koyeb.api_async.models.archive_source import ArchiveSource
from koyeb.api_async.models.config_file import ConfigFile
from koyeb.api_async.models.deployment_health_check import DeploymentHealthCheck
from koyeb.api_async.models.deployment_image_volume import DeploymentImageVolume
from koyeb.api_async.models.deployment_strategy import DeploymentStrategy
from koyeb.api_async.models.docker_source import DockerSource
from koyeb.api_async.models.env import Env
from koyeb.api_async.models.git_source import GitSource
from koyeb.api_async.models.network_policy import NetworkPolicy
from koyeb.api_async.models.port import Port
from koyeb.api_async.models.regional_deployment_definition_type import (
    RegionalDeploymentDefinitionType,
)
from koyeb.api_async.models.regional_deployment_mesh import RegionalDeploymentMesh
from koyeb.api_async.models.regional_deployment_volume import RegionalDeploymentVolume
from koyeb.api_async.models.route import Route
from koyeb.api_async.models.scaling import Scaling
from typing import Optional, Set
from typing_extensions import Self
from pydantic_core import to_jsonable_python


class RegionalDeploymentDefinition(BaseModel):
    """
    RegionalDeploymentDefinition
    """  # noqa: E501

    name: Optional[StrictStr] = None
    type: Optional[
        RegionalDeploymentDefinitionType
    ] = RegionalDeploymentDefinitionType.INVALID
    strategy: Optional[DeploymentStrategy] = None
    routes: Optional[List[Route]] = None
    ports: Optional[List[Port]] = None
    env: Optional[List[Env]] = None
    region: Optional[StrictStr] = None
    scaling: Optional[Scaling] = None
    instance_type: Optional[StrictStr] = None
    deployment_group: Optional[StrictStr] = None
    health_checks: Optional[List[DeploymentHealthCheck]] = None
    volumes: Optional[List[RegionalDeploymentVolume]] = None
    config_files: Optional[List[ConfigFile]] = None
    skip_cache: Optional[StrictBool] = None
    mesh: Optional[
        RegionalDeploymentMesh
    ] = RegionalDeploymentMesh.REGIONAL_DEPLOYMENT_MESH_AUTO
    network_policy: Optional[NetworkPolicy] = None
    kill_timeout_secs: Optional[StrictInt] = None
    container_runtime: Optional[StrictStr] = Field(
        default=None,
        description="Container runtime resolved at fan-out: the workload value, or the region default runtime when the workload leaves it empty. Empty only on regional deployments created before the field existed.",
    )
    image_volumes: Optional[List[DeploymentImageVolume]] = Field(
        default=None,
        description="Read-only OCI image volumes, copied from the rendered deployment definition.",
    )
    docker: Optional[DockerSource] = None
    git: Optional[GitSource] = None
    archive: Optional[ArchiveSource] = None
    __properties: ClassVar[List[str]] = [
        "name",
        "type",
        "strategy",
        "routes",
        "ports",
        "env",
        "region",
        "scaling",
        "instance_type",
        "deployment_group",
        "health_checks",
        "volumes",
        "config_files",
        "skip_cache",
        "mesh",
        "network_policy",
        "kill_timeout_secs",
        "container_runtime",
        "image_volumes",
        "docker",
        "git",
        "archive",
    ]

    model_config = ConfigDict(
        validate_by_name=True,
        validate_by_alias=True,
        validate_assignment=True,
        protected_namespaces=(),
    )

    def to_str(self) -> str:
        """Returns the string representation of the model using alias"""
        return pprint.pformat(self.model_dump(by_alias=True))

    def to_json(self) -> str:
        """Returns the JSON representation of the model using alias"""
        return json.dumps(to_jsonable_python(self.to_dict()))

    @classmethod
    def from_json(cls, json_str: str) -> Optional[Self]:
        """Create an instance of RegionalDeploymentDefinition from a JSON string"""
        return cls.from_dict(json.loads(json_str))

    def to_dict(self) -> Dict[str, Any]:
        """Return the dictionary representation of the model using alias.

        This has the following differences from calling pydantic's
        `self.model_dump(by_alias=True)`:

        * `None` is only added to the output dict for nullable fields that
          were set at model initialization. Other fields with value `None`
          are ignored.
        """
        excluded_fields: Set[str] = set([])

        _dict = self.model_dump(
            by_alias=True,
            exclude=excluded_fields,
            exclude_none=True,
        )
        # override the default output from pydantic by calling `to_dict()` of strategy
        if self.strategy:
            _dict["strategy"] = self.strategy.to_dict()
        # override the default output from pydantic by calling `to_dict()` of each item in routes (list)
        _items = []
        if self.routes:
            for _item_routes in self.routes:
                _items.append(
                    _item_routes.to_dict() if _item_routes is not None else None
                )
            _dict["routes"] = _items
        # override the default output from pydantic by calling `to_dict()` of each item in ports (list)
        _items = []
        if self.ports:
            for _item_ports in self.ports:
                _items.append(
                    _item_ports.to_dict() if _item_ports is not None else None
                )
            _dict["ports"] = _items
        # override the default output from pydantic by calling `to_dict()` of each item in env (list)
        _items = []
        if self.env:
            for _item_env in self.env:
                _items.append(_item_env.to_dict() if _item_env is not None else None)
            _dict["env"] = _items
        # override the default output from pydantic by calling `to_dict()` of scaling
        if self.scaling:
            _dict["scaling"] = self.scaling.to_dict()
        # override the default output from pydantic by calling `to_dict()` of each item in health_checks (list)
        _items = []
        if self.health_checks:
            for _item_health_checks in self.health_checks:
                _items.append(
                    _item_health_checks.to_dict()
                    if _item_health_checks is not None
                    else None
                )
            _dict["health_checks"] = _items
        # override the default output from pydantic by calling `to_dict()` of each item in volumes (list)
        _items = []
        if self.volumes:
            for _item_volumes in self.volumes:
                _items.append(
                    _item_volumes.to_dict() if _item_volumes is not None else None
                )
            _dict["volumes"] = _items
        # override the default output from pydantic by calling `to_dict()` of each item in config_files (list)
        _items = []
        if self.config_files:
            for _item_config_files in self.config_files:
                _items.append(
                    _item_config_files.to_dict()
                    if _item_config_files is not None
                    else None
                )
            _dict["config_files"] = _items
        # override the default output from pydantic by calling `to_dict()` of network_policy
        if self.network_policy:
            _dict["network_policy"] = self.network_policy.to_dict()
        # override the default output from pydantic by calling `to_dict()` of each item in image_volumes (list)
        _items = []
        if self.image_volumes:
            for _item_image_volumes in self.image_volumes:
                _items.append(
                    _item_image_volumes.to_dict()
                    if _item_image_volumes is not None
                    else None
                )
            _dict["image_volumes"] = _items
        # override the default output from pydantic by calling `to_dict()` of docker
        if self.docker:
            _dict["docker"] = self.docker.to_dict()
        # override the default output from pydantic by calling `to_dict()` of git
        if self.git:
            _dict["git"] = self.git.to_dict()
        # override the default output from pydantic by calling `to_dict()` of archive
        if self.archive:
            _dict["archive"] = self.archive.to_dict()
        return _dict

    @classmethod
    def from_dict(cls, obj: Optional[Dict[str, Any]]) -> Optional[Self]:
        """Create an instance of RegionalDeploymentDefinition from a dict"""
        if obj is None:
            return None

        if not isinstance(obj, dict):
            return cls.model_validate(obj)

        _obj = cls.model_validate(
            {
                "name": obj.get("name"),
                "type": obj.get("type")
                if obj.get("type") is not None
                else RegionalDeploymentDefinitionType.INVALID,
                "strategy": DeploymentStrategy.from_dict(obj["strategy"])
                if obj.get("strategy") is not None
                else None,
                "routes": [Route.from_dict(_item) for _item in obj["routes"]]
                if obj.get("routes") is not None
                else None,
                "ports": [Port.from_dict(_item) for _item in obj["ports"]]
                if obj.get("ports") is not None
                else None,
                "env": [Env.from_dict(_item) for _item in obj["env"]]
                if obj.get("env") is not None
                else None,
                "region": obj.get("region"),
                "scaling": Scaling.from_dict(obj["scaling"])
                if obj.get("scaling") is not None
                else None,
                "instance_type": obj.get("instance_type"),
                "deployment_group": obj.get("deployment_group"),
                "health_checks": [
                    DeploymentHealthCheck.from_dict(_item)
                    for _item in obj["health_checks"]
                ]
                if obj.get("health_checks") is not None
                else None,
                "volumes": [
                    RegionalDeploymentVolume.from_dict(_item)
                    for _item in obj["volumes"]
                ]
                if obj.get("volumes") is not None
                else None,
                "config_files": [
                    ConfigFile.from_dict(_item) for _item in obj["config_files"]
                ]
                if obj.get("config_files") is not None
                else None,
                "skip_cache": obj.get("skip_cache"),
                "mesh": obj.get("mesh")
                if obj.get("mesh") is not None
                else RegionalDeploymentMesh.REGIONAL_DEPLOYMENT_MESH_AUTO,
                "network_policy": NetworkPolicy.from_dict(obj["network_policy"])
                if obj.get("network_policy") is not None
                else None,
                "kill_timeout_secs": obj.get("kill_timeout_secs"),
                "container_runtime": obj.get("container_runtime"),
                "image_volumes": [
                    DeploymentImageVolume.from_dict(_item)
                    for _item in obj["image_volumes"]
                ]
                if obj.get("image_volumes") is not None
                else None,
                "docker": DockerSource.from_dict(obj["docker"])
                if obj.get("docker") is not None
                else None,
                "git": GitSource.from_dict(obj["git"])
                if obj.get("git") is not None
                else None,
                "archive": ArchiveSource.from_dict(obj["archive"])
                if obj.get("archive") is not None
                else None,
            }
        )
        return _obj
