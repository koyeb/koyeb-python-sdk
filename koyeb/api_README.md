# koyeb.api
Welcome to the Koyeb API documentation.  The Koyeb API allows you to interact with the Koyeb platform in a simple, programmatic way using conventional HTTP requests. The API has predictable resource-oriented URLs, allowing you to request, retrieve and execute actions on resources efficiently.  The API returns JSON-encoded responses and uses standard HTTP response codes, and verbs.  All of the functionality available in the Koyeb Control Panel is also available via the API, allowing you to automate repetitive and complex actions as required.  All production API requests are made to:  - https://app.koyeb.com/<version>  All data is sent and received as JSON.  ## Constructing Requests  Requests are made of three components:  - Base URL: `https://app.koyeb.com` - API Version: `v1` - Resource path: `apps`  To construct a proper request, you need to format the URL as follows:  `https://app.koyeb.com/{version}/{resource}`  Example: `https://app.koyeb.com/v1/apps`  The following code is an example request to retrieve the list of Apps.  ``` $ curl -H 'Authorization: Bearer 1111-1111-1111-1111-1111' https://app.koyeb.com/v1/apps {   \"apps\": [     {       \"id\": \"e267e09d-a2ef-4672-95c7-bf88d787a274\",       \"name\": \"demo\",       \"organization_id\": \"c402bcad-d06d-4fd6-8af2-08b790c0e249\",       \"updated_at\": \"2021-04-26T08:28:59.221274Z\",       \"created_at\": \"2021-04-26T08:28:59.221274Z\",       \"domains\": [         {           \"name\": \"demo-koyeb.koyeb.app\",           \"deployment_group\": \"prod\"         }       ]     },     {       \"id\": \"e38caea5-5acb-4fec-aa65-81749546b470\",       \"name\": \"www\",       \"organization_id\": \"c402bcad-d06d-4fd6-8af2-08b790c0e249\",       \"updated_at\": \"2021-05-04T08:56:40.557792Z\",       \"created_at\": \"2021-05-04T08:56:40.557792Z\",       \"domains\": [         {           \"name\": \"www-koyeb.koyeb.app\",           \"deployment_group\": \"prod\"         }       ]     }   ],   \"limit\": 20,   \"offset\": 0,   \"count\": 2 } ```  # Authentication  The Koyeb API uses API keys to authenticate requests. You can view and manage your API keys in the Koyeb Control Panel.  Your API keys carry many privileges. Take care to keep them secure! Do not share your secret API keys in publicly accessible areas such as GitHub, Slack, client-side code, and so forth.  To make an authenticated request, include a bearer-type Authorization header containing your API key, prefixed with `Bearer `:  ``` Authorization: Bearer <your-api-key> ```  All API requests must be made over HTTPS. Calls made over plain HTTP will fail. API requests without authentication will also fail.  # Errors  We use conventional HTTP response codes to indicate the success or failure of an API request.  In general, codes in the 2xx range indicate success, codes in the 4xx range indicate an error that resulted from the provided information (e.g., a required parameter is missing, resource not found), and codes in the 5xx range indicate an error with our servers.  ## HTTP Status Code Summary  - `200 OK` - Everything worked as expected. - `400 Bad Request` - Often missing a required parameter. - `401 Unauthorized` - No valid API key provided. - `402 Request Failed` - Parameters were valid, but the request failed. - `403 Forbidden` - Insufficient privileges to access the requested resource. - `404 Not Found` - The requested item doesn't exist. - `50x` Server errors - Something went wrong on the API domain's end.  Input and output data must be valid JSON with the appropriate Content-Type header set.  ## Attributes  - code:    - `invalid_argument`: Occur when your request has invalid parameters.   - `unknown_resource`: Occur when the resource doesn't exist.   - `authentication_error`: Arise when there is a problem with authentication.   - `rate_limit_error`: Too many requests hit the API too quickly.   - `authorization_required`: You don't have sufficient right to access the resource.   - `api_error`: API errors use in case of a problem with api domain's servers (extremely uncommon).  - message:    - A human-readable error giving more details about the error  - status:    - The HTTP code returned by the server.  - fields (Optional):    - An array of parameters with a human-readable message giving more details about the error.  ## Errors responses example  Response 400 (application/json)  ``` {   \"status\": 400,   \"code\": \"invalid_argument\",   \"message\": \"Invalid argument\",   \"fields\": [     {       \"field\": \"definition.docker.image\",       \"description\": \"cannot be blank\"     }   ] } ```  Response 401 (application/json)  ``` {   \"status\": 401,   \"code\": \"authentication_error\",   \"message\": \"Request unauthenticated with bearer\" } ```  Response 403 (application/json)  ``` {   \"status\": 403,   \"code\": \"authentication_required\",   \"message\": \"You don't have the requested permission to access to resource.\" } ```   Response 404 (application/json)  ``` {   \"status\": 404,   \"code\": \"unknown_resource\",   \"message\": \"App not found\" } ```  # Pagination  All top-level API resources receive a paginated response. For instance, list Apps, list Services, and others share a standard structure, taking two parameters: limit and offset.  **Paginated request**  Requests against paginated endpoints accept two query string arguments:  * *limit*, a positive integer lower or equal to 100 to select the number of items to display. * *offset*, an integer to indicate the position to start at.  Paginated endpoints usually also accept filters to search and sort results. These filters are documented along with each endpoint documentation. 

The `koyeb.api` package is automatically generated by the [OpenAPI Generator](https://openapi-generator.tech) project:

- API version: 1.0.0
- Package version: 1.7.2
- Generator version: 7.29.0-SNAPSHOT
- Build package: org.openapitools.codegen.languages.PythonClientCodegen

## Requirements.

Python 3.11+

## Installation & Usage

This python library package is generated without supporting files like setup.py or requirements files

To be able to use it, you will need these dependencies in your own package that uses this library:

* urllib3 >= 2.1.0, < 3.0.0
* python-dateutil >= 2.8.2
* pydantic >= 2.11
* typing-extensions >= 4.7.1

## Getting Started

In your own code, to use this library to connect and interact with koyeb.api,
you can run the following:

```python

import koyeb.api
from koyeb.api.rest import ApiException
from pprint import pprint

# Defining the host is optional and defaults to https://app.koyeb.com
# See configuration.py for a list of all supported configuration parameters.
configuration = koyeb.api.Configuration(
    host = "https://app.koyeb.com"
)

# The client must configure the authentication and authorization parameters
# in accordance with the API server security policy.
# Examples for each auth method are provided below, use the example that
# satisfies your auth use case.

# Configure API key authorization: Bearer
configuration.api_key['Bearer'] = os.environ["API_KEY"]

# Uncomment below to setup prefix (e.g. Bearer) for API key, if needed
# configuration.api_key_prefix['Bearer'] = 'Bearer'


# Enter a context with an instance of the API client
with koyeb.api.ApiClient(configuration) as api_client:
    # Create an instance of the API class
    api_instance = koyeb.api.AppsApi(api_client)
    app = koyeb.api.CreateApp() # CreateApp | 

    try:
        # Create App
        api_response = api_instance.create_app(app)
        print("The response of AppsApi->create_app:\n")
        pprint(api_response)
    except ApiException as e:
        print("Exception when calling AppsApi->create_app: %s\n" % e)

```

## Documentation for API Endpoints

All URIs are relative to *https://app.koyeb.com*

Class | Method | HTTP request | Description
------------ | ------------- | ------------- | -------------
*AppsApi* | [**create_app**](koyeb/api/docs/AppsApi.md#create_app) | **POST** /v1/apps | Create App
*AppsApi* | [**delete_app**](koyeb/api/docs/AppsApi.md#delete_app) | **DELETE** /v1/apps/{id} | Delete App
*AppsApi* | [**get_app**](koyeb/api/docs/AppsApi.md#get_app) | **GET** /v1/apps/{id} | Get App
*AppsApi* | [**list_app_events**](koyeb/api/docs/AppsApi.md#list_app_events) | **GET** /v1/app_events | List App events
*AppsApi* | [**list_apps**](koyeb/api/docs/AppsApi.md#list_apps) | **GET** /v1/apps | List App
*AppsApi* | [**pause_app**](koyeb/api/docs/AppsApi.md#pause_app) | **POST** /v1/apps/{id}/pause | Pause App
*AppsApi* | [**resume_app**](koyeb/api/docs/AppsApi.md#resume_app) | **POST** /v1/apps/{id}/resume | Resume App
*AppsApi* | [**update_app**](koyeb/api/docs/AppsApi.md#update_app) | **PUT** /v1/apps/{id} | Update App
*AppsApi* | [**update_app2**](koyeb/api/docs/AppsApi.md#update_app2) | **PATCH** /v1/apps/{id} | Update App
*ArchivesApi* | [**create_archive**](koyeb/api/docs/ArchivesApi.md#create_archive) | **POST** /v1/archives | Create Archive
*ArchivesApi* | [**delete_archive**](koyeb/api/docs/ArchivesApi.md#delete_archive) | **DELETE** /v1/archives/{id} | Delete Archive
*ArchivesApi* | [**get_archive**](koyeb/api/docs/ArchivesApi.md#get_archive) | **GET** /v1/archives/{id} | Get Archive
*ArchivesApi* | [**list_archives**](koyeb/api/docs/ArchivesApi.md#list_archives) | **GET** /v1/archives | List Archives
*CatalogDatacentersApi* | [**list_datacenters**](koyeb/api/docs/CatalogDatacentersApi.md#list_datacenters) | **GET** /v1/catalog/datacenters | List datacenters
*CatalogInstanceUsageApi* | [**list_usage**](koyeb/api/docs/CatalogInstanceUsageApi.md#list_usage) | **GET** /v1/catalog/usage | 
*CatalogInstancesApi* | [**get_catalog_instance**](koyeb/api/docs/CatalogInstancesApi.md#get_catalog_instance) | **GET** /v1/catalog/instances/{id} | Get Instance
*CatalogInstancesApi* | [**list_catalog_instances**](koyeb/api/docs/CatalogInstancesApi.md#list_catalog_instances) | **GET** /v1/catalog/instances | List Instances
*CatalogRegionsApi* | [**get_region**](koyeb/api/docs/CatalogRegionsApi.md#get_region) | **GET** /v1/catalog/regions/{id} | Get Region
*CatalogRegionsApi* | [**list_regions**](koyeb/api/docs/CatalogRegionsApi.md#list_regions) | **GET** /v1/catalog/regions | List Region
*ComposeApi* | [**compose**](koyeb/api/docs/ComposeApi.md#compose) | **POST** /v1/compose | Create resources from compose.
*CouponsApi* | [**check_coupon**](koyeb/api/docs/CouponsApi.md#check_coupon) | **GET** /v1/coupons/{code} | Check Coupon
*CouponsApi* | [**redeem_coupon**](koyeb/api/docs/CouponsApi.md#redeem_coupon) | **POST** /v1/coupons | Redeem Coupon
*CredentialsApi* | [**create_credential**](koyeb/api/docs/CredentialsApi.md#create_credential) | **POST** /v1/credentials | Create credential
*CredentialsApi* | [**delete_credential**](koyeb/api/docs/CredentialsApi.md#delete_credential) | **DELETE** /v1/credentials/{id} | Delete credential
*CredentialsApi* | [**get_credential**](koyeb/api/docs/CredentialsApi.md#get_credential) | **GET** /v1/credentials/{id} | Get credential
*CredentialsApi* | [**list_credentials**](koyeb/api/docs/CredentialsApi.md#list_credentials) | **GET** /v1/credentials | List credentials
*CredentialsApi* | [**update_credential**](koyeb/api/docs/CredentialsApi.md#update_credential) | **PUT** /v1/credentials/{id} | Update credential
*CredentialsApi* | [**update_credential2**](koyeb/api/docs/CredentialsApi.md#update_credential2) | **PATCH** /v1/credentials/{id} | Update credential
*DeploymentsApi* | [**cancel_deployment**](koyeb/api/docs/DeploymentsApi.md#cancel_deployment) | **POST** /v1/deployments/{id}/cancel | Cancel Deployment
*DeploymentsApi* | [**get_deployment**](koyeb/api/docs/DeploymentsApi.md#get_deployment) | **GET** /v1/deployments/{id} | Get Deployment
*DeploymentsApi* | [**get_deployment_scaling**](koyeb/api/docs/DeploymentsApi.md#get_deployment_scaling) | **GET** /v1/deployment/{id}/scaling | Get Deployment Scaling
*DeploymentsApi* | [**list_deployment_events**](koyeb/api/docs/DeploymentsApi.md#list_deployment_events) | **GET** /v1/deployment_events | List Deployment events
*DeploymentsApi* | [**list_deployments**](koyeb/api/docs/DeploymentsApi.md#list_deployments) | **GET** /v1/deployments | List Deployments
*DockerHelperApi* | [**verify_docker_image**](koyeb/api/docs/DockerHelperApi.md#verify_docker_image) | **GET** /v1/docker-helper/verify | Verify Docker Image
*DomainsApi* | [**create_domain**](koyeb/api/docs/DomainsApi.md#create_domain) | **POST** /v1/domains | Create Domain
*DomainsApi* | [**delete_domain**](koyeb/api/docs/DomainsApi.md#delete_domain) | **DELETE** /v1/domains/{id} | Delete Domain
*DomainsApi* | [**get_domain**](koyeb/api/docs/DomainsApi.md#get_domain) | **GET** /v1/domains/{id} | Get Domain
*DomainsApi* | [**list_domains**](koyeb/api/docs/DomainsApi.md#list_domains) | **GET** /v1/domains | List Domains
*DomainsApi* | [**refresh_domain_status**](koyeb/api/docs/DomainsApi.md#refresh_domain_status) | **POST** /v1/domains/{id}/refresh | Refresh Domain Status
*DomainsApi* | [**update_domain**](koyeb/api/docs/DomainsApi.md#update_domain) | **PATCH** /v1/domains/{id} | Update Domain
*EndpointsApi* | [**create_endpoint**](koyeb/api/docs/EndpointsApi.md#create_endpoint) | **POST** /v0/endpoints | Create an inference endpoint
*EndpointsApi* | [**delete_endpoint**](koyeb/api/docs/EndpointsApi.md#delete_endpoint) | **DELETE** /v0/endpoints/{id} | Delete an inference endpoint
*EndpointsApi* | [**get_endpoint**](koyeb/api/docs/EndpointsApi.md#get_endpoint) | **GET** /v0/endpoints/{id} | Get an inference endpoint
*EndpointsApi* | [**list_endpoints**](koyeb/api/docs/EndpointsApi.md#list_endpoints) | **GET** /v0/endpoints | List inference endpoints
*InstanceSnapshotsApi* | [**create_instance_snapshot**](koyeb/api/docs/InstanceSnapshotsApi.md#create_instance_snapshot) | **POST** /v1/instance_snapshots | 
*InstanceSnapshotsApi* | [**delete_instance_snapshot**](koyeb/api/docs/InstanceSnapshotsApi.md#delete_instance_snapshot) | **DELETE** /v1/instance_snapshots/{id} | 
*InstanceSnapshotsApi* | [**get_instance_snapshot**](koyeb/api/docs/InstanceSnapshotsApi.md#get_instance_snapshot) | **GET** /v1/instance_snapshots/{id} | 
*InstanceSnapshotsApi* | [**list_instance_snapshot_events**](koyeb/api/docs/InstanceSnapshotsApi.md#list_instance_snapshot_events) | **GET** /v1/instance_snapshot_events | 
*InstanceSnapshotsApi* | [**list_instance_snapshots**](koyeb/api/docs/InstanceSnapshotsApi.md#list_instance_snapshots) | **GET** /v1/instance_snapshots | 
*InstancesApi* | [**exec_command**](koyeb/api/docs/InstancesApi.md#exec_command) | **GET** /v1/streams/instances/exec | Exec Command
*InstancesApi* | [**get_instance**](koyeb/api/docs/InstancesApi.md#get_instance) | **GET** /v1/instances/{id} | Get Instance
*InstancesApi* | [**list_instance_events**](koyeb/api/docs/InstancesApi.md#list_instance_events) | **GET** /v1/instance_events | List Instance events
*InstancesApi* | [**list_instances**](koyeb/api/docs/InstancesApi.md#list_instances) | **GET** /v1/instances | List Instances
*IntercomApi* | [**get_intercom_profile**](koyeb/api/docs/IntercomApi.md#get_intercom_profile) | **GET** /v1/intercom/profile | Get intercom profile
*LogsApi* | [**query_logs**](koyeb/api/docs/LogsApi.md#query_logs) | **GET** /v1/streams/logs/query | Query logs
*LogsApi* | [**tail_logs**](koyeb/api/docs/LogsApi.md#tail_logs) | **GET** /v1/streams/logs/tail | Tails logs
*MetricsApi* | [**get_metrics**](koyeb/api/docs/MetricsApi.md#get_metrics) | **GET** /v1/streams/metrics | Get Metrics
*ModelCatalogApi* | [**get_model**](koyeb/api/docs/ModelCatalogApi.md#get_model) | **GET** /v0/model_catalog/models/{id} | Get a model of the catalog (preview)
*ModelCatalogApi* | [**list_models**](koyeb/api/docs/ModelCatalogApi.md#list_models) | **GET** /v0/model_catalog/models | List the models of the catalog (preview)
*OrganizationConfirmationsApi* | [**confirm_organization_action**](koyeb/api/docs/OrganizationConfirmationsApi.md#confirm_organization_action) | **POST** /v1/organization_confirmations/{id} | Confirm organization action
*OrganizationInvitationsApi* | [**create_organization_invitation**](koyeb/api/docs/OrganizationInvitationsApi.md#create_organization_invitation) | **POST** /v1/organization_invitations | Create Organization Invitation
*OrganizationInvitationsApi* | [**delete_organization_invitation**](koyeb/api/docs/OrganizationInvitationsApi.md#delete_organization_invitation) | **DELETE** /v1/organization_invitations/{id} | Delete Organization Invitation
*OrganizationInvitationsApi* | [**get_organization_invitation**](koyeb/api/docs/OrganizationInvitationsApi.md#get_organization_invitation) | **GET** /v1/organization_invitations/{id} | Get Organization Invitation
*OrganizationInvitationsApi* | [**list_organization_invitations**](koyeb/api/docs/OrganizationInvitationsApi.md#list_organization_invitations) | **GET** /v1/organization_invitations | List Organization Invitations
*OrganizationInvitationsApi* | [**resend_organization_invitation**](koyeb/api/docs/OrganizationInvitationsApi.md#resend_organization_invitation) | **POST** /v1/organization_invitations/{id}/resend | Resend Organization Invitation
*OrganizationMembersApi* | [**list_organization_members**](koyeb/api/docs/OrganizationMembersApi.md#list_organization_members) | **GET** /v1/organization_members | List organization members
*OrganizationMembersApi* | [**remove_organization_member**](koyeb/api/docs/OrganizationMembersApi.md#remove_organization_member) | **DELETE** /v1/organization_members/{id} | Remove an organization member
*OrganizationQuotasApi* | [**get_quotas**](koyeb/api/docs/OrganizationQuotasApi.md#get_quotas) | **GET** /v1/organizations/{organization_id}/quotas | 
*PaymentMethodsApi* | [**confirm_payment_authorization**](koyeb/api/docs/PaymentMethodsApi.md#confirm_payment_authorization) | **POST** /v1/payment_methods/{id}/confirm | Confirm payment authorization
*PaymentMethodsApi* | [**create_payment_authorization**](koyeb/api/docs/PaymentMethodsApi.md#create_payment_authorization) | **POST** /v1/payment_methods | Create payment authorization
*PaymentMethodsApi* | [**delete_payment_method**](koyeb/api/docs/PaymentMethodsApi.md#delete_payment_method) | **DELETE** /v1/payment_methods/{id} | Delete payment method
*PaymentMethodsApi* | [**get_payment_method**](koyeb/api/docs/PaymentMethodsApi.md#get_payment_method) | **GET** /v1/payment_methods/{id} | Get payment method
*PaymentMethodsApi* | [**list_payment_methods**](koyeb/api/docs/PaymentMethodsApi.md#list_payment_methods) | **GET** /v1/payment_methods | List payment methods
*PersistentVolumesApi* | [**create_persistent_volume**](koyeb/api/docs/PersistentVolumesApi.md#create_persistent_volume) | **POST** /v1/volumes | Create a PersistentVolume
*PersistentVolumesApi* | [**delete_persistent_volume**](koyeb/api/docs/PersistentVolumesApi.md#delete_persistent_volume) | **DELETE** /v1/volumes/{id} | Delete a PersistentVolume
*PersistentVolumesApi* | [**get_persistent_volume**](koyeb/api/docs/PersistentVolumesApi.md#get_persistent_volume) | **GET** /v1/volumes/{id} | Get a PersistentVolume
*PersistentVolumesApi* | [**list_persistent_volume_events**](koyeb/api/docs/PersistentVolumesApi.md#list_persistent_volume_events) | **GET** /v1/volume_events | List Persistent Volume events
*PersistentVolumesApi* | [**list_persistent_volumes**](koyeb/api/docs/PersistentVolumesApi.md#list_persistent_volumes) | **GET** /v1/volumes | List all PersistentVolumes
*PersistentVolumesApi* | [**update_persistent_volume**](koyeb/api/docs/PersistentVolumesApi.md#update_persistent_volume) | **POST** /v1/volumes/{id} | Update a PersistentVolume
*PoolClaimsApi* | [**claim**](koyeb/api/docs/PoolClaimsApi.md#claim) | **POST** /v1/claim | Claim a sandbox from a service pool
*PoolClaimsApi* | [**get_claim**](koyeb/api/docs/PoolClaimsApi.md#get_claim) | **GET** /v1/claims/{claim_id} | Get a claim
*PoolClaimsApi* | [**list_claim**](koyeb/api/docs/PoolClaimsApi.md#list_claim) | **GET** /v1/service_pools/{pool_id}/claims | List claims of a service pool
*ProfileApi* | [**accept_organization_invitation**](koyeb/api/docs/ProfileApi.md#accept_organization_invitation) | **POST** /v1/account/organization_invitations/{id}/accept | Accept Organization Invitation DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**clear_idenfy_verification_result**](koyeb/api/docs/ProfileApi.md#clear_idenfy_verification_result) | **POST** /v1/account/idenfy | ClearIdenfyVerificationResult marks the current result for idenfy as superseded
*ProfileApi* | [**decline_organization_invitation**](koyeb/api/docs/ProfileApi.md#decline_organization_invitation) | **POST** /v1/account/organization_invitations/{id}/decline | Decline Organization Invitation DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**get_current_organization**](koyeb/api/docs/ProfileApi.md#get_current_organization) | **GET** /v1/account/organization | Get Current Organization
*ProfileApi* | [**get_current_user**](koyeb/api/docs/ProfileApi.md#get_current_user) | **GET** /v1/account/profile | Get Current User
*ProfileApi* | [**get_idenfy_token**](koyeb/api/docs/ProfileApi.md#get_idenfy_token) | **GET** /v1/account/idenfy | Begin a session with iDenfy, emit an authToken
*ProfileApi* | [**get_o_auth_options**](koyeb/api/docs/ProfileApi.md#get_o_auth_options) | **GET** /v1/account/oauth | Get OAuth Providers
*ProfileApi* | [**get_user_organization_invitation**](koyeb/api/docs/ProfileApi.md#get_user_organization_invitation) | **GET** /v1/account/organization_invitations/{id} | Get User Organization Invitation DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**get_user_settings**](koyeb/api/docs/ProfileApi.md#get_user_settings) | **GET** /v1/account/settings | 
*ProfileApi* | [**list_user_organization_invitations**](koyeb/api/docs/ProfileApi.md#list_user_organization_invitations) | **GET** /v1/account/organization_invitations | List User Organization Invitations DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**list_user_organizations**](koyeb/api/docs/ProfileApi.md#list_user_organizations) | **GET** /v1/account/organizations | List User Organizations
*ProfileApi* | [**login_method**](koyeb/api/docs/ProfileApi.md#login_method) | **GET** /v1/account/login_method | Get the login method for an email address DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**o_auth_callback**](koyeb/api/docs/ProfileApi.md#o_auth_callback) | **POST** /v1/account/oauth | Authenticate using OAuth
*ProfileApi* | [**resend_email_validation**](koyeb/api/docs/ProfileApi.md#resend_email_validation) | **POST** /v1/account/resend_validation | Resend Email Verification DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**reset_password**](koyeb/api/docs/ProfileApi.md#reset_password) | **POST** /v1/account/reset_password | Reset Password DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**signup**](koyeb/api/docs/ProfileApi.md#signup) | **POST** /v1/account/signup | Signup DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**update_password**](koyeb/api/docs/ProfileApi.md#update_password) | **POST** /v1/account/update_password | Update Password DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**update_user**](koyeb/api/docs/ProfileApi.md#update_user) | **PUT** /v1/account/profile | Update User
*ProfileApi* | [**update_user2**](koyeb/api/docs/ProfileApi.md#update_user2) | **PATCH** /v1/account/profile | Update User
*ProfileApi* | [**update_user_settings**](koyeb/api/docs/ProfileApi.md#update_user_settings) | **PATCH** /v1/account/settings | 
*ProfileApi* | [**update_user_v2**](koyeb/api/docs/ProfileApi.md#update_user_v2) | **PUT** /v2/account/profile | Update User V2
*ProfileApi* | [**update_user_v22**](koyeb/api/docs/ProfileApi.md#update_user_v22) | **PATCH** /v2/account/profile | Update User V2
*ProfileApi* | [**validate**](koyeb/api/docs/ProfileApi.md#validate) | **POST** /v1/account/validate/{id} | Validate DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProjectsApi* | [**create_project**](koyeb/api/docs/ProjectsApi.md#create_project) | **POST** /v1/projects | Create project
*ProjectsApi* | [**delete_project**](koyeb/api/docs/ProjectsApi.md#delete_project) | **DELETE** /v1/projects/{id} | Delete project
*ProjectsApi* | [**get_project**](koyeb/api/docs/ProjectsApi.md#get_project) | **GET** /v1/projects/{id} | Get project
*ProjectsApi* | [**list_projects**](koyeb/api/docs/ProjectsApi.md#list_projects) | **GET** /v1/projects | List projects
*ProjectsApi* | [**update_project**](koyeb/api/docs/ProjectsApi.md#update_project) | **PUT** /v1/projects/{id} | Update project
*ProjectsApi* | [**update_project2**](koyeb/api/docs/ProjectsApi.md#update_project2) | **PATCH** /v1/projects/{id} | Update project
*ProvisioningApi* | [**create_stage_attempt**](koyeb/api/docs/ProvisioningApi.md#create_stage_attempt) | **POST** /v1/provisioning/{deployment_id}/status/{stage}/{attempt} | Create an attempt for a stage
*ProvisioningApi* | [**declare_stage_progress**](koyeb/api/docs/ProvisioningApi.md#declare_stage_progress) | **PATCH** /v1/provisioning/{deployment_id}/status/{stage}/{attempt} | Declare stage progress
*ProvisioningApi* | [**declare_step_progress**](koyeb/api/docs/ProvisioningApi.md#declare_step_progress) | **PATCH** /v1/provisioning/{deployment_id}/status/{stage}/{attempt}/{step} | Declare step progress
*QuotasApi* | [**get_organization_quotas_usage**](koyeb/api/docs/QuotasApi.md#get_organization_quotas_usage) | **GET** /v1/quotas/organizations/{organization_id}/usage | Return the organization&#39;s current quota usage alongside the plan&#39;s limits. Response is cached in Redis for 60s. Accept text/plain (or ?format&#x3D;prometheus) to receive the response rendered as Prometheus text exposition format (\&quot;koyeb_quota_&lt;x&gt;\&quot; for usage, \&quot;koyeb_quota_&lt;x&gt;_limit\&quot; for the plan limit) suitable for scraping into an external Prometheus.
*QuotasApi* | [**get_organization_workspace_quotas**](koyeb/api/docs/QuotasApi.md#get_organization_workspace_quotas) | **GET** /v1/quotas/organizations/{organization_id}/{workspace_id}/quotas | 
*QuotasApi* | [**review_organization_capacity**](koyeb/api/docs/QuotasApi.md#review_organization_capacity) | **POST** /v1/quotas/capacity | DEPRECATED: Review Organization Capacity
*RegionalDeploymentsApi* | [**get_regional_deployment**](koyeb/api/docs/RegionalDeploymentsApi.md#get_regional_deployment) | **GET** /v1/regional_deployments/{id} | Get Regional Deployment
*RegionalDeploymentsApi* | [**list_regional_deployment_events**](koyeb/api/docs/RegionalDeploymentsApi.md#list_regional_deployment_events) | **GET** /v1/regional_deployment_events | List Regional Deployment events
*RegionalDeploymentsApi* | [**list_regional_deployments**](koyeb/api/docs/RegionalDeploymentsApi.md#list_regional_deployments) | **GET** /v1/regional_deployments | List Regional Deployments
*RepositoriesApi* | [**list_branches**](koyeb/api/docs/RepositoriesApi.md#list_branches) | **GET** /v1/git/branches | List Branches
*RepositoriesApi* | [**list_repositories**](koyeb/api/docs/RepositoriesApi.md#list_repositories) | **GET** /v1/git/repositories | List Repositories
*RepositoriesApi* | [**resync_organization**](koyeb/api/docs/RepositoriesApi.md#resync_organization) | **POST** /v1/git/sync/organization/{organization_id} | Resync Organization
*SearchApi* | [**search**](koyeb/api/docs/SearchApi.md#search) | **GET** /v1/search | Search
*SecretsApi* | [**create_secret**](koyeb/api/docs/SecretsApi.md#create_secret) | **POST** /v1/secrets | Create Secret
*SecretsApi* | [**delete_secret**](koyeb/api/docs/SecretsApi.md#delete_secret) | **DELETE** /v1/secrets/{id} | Delete Secret
*SecretsApi* | [**get_secret**](koyeb/api/docs/SecretsApi.md#get_secret) | **GET** /v1/secrets/{id} | Get Secret
*SecretsApi* | [**list_secrets**](koyeb/api/docs/SecretsApi.md#list_secrets) | **GET** /v1/secrets | List Secrets
*SecretsApi* | [**reveal_secret**](koyeb/api/docs/SecretsApi.md#reveal_secret) | **POST** /v1/secrets/{id}/reveal | Reveal Secret
*SecretsApi* | [**update_secret**](koyeb/api/docs/SecretsApi.md#update_secret) | **PUT** /v1/secrets/{id} | Update Secret
*SecretsApi* | [**update_secret2**](koyeb/api/docs/SecretsApi.md#update_secret2) | **PATCH** /v1/secrets/{id} | Update Secret
*ServicePoolsApi* | [**create_service_pool**](koyeb/api/docs/ServicePoolsApi.md#create_service_pool) | **POST** /v1/service_pools | Create a ServicePool
*ServicePoolsApi* | [**delete_service_pool**](koyeb/api/docs/ServicePoolsApi.md#delete_service_pool) | **DELETE** /v1/service_pools/{id} | Delete a ServicePool
*ServicePoolsApi* | [**get_service_pool**](koyeb/api/docs/ServicePoolsApi.md#get_service_pool) | **GET** /v1/service_pools/{id} | Get a ServicePool
*ServicePoolsApi* | [**list_service_pools**](koyeb/api/docs/ServicePoolsApi.md#list_service_pools) | **GET** /v1/service_pools | List ServicePools
*ServicePoolsApi* | [**update_service_pool**](koyeb/api/docs/ServicePoolsApi.md#update_service_pool) | **PUT** /v1/service_pools/{id} | 
*ServiceViewsApi* | [**query_services_view**](koyeb/api/docs/ServiceViewsApi.md#query_services_view) | **GET** /v1/views/services | Query the Services view
*ServicesApi* | [**autocomplete**](koyeb/api/docs/ServicesApi.md#autocomplete) | **POST** /v1/services-autocomplete | Autocomplete definition
*ServicesApi* | [**create_service**](koyeb/api/docs/ServicesApi.md#create_service) | **POST** /v1/services | Create Service
*ServicesApi* | [**delete_service**](koyeb/api/docs/ServicesApi.md#delete_service) | **DELETE** /v1/services/{id} | Delete Service
*ServicesApi* | [**delete_service_scaling**](koyeb/api/docs/ServicesApi.md#delete_service_scaling) | **DELETE** /v1/services/{id}/scale | Delete Service Scaling
*ServicesApi* | [**get_service**](koyeb/api/docs/ServicesApi.md#get_service) | **GET** /v1/services/{id} | Get Service
*ServicesApi* | [**get_service_scaling**](koyeb/api/docs/ServicesApi.md#get_service_scaling) | **GET** /v1/services/{id}/scale | Get Service Scaling
*ServicesApi* | [**list_service_events**](koyeb/api/docs/ServicesApi.md#list_service_events) | **GET** /v1/service_events | List Service events
*ServicesApi* | [**list_services**](koyeb/api/docs/ServicesApi.md#list_services) | **GET** /v1/services | List Services
*ServicesApi* | [**pause_service**](koyeb/api/docs/ServicesApi.md#pause_service) | **POST** /v1/services/{id}/pause | Pause Service
*ServicesApi* | [**re_deploy**](koyeb/api/docs/ServicesApi.md#re_deploy) | **POST** /v1/services/{id}/redeploy | ReDeploy Service
*ServicesApi* | [**resume_service**](koyeb/api/docs/ServicesApi.md#resume_service) | **POST** /v1/services/{id}/resume | Resume Service
*ServicesApi* | [**update_service**](koyeb/api/docs/ServicesApi.md#update_service) | **PUT** /v1/services/{id} | Update Service
*ServicesApi* | [**update_service2**](koyeb/api/docs/ServicesApi.md#update_service2) | **PATCH** /v1/services/{id} | Update Service
*ServicesApi* | [**update_service_scaling**](koyeb/api/docs/ServicesApi.md#update_service_scaling) | **PUT** /v1/services/{id}/scale | Update Service Scaling
*SessionsApi* | [**login**](koyeb/api/docs/SessionsApi.md#login) | **POST** /v1/account/login | Login user DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*SessionsApi* | [**logout**](koyeb/api/docs/SessionsApi.md#logout) | **DELETE** /v1/account/logout | Logout user DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*SessionsApi* | [**new_session**](koyeb/api/docs/SessionsApi.md#new_session) | **POST** /v1/account/session | New session
*SessionsApi* | [**refresh_token**](koyeb/api/docs/SessionsApi.md#refresh_token) | **PUT** /v1/account/refresh | Refresh token DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*SnapshotsApi* | [**create_snapshot**](koyeb/api/docs/SnapshotsApi.md#create_snapshot) | **POST** /v1/snapshots | Create a Snapshot
*SnapshotsApi* | [**delete_snapshot**](koyeb/api/docs/SnapshotsApi.md#delete_snapshot) | **DELETE** /v1/snapshots/{id} | Delete a Snapshot
*SnapshotsApi* | [**get_snapshot**](koyeb/api/docs/SnapshotsApi.md#get_snapshot) | **GET** /v1/snapshots/{id} | Get a Snapshot
*SnapshotsApi* | [**list_snapshots**](koyeb/api/docs/SnapshotsApi.md#list_snapshots) | **GET** /v1/snapshots | List all Snapshots
*SnapshotsApi* | [**update_snapshot**](koyeb/api/docs/SnapshotsApi.md#update_snapshot) | **POST** /v1/snapshots/{id} | Update a Snapshot
*SubscriptionsApi* | [**get_subscription**](koyeb/api/docs/SubscriptionsApi.md#get_subscription) | **GET** /v1/subscriptions/{id} | Get Subscription
*SummaryApi* | [**get_organization_summary**](koyeb/api/docs/SummaryApi.md#get_organization_summary) | **GET** /v1/organizations/{organization_id}/summary | Get organization usage summary
*UsagesApi* | [**get_organization_usage**](koyeb/api/docs/UsagesApi.md#get_organization_usage) | **GET** /v1/usages | Get organization usage
*UsagesApi* | [**get_organization_usage_details**](koyeb/api/docs/UsagesApi.md#get_organization_usage_details) | **GET** /v1/usages/details | Get organization usage details
*UsersApi* | [**delete_user**](koyeb/api/docs/UsersApi.md#delete_user) | **DELETE** /v1/users/{id} | Delete user
*UsersApi* | [**delete_user_v2**](koyeb/api/docs/UsersApi.md#delete_user_v2) | **DELETE** /v2/users/{id} | V2 Delete user
*ActivityApi* | [**get_account_activities**](koyeb/api/docs/ActivityApi.md#get_account_activities) | **GET** /v1/account/activities | 
*ActivityApi* | [**list_activities**](koyeb/api/docs/ActivityApi.md#list_activities) | **GET** /v1/activities | List Activities
*ActivityApi* | [**list_notifications**](koyeb/api/docs/ActivityApi.md#list_notifications) | **GET** /v1/notifications | List Notifications
*BillingApi* | [**has_unpaid_invoices**](koyeb/api/docs/BillingApi.md#has_unpaid_invoices) | **GET** /v1/billing/has_unpaid_invoices | Experimental: Has unpaid invoices
*BillingApi* | [**manage**](koyeb/api/docs/BillingApi.md#manage) | **GET** /v1/billing/manage | 
*BillingApi* | [**next_invoice**](koyeb/api/docs/BillingApi.md#next_invoice) | **GET** /v1/billing/next_invoice | Experimental: Fetch next invoice
*InviteApi* | [**create_invite**](koyeb/api/docs/InviteApi.md#create_invite) | **POST** /v1/account/invite | DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*OrganizationApi* | [**create_access_token**](koyeb/api/docs/OrganizationApi.md#create_access_token) | **POST** /v1/organizations/{id}/access_token | CreateAccessToken
*OrganizationApi* | [**create_budget**](koyeb/api/docs/OrganizationApi.md#create_budget) | **POST** /v1/organizations/{organization_id}/budget | Create Budget
*OrganizationApi* | [**create_organization**](koyeb/api/docs/OrganizationApi.md#create_organization) | **POST** /v1/organizations | Create Organization
*OrganizationApi* | [**deactivate_organization**](koyeb/api/docs/OrganizationApi.md#deactivate_organization) | **POST** /v1/organizations/{id}/deactivate | Deactivate an Organization
*OrganizationApi* | [**delete_budget**](koyeb/api/docs/OrganizationApi.md#delete_budget) | **DELETE** /v1/organizations/{organization_id}/budget | Delete Budget
*OrganizationApi* | [**delete_organization**](koyeb/api/docs/OrganizationApi.md#delete_organization) | **DELETE** /v1/organizations/{id} | Delete an Organization
*OrganizationApi* | [**get_budget**](koyeb/api/docs/OrganizationApi.md#get_budget) | **GET** /v1/organizations/{organization_id}/budget | Get Budget
*OrganizationApi* | [**get_github_installation**](koyeb/api/docs/OrganizationApi.md#get_github_installation) | **GET** /v1/github/installation | Fetch Github Installation configuration
*OrganizationApi* | [**get_organization**](koyeb/api/docs/OrganizationApi.md#get_organization) | **GET** /v1/organizations/{id} | Get Organization
*OrganizationApi* | [**github_installation**](koyeb/api/docs/OrganizationApi.md#github_installation) | **POST** /v1/github/installation | Start Github Installation
*OrganizationApi* | [**reactivate_organization**](koyeb/api/docs/OrganizationApi.md#reactivate_organization) | **POST** /v1/organizations/{id}/reactivate | Reactivate an Organization
*OrganizationApi* | [**switch_organization**](koyeb/api/docs/OrganizationApi.md#switch_organization) | **POST** /v1/organizations/{id}/switch | Switch Organization context DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*OrganizationApi* | [**unscope_organization_token**](koyeb/api/docs/OrganizationApi.md#unscope_organization_token) | **POST** /v1/unscope_organization_token | Unscope Organization Token
*OrganizationApi* | [**update_budget**](koyeb/api/docs/OrganizationApi.md#update_budget) | **PUT** /v1/organizations/{organization_id}/budget | Update Budget
*OrganizationApi* | [**update_organization**](koyeb/api/docs/OrganizationApi.md#update_organization) | **PUT** /v1/organizations/{id} | Update Organization
*OrganizationApi* | [**update_organization2**](koyeb/api/docs/OrganizationApi.md#update_organization2) | **PATCH** /v1/organizations/{id} | Update Organization
*OrganizationApi* | [**update_organization_default_project**](koyeb/api/docs/OrganizationApi.md#update_organization_default_project) | **PUT** /v1/organizations/{id}/default_project | Update Organization&#39;s default project
*OrganizationApi* | [**update_organization_name**](koyeb/api/docs/OrganizationApi.md#update_organization_name) | **PUT** /v1/organizations/{id}/name | Update Organization Name
*OrganizationApi* | [**update_organization_plan**](koyeb/api/docs/OrganizationApi.md#update_organization_plan) | **POST** /v1/organizations/{id}/plan | Update Organization plan
*OrganizationApi* | [**upsert_signup_qualification**](koyeb/api/docs/OrganizationApi.md#upsert_signup_qualification) | **POST** /v1/organizations/{id}/signup_qualification | Upsert Organization&#39;s signup qualification
*SsoApi* | [**canny_auth**](koyeb/api/docs/SsoApi.md#canny_auth) | **POST** /v1/sso/canny | 
*SsoApi* | [**discourse_auth**](koyeb/api/docs/SsoApi.md#discourse_auth) | **POST** /v1/sso/discourse | 


## Documentation For Models

 - [AcceptOrganizationInvitationReply](koyeb/api/docs/AcceptOrganizationInvitationReply.md)
 - [Action](koyeb/api/docs/Action.md)
 - [Activity](koyeb/api/docs/Activity.md)
 - [ActivityList](koyeb/api/docs/ActivityList.md)
 - [App](koyeb/api/docs/App.md)
 - [AppEvent](koyeb/api/docs/AppEvent.md)
 - [AppLifeCycle](koyeb/api/docs/AppLifeCycle.md)
 - [AppListItem](koyeb/api/docs/AppListItem.md)
 - [AppStatus](koyeb/api/docs/AppStatus.md)
 - [AppUsage](koyeb/api/docs/AppUsage.md)
 - [AppsSummary](koyeb/api/docs/AppsSummary.md)
 - [Archive](koyeb/api/docs/Archive.md)
 - [ArchiveDeploymentMetadata](koyeb/api/docs/ArchiveDeploymentMetadata.md)
 - [ArchiveSource](koyeb/api/docs/ArchiveSource.md)
 - [ArchiveStatus](koyeb/api/docs/ArchiveStatus.md)
 - [AutoRelease](koyeb/api/docs/AutoRelease.md)
 - [AutoReleaseGroup](koyeb/api/docs/AutoReleaseGroup.md)
 - [AutocompleteReply](koyeb/api/docs/AutocompleteReply.md)
 - [AutocompleteRequest](koyeb/api/docs/AutocompleteRequest.md)
 - [AvailabilityLevel](koyeb/api/docs/AvailabilityLevel.md)
 - [AzureContainerRegistryConfiguration](koyeb/api/docs/AzureContainerRegistryConfiguration.md)
 - [BasicAuthPolicy](koyeb/api/docs/BasicAuthPolicy.md)
 - [Budget](koyeb/api/docs/Budget.md)
 - [BuildpackBuilder](koyeb/api/docs/BuildpackBuilder.md)
 - [CannyAuthReply](koyeb/api/docs/CannyAuthReply.md)
 - [CatalogGPUDetails](koyeb/api/docs/CatalogGPUDetails.md)
 - [CatalogInstance](koyeb/api/docs/CatalogInstance.md)
 - [CatalogInstanceListItem](koyeb/api/docs/CatalogInstanceListItem.md)
 - [CatalogUsage](koyeb/api/docs/CatalogUsage.md)
 - [CheckCouponReply](koyeb/api/docs/CheckCouponReply.md)
 - [ClearIdenfyVerificationResultRequest](koyeb/api/docs/ClearIdenfyVerificationResultRequest.md)
 - [ComposeReply](koyeb/api/docs/ComposeReply.md)
 - [ConfigFile](koyeb/api/docs/ConfigFile.md)
 - [ConfirmPaymentAuthorizationReply](koyeb/api/docs/ConfirmPaymentAuthorizationReply.md)
 - [CreateAccessTokenReply](koyeb/api/docs/CreateAccessTokenReply.md)
 - [CreateAccessTokenRequest](koyeb/api/docs/CreateAccessTokenRequest.md)
 - [CreateAccountRequest](koyeb/api/docs/CreateAccountRequest.md)
 - [CreateApp](koyeb/api/docs/CreateApp.md)
 - [CreateAppReply](koyeb/api/docs/CreateAppReply.md)
 - [CreateArchive](koyeb/api/docs/CreateArchive.md)
 - [CreateArchiveReply](koyeb/api/docs/CreateArchiveReply.md)
 - [CreateBudgetReply](koyeb/api/docs/CreateBudgetReply.md)
 - [CreateCompose](koyeb/api/docs/CreateCompose.md)
 - [CreateCredential](koyeb/api/docs/CreateCredential.md)
 - [CreateCredentialReply](koyeb/api/docs/CreateCredentialReply.md)
 - [CreateDomain](koyeb/api/docs/CreateDomain.md)
 - [CreateDomainReply](koyeb/api/docs/CreateDomainReply.md)
 - [CreateEndpointReply](koyeb/api/docs/CreateEndpointReply.md)
 - [CreateEndpointRequest](koyeb/api/docs/CreateEndpointRequest.md)
 - [CreateInstanceSnapshotReply](koyeb/api/docs/CreateInstanceSnapshotReply.md)
 - [CreateInstanceSnapshotRequest](koyeb/api/docs/CreateInstanceSnapshotRequest.md)
 - [CreateOrganizationInvitationReply](koyeb/api/docs/CreateOrganizationInvitationReply.md)
 - [CreateOrganizationInvitationRequest](koyeb/api/docs/CreateOrganizationInvitationRequest.md)
 - [CreateOrganizationReply](koyeb/api/docs/CreateOrganizationReply.md)
 - [CreateOrganizationRequest](koyeb/api/docs/CreateOrganizationRequest.md)
 - [CreatePaymentAuthorizationReply](koyeb/api/docs/CreatePaymentAuthorizationReply.md)
 - [CreatePersistentVolumeReply](koyeb/api/docs/CreatePersistentVolumeReply.md)
 - [CreatePersistentVolumeRequest](koyeb/api/docs/CreatePersistentVolumeRequest.md)
 - [CreateProject](koyeb/api/docs/CreateProject.md)
 - [CreateProjectReply](koyeb/api/docs/CreateProjectReply.md)
 - [CreateSecret](koyeb/api/docs/CreateSecret.md)
 - [CreateSecretReply](koyeb/api/docs/CreateSecretReply.md)
 - [CreateService](koyeb/api/docs/CreateService.md)
 - [CreateServicePool](koyeb/api/docs/CreateServicePool.md)
 - [CreateServicePoolReply](koyeb/api/docs/CreateServicePoolReply.md)
 - [CreateServiceReply](koyeb/api/docs/CreateServiceReply.md)
 - [CreateSnapshotReply](koyeb/api/docs/CreateSnapshotReply.md)
 - [CreateSnapshotRequest](koyeb/api/docs/CreateSnapshotRequest.md)
 - [CreateStageAttemptRequest](koyeb/api/docs/CreateStageAttemptRequest.md)
 - [Credential](koyeb/api/docs/Credential.md)
 - [CredentialType](koyeb/api/docs/CredentialType.md)
 - [DatabaseDeploymentMetadata](koyeb/api/docs/DatabaseDeploymentMetadata.md)
 - [DatabaseRolePassword](koyeb/api/docs/DatabaseRolePassword.md)
 - [DatabaseSource](koyeb/api/docs/DatabaseSource.md)
 - [DatabaseUsage](koyeb/api/docs/DatabaseUsage.md)
 - [DatabaseUsageDetails](koyeb/api/docs/DatabaseUsageDetails.md)
 - [DatacenterListItem](koyeb/api/docs/DatacenterListItem.md)
 - [DeactivateOrganizationReply](koyeb/api/docs/DeactivateOrganizationReply.md)
 - [DeactivateOrganizationRequest](koyeb/api/docs/DeactivateOrganizationRequest.md)
 - [DeclareStageProgressRequest](koyeb/api/docs/DeclareStageProgressRequest.md)
 - [DeclareStepProgressRequest](koyeb/api/docs/DeclareStepProgressRequest.md)
 - [DeclineOrganizationInvitationReply](koyeb/api/docs/DeclineOrganizationInvitationReply.md)
 - [DeleteInstanceSnapshotReply](koyeb/api/docs/DeleteInstanceSnapshotReply.md)
 - [DeleteOrganizationReply](koyeb/api/docs/DeleteOrganizationReply.md)
 - [DeletePersistentVolumeReply](koyeb/api/docs/DeletePersistentVolumeReply.md)
 - [DeleteSnapshotReply](koyeb/api/docs/DeleteSnapshotReply.md)
 - [DeleteUserReply](koyeb/api/docs/DeleteUserReply.md)
 - [Deployment](koyeb/api/docs/Deployment.md)
 - [DeploymentDatabaseInfo](koyeb/api/docs/DeploymentDatabaseInfo.md)
 - [DeploymentDefinition](koyeb/api/docs/DeploymentDefinition.md)
 - [DeploymentDefinitionType](koyeb/api/docs/DeploymentDefinitionType.md)
 - [DeploymentEnv](koyeb/api/docs/DeploymentEnv.md)
 - [DeploymentEvent](koyeb/api/docs/DeploymentEvent.md)
 - [DeploymentHealthCheck](koyeb/api/docs/DeploymentHealthCheck.md)
 - [DeploymentImageVolume](koyeb/api/docs/DeploymentImageVolume.md)
 - [DeploymentInstanceType](koyeb/api/docs/DeploymentInstanceType.md)
 - [DeploymentListItem](koyeb/api/docs/DeploymentListItem.md)
 - [DeploymentMesh](koyeb/api/docs/DeploymentMesh.md)
 - [DeploymentMetadata](koyeb/api/docs/DeploymentMetadata.md)
 - [DeploymentNeonPostgresDatabaseInfo](koyeb/api/docs/DeploymentNeonPostgresDatabaseInfo.md)
 - [DeploymentNeonPostgresDatabaseInfoRole](koyeb/api/docs/DeploymentNeonPostgresDatabaseInfoRole.md)
 - [DeploymentPort](koyeb/api/docs/DeploymentPort.md)
 - [DeploymentProvisioningInfo](koyeb/api/docs/DeploymentProvisioningInfo.md)
 - [DeploymentProvisioningInfoStage](koyeb/api/docs/DeploymentProvisioningInfoStage.md)
 - [DeploymentProvisioningInfoStageBuildAttempt](koyeb/api/docs/DeploymentProvisioningInfoStageBuildAttempt.md)
 - [DeploymentProvisioningInfoStageBuildAttemptBuildStep](koyeb/api/docs/DeploymentProvisioningInfoStageBuildAttemptBuildStep.md)
 - [DeploymentProvisioningInfoStageStatus](koyeb/api/docs/DeploymentProvisioningInfoStageStatus.md)
 - [DeploymentProxyPort](koyeb/api/docs/DeploymentProxyPort.md)
 - [DeploymentProxyPortMetadata](koyeb/api/docs/DeploymentProxyPortMetadata.md)
 - [DeploymentRole](koyeb/api/docs/DeploymentRole.md)
 - [DeploymentRoute](koyeb/api/docs/DeploymentRoute.md)
 - [DeploymentScaling](koyeb/api/docs/DeploymentScaling.md)
 - [DeploymentScalingTarget](koyeb/api/docs/DeploymentScalingTarget.md)
 - [DeploymentScalingTargetAverageCPU](koyeb/api/docs/DeploymentScalingTargetAverageCPU.md)
 - [DeploymentScalingTargetAverageMem](koyeb/api/docs/DeploymentScalingTargetAverageMem.md)
 - [DeploymentScalingTargetConcurrentRequests](koyeb/api/docs/DeploymentScalingTargetConcurrentRequests.md)
 - [DeploymentScalingTargetRequestsPerSecond](koyeb/api/docs/DeploymentScalingTargetRequestsPerSecond.md)
 - [DeploymentScalingTargetRequestsResponseTime](koyeb/api/docs/DeploymentScalingTargetRequestsResponseTime.md)
 - [DeploymentScalingTargetSleepIdleDelay](koyeb/api/docs/DeploymentScalingTargetSleepIdleDelay.md)
 - [DeploymentStatus](koyeb/api/docs/DeploymentStatus.md)
 - [DeploymentStrategy](koyeb/api/docs/DeploymentStrategy.md)
 - [DeploymentStrategyType](koyeb/api/docs/DeploymentStrategyType.md)
 - [DeploymentVolume](koyeb/api/docs/DeploymentVolume.md)
 - [DesiredDeployment](koyeb/api/docs/DesiredDeployment.md)
 - [DesiredDeploymentGroup](koyeb/api/docs/DesiredDeploymentGroup.md)
 - [DigitalOceanRegistryConfiguration](koyeb/api/docs/DigitalOceanRegistryConfiguration.md)
 - [DiscourseAuthReply](koyeb/api/docs/DiscourseAuthReply.md)
 - [DiscourseAuthRequest](koyeb/api/docs/DiscourseAuthRequest.md)
 - [DockerBuilder](koyeb/api/docs/DockerBuilder.md)
 - [DockerDeploymentMetadata](koyeb/api/docs/DockerDeploymentMetadata.md)
 - [DockerHubRegistryConfiguration](koyeb/api/docs/DockerHubRegistryConfiguration.md)
 - [DockerSource](koyeb/api/docs/DockerSource.md)
 - [Domain](koyeb/api/docs/Domain.md)
 - [DomainLoadBalancerKoyeb](koyeb/api/docs/DomainLoadBalancerKoyeb.md)
 - [DomainLoadBalancerQuotas](koyeb/api/docs/DomainLoadBalancerQuotas.md)
 - [DomainStatus](koyeb/api/docs/DomainStatus.md)
 - [DomainType](koyeb/api/docs/DomainType.md)
 - [DomainsSummary](koyeb/api/docs/DomainsSummary.md)
 - [EgressPolicy](koyeb/api/docs/EgressPolicy.md)
 - [EgressPolicyMode](koyeb/api/docs/EgressPolicyMode.md)
 - [Endpoint](koyeb/api/docs/Endpoint.md)
 - [EndpointEnv](koyeb/api/docs/EndpointEnv.md)
 - [EndpointStatus](koyeb/api/docs/EndpointStatus.md)
 - [Env](koyeb/api/docs/Env.md)
 - [Error](koyeb/api/docs/Error.md)
 - [ErrorField](koyeb/api/docs/ErrorField.md)
 - [ErrorWithFields](koyeb/api/docs/ErrorWithFields.md)
 - [ExecCommandIO](koyeb/api/docs/ExecCommandIO.md)
 - [ExecCommandReply](koyeb/api/docs/ExecCommandReply.md)
 - [ExecCommandRequestBody](koyeb/api/docs/ExecCommandRequestBody.md)
 - [ExecCommandRequestIdType](koyeb/api/docs/ExecCommandRequestIdType.md)
 - [ExecCommandRequestTerminalSize](koyeb/api/docs/ExecCommandRequestTerminalSize.md)
 - [GCPContainerRegistryConfiguration](koyeb/api/docs/GCPContainerRegistryConfiguration.md)
 - [GRPCHealthCheck](koyeb/api/docs/GRPCHealthCheck.md)
 - [GetAppReply](koyeb/api/docs/GetAppReply.md)
 - [GetArchiveReply](koyeb/api/docs/GetArchiveReply.md)
 - [GetBudgetReply](koyeb/api/docs/GetBudgetReply.md)
 - [GetCatalogInstanceReply](koyeb/api/docs/GetCatalogInstanceReply.md)
 - [GetCredentialReply](koyeb/api/docs/GetCredentialReply.md)
 - [GetDeploymentReply](koyeb/api/docs/GetDeploymentReply.md)
 - [GetDeploymentScalingReply](koyeb/api/docs/GetDeploymentScalingReply.md)
 - [GetDeploymentScalingReplyItem](koyeb/api/docs/GetDeploymentScalingReplyItem.md)
 - [GetDomainReply](koyeb/api/docs/GetDomainReply.md)
 - [GetEndpointReply](koyeb/api/docs/GetEndpointReply.md)
 - [GetGithubInstallationReply](koyeb/api/docs/GetGithubInstallationReply.md)
 - [GetIdenfyTokenReply](koyeb/api/docs/GetIdenfyTokenReply.md)
 - [GetInstanceReply](koyeb/api/docs/GetInstanceReply.md)
 - [GetInstanceSnapshotReply](koyeb/api/docs/GetInstanceSnapshotReply.md)
 - [GetIntercomProfileReply](koyeb/api/docs/GetIntercomProfileReply.md)
 - [GetMetricsReply](koyeb/api/docs/GetMetricsReply.md)
 - [GetMetricsReplyMetric](koyeb/api/docs/GetMetricsReplyMetric.md)
 - [GetModelReply](koyeb/api/docs/GetModelReply.md)
 - [GetOAuthOptionsReply](koyeb/api/docs/GetOAuthOptionsReply.md)
 - [GetOrganizationInvitationReply](koyeb/api/docs/GetOrganizationInvitationReply.md)
 - [GetOrganizationQuotasUsageReply](koyeb/api/docs/GetOrganizationQuotasUsageReply.md)
 - [GetOrganizationReply](koyeb/api/docs/GetOrganizationReply.md)
 - [GetOrganizationSummaryReply](koyeb/api/docs/GetOrganizationSummaryReply.md)
 - [GetOrganizationUsageDetailsReply](koyeb/api/docs/GetOrganizationUsageDetailsReply.md)
 - [GetOrganizationUsageReply](koyeb/api/docs/GetOrganizationUsageReply.md)
 - [GetPaymentMethodReply](koyeb/api/docs/GetPaymentMethodReply.md)
 - [GetPersistentVolumeReply](koyeb/api/docs/GetPersistentVolumeReply.md)
 - [GetPoolClaimReply](koyeb/api/docs/GetPoolClaimReply.md)
 - [GetProjectReply](koyeb/api/docs/GetProjectReply.md)
 - [GetQuotasReply](koyeb/api/docs/GetQuotasReply.md)
 - [GetRegionReply](koyeb/api/docs/GetRegionReply.md)
 - [GetRegionalDeploymentReply](koyeb/api/docs/GetRegionalDeploymentReply.md)
 - [GetSecretReply](koyeb/api/docs/GetSecretReply.md)
 - [GetServicePoolReply](koyeb/api/docs/GetServicePoolReply.md)
 - [GetServiceReply](koyeb/api/docs/GetServiceReply.md)
 - [GetServiceScalingReply](koyeb/api/docs/GetServiceScalingReply.md)
 - [GetSnapshotReply](koyeb/api/docs/GetSnapshotReply.md)
 - [GetSubscriptionReply](koyeb/api/docs/GetSubscriptionReply.md)
 - [GetUserOrganizationInvitationReply](koyeb/api/docs/GetUserOrganizationInvitationReply.md)
 - [GetUserSettingsReply](koyeb/api/docs/GetUserSettingsReply.md)
 - [GitDeploymentMetadata](koyeb/api/docs/GitDeploymentMetadata.md)
 - [GitEnvDeploymentMetadata](koyeb/api/docs/GitEnvDeploymentMetadata.md)
 - [GitHubRegistryConfiguration](koyeb/api/docs/GitHubRegistryConfiguration.md)
 - [GitLabRegistryConfiguration](koyeb/api/docs/GitLabRegistryConfiguration.md)
 - [GitSource](koyeb/api/docs/GitSource.md)
 - [GithubInstallationReply](koyeb/api/docs/GithubInstallationReply.md)
 - [GithubInstallationRequest](koyeb/api/docs/GithubInstallationRequest.md)
 - [GoogleProtobufAny](koyeb/api/docs/GoogleProtobufAny.md)
 - [GoogleProtobufNullValue](koyeb/api/docs/GoogleProtobufNullValue.md)
 - [GoogleRpcStatus](koyeb/api/docs/GoogleRpcStatus.md)
 - [HTTPHeader](koyeb/api/docs/HTTPHeader.md)
 - [HTTPHealthCheck](koyeb/api/docs/HTTPHealthCheck.md)
 - [HasUnpaidInvoicesReply](koyeb/api/docs/HasUnpaidInvoicesReply.md)
 - [Instance](koyeb/api/docs/Instance.md)
 - [InstanceAvailability](koyeb/api/docs/InstanceAvailability.md)
 - [InstanceEvent](koyeb/api/docs/InstanceEvent.md)
 - [InstanceListItem](koyeb/api/docs/InstanceListItem.md)
 - [InstanceSnapshot](koyeb/api/docs/InstanceSnapshot.md)
 - [InstanceSnapshotEvent](koyeb/api/docs/InstanceSnapshotEvent.md)
 - [InstanceSnapshotQuotas](koyeb/api/docs/InstanceSnapshotQuotas.md)
 - [InstanceSnapshotStatus](koyeb/api/docs/InstanceSnapshotStatus.md)
 - [InstanceSnapshotType](koyeb/api/docs/InstanceSnapshotType.md)
 - [InstanceSnapshotTypeUsage](koyeb/api/docs/InstanceSnapshotTypeUsage.md)
 - [InstanceStatus](koyeb/api/docs/InstanceStatus.md)
 - [InstanceTypeUsage](koyeb/api/docs/InstanceTypeUsage.md)
 - [InstanceUsage](koyeb/api/docs/InstanceUsage.md)
 - [InstancesSummary](koyeb/api/docs/InstancesSummary.md)
 - [InviteUserRequest](koyeb/api/docs/InviteUserRequest.md)
 - [KgitproxyBranch](koyeb/api/docs/KgitproxyBranch.md)
 - [KgitproxyGitHubRepository](koyeb/api/docs/KgitproxyGitHubRepository.md)
 - [KgitproxyGithubInstallationStatus](koyeb/api/docs/KgitproxyGithubInstallationStatus.md)
 - [KgitproxyIndexingStatus](koyeb/api/docs/KgitproxyIndexingStatus.md)
 - [KgitproxyListBranchesReply](koyeb/api/docs/KgitproxyListBranchesReply.md)
 - [KgitproxyListRepositoriesReply](koyeb/api/docs/KgitproxyListRepositoriesReply.md)
 - [KgitproxyRepository](koyeb/api/docs/KgitproxyRepository.md)
 - [KgitproxyRepositoryProvider](koyeb/api/docs/KgitproxyRepositoryProvider.md)
 - [KmetaGetOrganizationWorkspaceQuotasReply](koyeb/api/docs/KmetaGetOrganizationWorkspaceQuotasReply.md)
 - [KsearchApp](koyeb/api/docs/KsearchApp.md)
 - [KsearchGlobalDeployment](koyeb/api/docs/KsearchGlobalDeployment.md)
 - [KsearchInstance](koyeb/api/docs/KsearchInstance.md)
 - [KsearchOrganization](koyeb/api/docs/KsearchOrganization.md)
 - [KsearchRegionalDeployment](koyeb/api/docs/KsearchRegionalDeployment.md)
 - [KsearchSearchReply](koyeb/api/docs/KsearchSearchReply.md)
 - [KsearchService](koyeb/api/docs/KsearchService.md)
 - [KsearchUser](koyeb/api/docs/KsearchUser.md)
 - [LifecycleQuotas](koyeb/api/docs/LifecycleQuotas.md)
 - [ListAppEventsReply](koyeb/api/docs/ListAppEventsReply.md)
 - [ListAppsReply](koyeb/api/docs/ListAppsReply.md)
 - [ListArchivesReply](koyeb/api/docs/ListArchivesReply.md)
 - [ListCatalogInstancesReply](koyeb/api/docs/ListCatalogInstancesReply.md)
 - [ListCredentialsReply](koyeb/api/docs/ListCredentialsReply.md)
 - [ListDatacentersReply](koyeb/api/docs/ListDatacentersReply.md)
 - [ListDeploymentEventsReply](koyeb/api/docs/ListDeploymentEventsReply.md)
 - [ListDeploymentsReply](koyeb/api/docs/ListDeploymentsReply.md)
 - [ListDomainsReply](koyeb/api/docs/ListDomainsReply.md)
 - [ListEndpointsReply](koyeb/api/docs/ListEndpointsReply.md)
 - [ListInstanceEventsReply](koyeb/api/docs/ListInstanceEventsReply.md)
 - [ListInstanceSnapshotEventsReply](koyeb/api/docs/ListInstanceSnapshotEventsReply.md)
 - [ListInstanceSnapshotsReply](koyeb/api/docs/ListInstanceSnapshotsReply.md)
 - [ListInstancesReply](koyeb/api/docs/ListInstancesReply.md)
 - [ListModelsReply](koyeb/api/docs/ListModelsReply.md)
 - [ListOrganizationInvitationsReply](koyeb/api/docs/ListOrganizationInvitationsReply.md)
 - [ListOrganizationMembersReply](koyeb/api/docs/ListOrganizationMembersReply.md)
 - [ListPaymentMethodsReply](koyeb/api/docs/ListPaymentMethodsReply.md)
 - [ListPersistentVolumeEventsReply](koyeb/api/docs/ListPersistentVolumeEventsReply.md)
 - [ListPersistentVolumesReply](koyeb/api/docs/ListPersistentVolumesReply.md)
 - [ListPoolClaimReply](koyeb/api/docs/ListPoolClaimReply.md)
 - [ListProjectsReply](koyeb/api/docs/ListProjectsReply.md)
 - [ListRegionalDeploymentEventsReply](koyeb/api/docs/ListRegionalDeploymentEventsReply.md)
 - [ListRegionalDeploymentsReply](koyeb/api/docs/ListRegionalDeploymentsReply.md)
 - [ListRegionsReply](koyeb/api/docs/ListRegionsReply.md)
 - [ListSecretsReply](koyeb/api/docs/ListSecretsReply.md)
 - [ListServiceEventsReply](koyeb/api/docs/ListServiceEventsReply.md)
 - [ListServicePoolsReply](koyeb/api/docs/ListServicePoolsReply.md)
 - [ListServicesReply](koyeb/api/docs/ListServicesReply.md)
 - [ListSnapshotsReply](koyeb/api/docs/ListSnapshotsReply.md)
 - [ListUsageReply](koyeb/api/docs/ListUsageReply.md)
 - [ListUserOrganizationInvitationsReply](koyeb/api/docs/ListUserOrganizationInvitationsReply.md)
 - [ListUserOrganizationsReply](koyeb/api/docs/ListUserOrganizationsReply.md)
 - [LogEntry](koyeb/api/docs/LogEntry.md)
 - [LoginMethodReply](koyeb/api/docs/LoginMethodReply.md)
 - [LoginMethodReplyMethod](koyeb/api/docs/LoginMethodReplyMethod.md)
 - [LoginReply](koyeb/api/docs/LoginReply.md)
 - [LoginRequest](koyeb/api/docs/LoginRequest.md)
 - [ManageReply](koyeb/api/docs/ManageReply.md)
 - [ManualServiceScaling](koyeb/api/docs/ManualServiceScaling.md)
 - [MembersSummary](koyeb/api/docs/MembersSummary.md)
 - [Mesh](koyeb/api/docs/Mesh.md)
 - [MeshScope](koyeb/api/docs/MeshScope.md)
 - [MetricName](koyeb/api/docs/MetricName.md)
 - [ModelCatalogFlavor](koyeb/api/docs/ModelCatalogFlavor.md)
 - [ModelCatalogModel](koyeb/api/docs/ModelCatalogModel.md)
 - [ModelSource](koyeb/api/docs/ModelSource.md)
 - [NeonPostgresDatabase](koyeb/api/docs/NeonPostgresDatabase.md)
 - [NeonPostgresDatabaseDeploymentMetadata](koyeb/api/docs/NeonPostgresDatabaseDeploymentMetadata.md)
 - [NeonPostgresDatabaseNeonDatabase](koyeb/api/docs/NeonPostgresDatabaseNeonDatabase.md)
 - [NeonPostgresDatabaseNeonRole](koyeb/api/docs/NeonPostgresDatabaseNeonRole.md)
 - [NeonPostgresSummary](koyeb/api/docs/NeonPostgresSummary.md)
 - [NetworkPolicy](koyeb/api/docs/NetworkPolicy.md)
 - [NetworkPolicyDestination](koyeb/api/docs/NetworkPolicyDestination.md)
 - [NextInvoiceReply](koyeb/api/docs/NextInvoiceReply.md)
 - [NextInvoiceReplyDiscount](koyeb/api/docs/NextInvoiceReplyDiscount.md)
 - [NextInvoiceReplyDiscountType](koyeb/api/docs/NextInvoiceReplyDiscountType.md)
 - [NextInvoiceReplyLine](koyeb/api/docs/NextInvoiceReplyLine.md)
 - [NextInvoiceReplyLinePeriod](koyeb/api/docs/NextInvoiceReplyLinePeriod.md)
 - [NextInvoiceReplyLinePrice](koyeb/api/docs/NextInvoiceReplyLinePrice.md)
 - [Notification](koyeb/api/docs/Notification.md)
 - [NotificationList](koyeb/api/docs/NotificationList.md)
 - [OAuthCallbackReply](koyeb/api/docs/OAuthCallbackReply.md)
 - [OAuthCallbackRequest](koyeb/api/docs/OAuthCallbackRequest.md)
 - [OAuthProvider](koyeb/api/docs/OAuthProvider.md)
 - [Object](koyeb/api/docs/Object.md)
 - [Organization](koyeb/api/docs/Organization.md)
 - [OrganizationDeactivationReason](koyeb/api/docs/OrganizationDeactivationReason.md)
 - [OrganizationDetailedStatus](koyeb/api/docs/OrganizationDetailedStatus.md)
 - [OrganizationInvitation](koyeb/api/docs/OrganizationInvitation.md)
 - [OrganizationInvitationStatus](koyeb/api/docs/OrganizationInvitationStatus.md)
 - [OrganizationMember](koyeb/api/docs/OrganizationMember.md)
 - [OrganizationMemberStatus](koyeb/api/docs/OrganizationMemberStatus.md)
 - [OrganizationStatus](koyeb/api/docs/OrganizationStatus.md)
 - [OrganizationSummary](koyeb/api/docs/OrganizationSummary.md)
 - [PaymentMethod](koyeb/api/docs/PaymentMethod.md)
 - [PaymentMethodStatus](koyeb/api/docs/PaymentMethodStatus.md)
 - [PeriodUsage](koyeb/api/docs/PeriodUsage.md)
 - [PersistentVolume](koyeb/api/docs/PersistentVolume.md)
 - [PersistentVolumeBackingStore](koyeb/api/docs/PersistentVolumeBackingStore.md)
 - [PersistentVolumeEvent](koyeb/api/docs/PersistentVolumeEvent.md)
 - [PersistentVolumeQuotas](koyeb/api/docs/PersistentVolumeQuotas.md)
 - [PersistentVolumeRegionUsage](koyeb/api/docs/PersistentVolumeRegionUsage.md)
 - [PersistentVolumeStatus](koyeb/api/docs/PersistentVolumeStatus.md)
 - [Plan](koyeb/api/docs/Plan.md)
 - [PoolClaim](koyeb/api/docs/PoolClaim.md)
 - [PoolClaimReply](koyeb/api/docs/PoolClaimReply.md)
 - [PoolClaimRequest](koyeb/api/docs/PoolClaimRequest.md)
 - [PoolClaimStatus](koyeb/api/docs/PoolClaimStatus.md)
 - [Port](koyeb/api/docs/Port.md)
 - [PrivateRegistryConfiguration](koyeb/api/docs/PrivateRegistryConfiguration.md)
 - [Project](koyeb/api/docs/Project.md)
 - [ProxyPortProtocol](koyeb/api/docs/ProxyPortProtocol.md)
 - [PublicOrganization](koyeb/api/docs/PublicOrganization.md)
 - [PublicUser](koyeb/api/docs/PublicUser.md)
 - [QueryLogsReply](koyeb/api/docs/QueryLogsReply.md)
 - [QueryLogsReplyPagination](koyeb/api/docs/QueryLogsReplyPagination.md)
 - [QueryServicesViewFilters](koyeb/api/docs/QueryServicesViewFilters.md)
 - [QueryServicesViewReply](koyeb/api/docs/QueryServicesViewReply.md)
 - [QueryServicesViewSort](koyeb/api/docs/QueryServicesViewSort.md)
 - [QueryServicesViewSortDirection](koyeb/api/docs/QueryServicesViewSortDirection.md)
 - [QueryServicesViewSortField](koyeb/api/docs/QueryServicesViewSortField.md)
 - [QuotaUsage](koyeb/api/docs/QuotaUsage.md)
 - [Quotas](koyeb/api/docs/Quotas.md)
 - [ReactivateOrganizationReply](koyeb/api/docs/ReactivateOrganizationReply.md)
 - [RedeemCouponRequest](koyeb/api/docs/RedeemCouponRequest.md)
 - [RedeployReply](koyeb/api/docs/RedeployReply.md)
 - [RedeployRequestInfo](koyeb/api/docs/RedeployRequestInfo.md)
 - [Region](koyeb/api/docs/Region.md)
 - [RegionAvailability](koyeb/api/docs/RegionAvailability.md)
 - [RegionListItem](koyeb/api/docs/RegionListItem.md)
 - [RegionUsage](koyeb/api/docs/RegionUsage.md)
 - [RegionalDeployment](koyeb/api/docs/RegionalDeployment.md)
 - [RegionalDeploymentDefinition](koyeb/api/docs/RegionalDeploymentDefinition.md)
 - [RegionalDeploymentDefinitionType](koyeb/api/docs/RegionalDeploymentDefinitionType.md)
 - [RegionalDeploymentEvent](koyeb/api/docs/RegionalDeploymentEvent.md)
 - [RegionalDeploymentListItem](koyeb/api/docs/RegionalDeploymentListItem.md)
 - [RegionalDeploymentMesh](koyeb/api/docs/RegionalDeploymentMesh.md)
 - [RegionalDeploymentMetadata](koyeb/api/docs/RegionalDeploymentMetadata.md)
 - [RegionalDeploymentRole](koyeb/api/docs/RegionalDeploymentRole.md)
 - [RegionalDeploymentStatus](koyeb/api/docs/RegionalDeploymentStatus.md)
 - [RegionalDeploymentVolume](koyeb/api/docs/RegionalDeploymentVolume.md)
 - [RemoveOrganizationMemberReply](koyeb/api/docs/RemoveOrganizationMemberReply.md)
 - [ResendOrganizationInvitationReply](koyeb/api/docs/ResendOrganizationInvitationReply.md)
 - [ResetPasswordRequest](koyeb/api/docs/ResetPasswordRequest.md)
 - [RevealSecretReply](koyeb/api/docs/RevealSecretReply.md)
 - [ReviewOrganizationCapacityReply](koyeb/api/docs/ReviewOrganizationCapacityReply.md)
 - [ReviewOrganizationCapacityRequest](koyeb/api/docs/ReviewOrganizationCapacityRequest.md)
 - [Route](koyeb/api/docs/Route.md)
 - [Sample](koyeb/api/docs/Sample.md)
 - [SandboxMetadata](koyeb/api/docs/SandboxMetadata.md)
 - [ScaleToZeroQuotas](koyeb/api/docs/ScaleToZeroQuotas.md)
 - [Scaling](koyeb/api/docs/Scaling.md)
 - [Secret](koyeb/api/docs/Secret.md)
 - [SecretType](koyeb/api/docs/SecretType.md)
 - [SecretsSummary](koyeb/api/docs/SecretsSummary.md)
 - [SecurityPolicies](koyeb/api/docs/SecurityPolicies.md)
 - [Service](koyeb/api/docs/Service.md)
 - [ServiceEvent](koyeb/api/docs/ServiceEvent.md)
 - [ServiceLifeCycle](koyeb/api/docs/ServiceLifeCycle.md)
 - [ServiceListItem](koyeb/api/docs/ServiceListItem.md)
 - [ServicePool](koyeb/api/docs/ServicePool.md)
 - [ServicePoolStatus](koyeb/api/docs/ServicePoolStatus.md)
 - [ServiceState](koyeb/api/docs/ServiceState.md)
 - [ServiceStatus](koyeb/api/docs/ServiceStatus.md)
 - [ServiceSummary](koyeb/api/docs/ServiceSummary.md)
 - [ServiceType](koyeb/api/docs/ServiceType.md)
 - [ServiceUsage](koyeb/api/docs/ServiceUsage.md)
 - [ServiceViewActiveDeployment](koyeb/api/docs/ServiceViewActiveDeployment.md)
 - [ServiceViewActiveDeploymentState](koyeb/api/docs/ServiceViewActiveDeploymentState.md)
 - [ServiceViewApp](koyeb/api/docs/ServiceViewApp.md)
 - [ServiceViewFacet](koyeb/api/docs/ServiceViewFacet.md)
 - [ServiceViewFacetKind](koyeb/api/docs/ServiceViewFacetKind.md)
 - [ServiceViewFacetValue](koyeb/api/docs/ServiceViewFacetValue.md)
 - [ServiceViewGroup](koyeb/api/docs/ServiceViewGroup.md)
 - [ServiceViewGroupBy](koyeb/api/docs/ServiceViewGroupBy.md)
 - [ServiceViewLatestDeployment](koyeb/api/docs/ServiceViewLatestDeployment.md)
 - [ServiceViewLatestDeploymentState](koyeb/api/docs/ServiceViewLatestDeploymentState.md)
 - [ServiceViewRow](koyeb/api/docs/ServiceViewRow.md)
 - [ServiceViewSource](koyeb/api/docs/ServiceViewSource.md)
 - [ServiceViewSourceType](koyeb/api/docs/ServiceViewSourceType.md)
 - [Snapshot](koyeb/api/docs/Snapshot.md)
 - [SnapshotStatus](koyeb/api/docs/SnapshotStatus.md)
 - [SnapshotType](koyeb/api/docs/SnapshotType.md)
 - [StreamResultOfExecCommandReply](koyeb/api/docs/StreamResultOfExecCommandReply.md)
 - [StreamResultOfLogEntry](koyeb/api/docs/StreamResultOfLogEntry.md)
 - [Subscription](koyeb/api/docs/Subscription.md)
 - [SubscriptionPaymentFailure](koyeb/api/docs/SubscriptionPaymentFailure.md)
 - [SubscriptionPaymentFailureStripeSDK](koyeb/api/docs/SubscriptionPaymentFailureStripeSDK.md)
 - [SubscriptionStatus](koyeb/api/docs/SubscriptionStatus.md)
 - [TCPHealthCheck](koyeb/api/docs/TCPHealthCheck.md)
 - [Token](koyeb/api/docs/Token.md)
 - [TriggerDeploymentMetadata](koyeb/api/docs/TriggerDeploymentMetadata.md)
 - [TriggerDeploymentMetadataActorType](koyeb/api/docs/TriggerDeploymentMetadataActorType.md)
 - [TriggerDeploymentMetadataTriggerType](koyeb/api/docs/TriggerDeploymentMetadataTriggerType.md)
 - [TriggerGitDeploymentMetadata](koyeb/api/docs/TriggerGitDeploymentMetadata.md)
 - [TriggerGitDeploymentMetadataProvider](koyeb/api/docs/TriggerGitDeploymentMetadataProvider.md)
 - [UpdateApp](koyeb/api/docs/UpdateApp.md)
 - [UpdateAppReply](koyeb/api/docs/UpdateAppReply.md)
 - [UpdateBudgetReply](koyeb/api/docs/UpdateBudgetReply.md)
 - [UpdateBudgetRequest](koyeb/api/docs/UpdateBudgetRequest.md)
 - [UpdateCredentialReply](koyeb/api/docs/UpdateCredentialReply.md)
 - [UpdateDomain](koyeb/api/docs/UpdateDomain.md)
 - [UpdateDomainReply](koyeb/api/docs/UpdateDomainReply.md)
 - [UpdateOrganizationDefaultProjectReply](koyeb/api/docs/UpdateOrganizationDefaultProjectReply.md)
 - [UpdateOrganizationDefaultProjectRequest](koyeb/api/docs/UpdateOrganizationDefaultProjectRequest.md)
 - [UpdateOrganizationNameReply](koyeb/api/docs/UpdateOrganizationNameReply.md)
 - [UpdateOrganizationNameRequest](koyeb/api/docs/UpdateOrganizationNameRequest.md)
 - [UpdateOrganizationPlanReply](koyeb/api/docs/UpdateOrganizationPlanReply.md)
 - [UpdateOrganizationPlanRequest](koyeb/api/docs/UpdateOrganizationPlanRequest.md)
 - [UpdateOrganizationReply](koyeb/api/docs/UpdateOrganizationReply.md)
 - [UpdatePasswordRequest](koyeb/api/docs/UpdatePasswordRequest.md)
 - [UpdatePersistentVolumeReply](koyeb/api/docs/UpdatePersistentVolumeReply.md)
 - [UpdatePersistentVolumeRequest](koyeb/api/docs/UpdatePersistentVolumeRequest.md)
 - [UpdateProjectReply](koyeb/api/docs/UpdateProjectReply.md)
 - [UpdateSecretReply](koyeb/api/docs/UpdateSecretReply.md)
 - [UpdateService](koyeb/api/docs/UpdateService.md)
 - [UpdateServicePool](koyeb/api/docs/UpdateServicePool.md)
 - [UpdateServicePoolReply](koyeb/api/docs/UpdateServicePoolReply.md)
 - [UpdateServiceReply](koyeb/api/docs/UpdateServiceReply.md)
 - [UpdateServiceScalingRequest](koyeb/api/docs/UpdateServiceScalingRequest.md)
 - [UpdateSnapshotReply](koyeb/api/docs/UpdateSnapshotReply.md)
 - [UpdateSnapshotRequest](koyeb/api/docs/UpdateSnapshotRequest.md)
 - [UpdateUserRequestUserUpdateBody](koyeb/api/docs/UpdateUserRequestUserUpdateBody.md)
 - [UpdateUserSettingsReply](koyeb/api/docs/UpdateUserSettingsReply.md)
 - [UpdateUserSettingsRequest](koyeb/api/docs/UpdateUserSettingsRequest.md)
 - [UpsertSignupQualificationReply](koyeb/api/docs/UpsertSignupQualificationReply.md)
 - [UpsertSignupQualificationRequest](koyeb/api/docs/UpsertSignupQualificationRequest.md)
 - [Usage](koyeb/api/docs/Usage.md)
 - [UsageDetails](koyeb/api/docs/UsageDetails.md)
 - [User](koyeb/api/docs/User.md)
 - [UserFlags](koyeb/api/docs/UserFlags.md)
 - [UserReply](koyeb/api/docs/UserReply.md)
 - [UserRoleRole](koyeb/api/docs/UserRoleRole.md)
 - [UserSettings](koyeb/api/docs/UserSettings.md)
 - [VerifyDockerImageReply](koyeb/api/docs/VerifyDockerImageReply.md)
 - [VerifyDockerImageReplyErrCode](koyeb/api/docs/VerifyDockerImageReplyErrCode.md)


<a id="documentation-for-authorization"></a>
## Documentation For Authorization


Authentication schemes defined for the API:
<a id="Bearer"></a>
### Bearer

- **Type**: API key
- **API key parameter name**: Authorization
- **Location**: HTTP header


## Author




## Request headers

Header names are compared case-insensitively in all Python client libraries.
Request headers are copied; supplying `_headers` does not change the caller's dict
or the client's shared defaults. The public `_headers` argument retains its dict
validation and existing value serialization. Pydantic can coerce mappings such as HTTPX `Headers` to a dict,
combining repeated fields into a single value; `_headers` does not provide a
repeated-field or list-of-pairs API.

Precedence, from lowest to highest:

1. `_headers` (within one dict, the last inserted case variant wins).
2. Explicit OpenAPI header parameters and generated `Content-Type` (or `_content_type`).
   Generated `Accept` is added only when neither `_headers` nor explicit header
   parameters contain an `Accept` case variant.
3. `ApiClient.default_headers` (including headers set with `set_default_header`).
4. The client's `cookie` setting, for `Cookie`.
5. Authentication headers. A non-empty `_request_auth` replaces configured
   authentication for that call; `{}` retains configured authentication. Cookie
   authentication appends to the selected `Cookie` value.

This retains the existing precedence for identically spelled names and extends it
to case variants. To override a generated content type, use `_content_type`;
client defaults still take precedence over it. The winning header's spelling and
value are retained for replacements. Cookie authentication uses the canonical
`Cookie` spelling and appends its value. Values containing legitimate
comma-separated lists are not split or deduplicated. This does not remove
duplicate values inside a header or change the handling of repeated fields
supplied directly to the transport.

