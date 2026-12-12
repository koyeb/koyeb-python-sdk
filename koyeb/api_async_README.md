# koyeb.api-async
Welcome to the Koyeb API documentation.  The Koyeb API allows you to interact with the Koyeb platform in a simple, programmatic way using conventional HTTP requests. The API has predictable resource-oriented URLs, allowing you to request, retrieve and execute actions on resources efficiently.  The API returns JSON-encoded responses and uses standard HTTP response codes, and verbs.  All of the functionality available in the Koyeb Control Panel is also available via the API, allowing you to automate repetitive and complex actions as required.  All production API requests are made to:  - https://app.koyeb.com/<version>  All data is sent and received as JSON.  ## Constructing Requests  Requests are made of three components:  - Base URL: `https://app.koyeb.com` - API Version: `v1` - Resource path: `apps`  To construct a proper request, you need to format the URL as follows:  `https://app.koyeb.com/{version}/{resource}`  Example: `https://app.koyeb.com/v1/apps`  The following code is an example request to retrieve the list of Apps.  ``` $ curl -H 'Authorization: Bearer 1111-1111-1111-1111-1111' https://app.koyeb.com/v1/apps {   \"apps\": [     {       \"id\": \"e267e09d-a2ef-4672-95c7-bf88d787a274\",       \"name\": \"demo\",       \"organization_id\": \"c402bcad-d06d-4fd6-8af2-08b790c0e249\",       \"updated_at\": \"2021-04-26T08:28:59.221274Z\",       \"created_at\": \"2021-04-26T08:28:59.221274Z\",       \"domains\": [         {           \"name\": \"demo-koyeb.koyeb.app\",           \"deployment_group\": \"prod\"         }       ]     },     {       \"id\": \"e38caea5-5acb-4fec-aa65-81749546b470\",       \"name\": \"www\",       \"organization_id\": \"c402bcad-d06d-4fd6-8af2-08b790c0e249\",       \"updated_at\": \"2021-05-04T08:56:40.557792Z\",       \"created_at\": \"2021-05-04T08:56:40.557792Z\",       \"domains\": [         {           \"name\": \"www-koyeb.koyeb.app\",           \"deployment_group\": \"prod\"         }       ]     }   ],   \"limit\": 20,   \"offset\": 0,   \"count\": 2 } ```  # Authentication  The Koyeb API uses API keys to authenticate requests. You can view and manage your API keys in the Koyeb Control Panel.  Your API keys carry many privileges. Take care to keep them secure! Do not share your secret API keys in publicly accessible areas such as GitHub, Slack, client-side code, and so forth.  To make an authenticated request, include a bearer-type Authorization header containing your API key, prefixed with `Bearer `:  ``` Authorization: Bearer <your-api-key> ```  All API requests must be made over HTTPS. Calls made over plain HTTP will fail. API requests without authentication will also fail.  # Errors  We use conventional HTTP response codes to indicate the success or failure of an API request.  In general, codes in the 2xx range indicate success, codes in the 4xx range indicate an error that resulted from the provided information (e.g., a required parameter is missing, resource not found), and codes in the 5xx range indicate an error with our servers.  ## HTTP Status Code Summary  - `200 OK` - Everything worked as expected. - `400 Bad Request` - Often missing a required parameter. - `401 Unauthorized` - No valid API key provided. - `402 Request Failed` - Parameters were valid, but the request failed. - `403 Forbidden` - Insufficient privileges to access the requested resource. - `404 Not Found` - The requested item doesn't exist. - `50x` Server errors - Something went wrong on the API domain's end.  Input and output data must be valid JSON with the appropriate Content-Type header set.  ## Attributes  - code:    - `invalid_argument`: Occur when your request has invalid parameters.   - `unknown_resource`: Occur when the resource doesn't exist.   - `authentication_error`: Arise when there is a problem with authentication.   - `rate_limit_error`: Too many requests hit the API too quickly.   - `authorization_required`: You don't have sufficient right to access the resource.   - `api_error`: API errors use in case of a problem with api domain's servers (extremely uncommon).  - message:    - A human-readable error giving more details about the error  - status:    - The HTTP code returned by the server.  - fields (Optional):    - An array of parameters with a human-readable message giving more details about the error.  ## Errors responses example  Response 400 (application/json)  ``` {   \"status\": 400,   \"code\": \"invalid_argument\",   \"message\": \"Invalid argument\",   \"fields\": [     {       \"field\": \"definition.docker.image\",       \"description\": \"cannot be blank\"     }   ] } ```  Response 401 (application/json)  ``` {   \"status\": 401,   \"code\": \"authentication_error\",   \"message\": \"Request unauthenticated with bearer\" } ```  Response 403 (application/json)  ``` {   \"status\": 403,   \"code\": \"authentication_required\",   \"message\": \"You don't have the requested permission to access to resource.\" } ```   Response 404 (application/json)  ``` {   \"status\": 404,   \"code\": \"unknown_resource\",   \"message\": \"App not found\" } ```  # Pagination  All top-level API resources receive a paginated response. For instance, list Apps, list Services, and others share a standard structure, taking two parameters: limit and offset.  **Paginated request**  Requests against paginated endpoints accept two query string arguments:  * *limit*, a positive integer lower or equal to 100 to select the number of items to display. * *offset*, an integer to indicate the position to start at.  Paginated endpoints usually also accept filters to search and sort results. These filters are documented along with each endpoint documentation. 

The `koyeb.api_async` package is automatically generated by the [OpenAPI Generator](https://openapi-generator.tech) project:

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
* aiohttp >= 3.8.4
* aiohttp-retry >= 2.8.3 (only when retries are configured)
* pydantic >= 2.11
* typing-extensions >= 4.7.1

## Getting Started

In your own code, to use this library to connect and interact with koyeb.api-async,
you can run the following:

```python

import koyeb.api_async
from koyeb.api_async.rest import ApiException
from pprint import pprint

# Defining the host is optional and defaults to https://app.koyeb.com
# See configuration.py for a list of all supported configuration parameters.
configuration = koyeb.api_async.Configuration(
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
async with koyeb.api_async.ApiClient(configuration) as api_client:
    # Create an instance of the API class
    api_instance = koyeb.api_async.AppsApi(api_client)
    app = koyeb.api_async.CreateApp() # CreateApp | 

    try:
        # Create App
        api_response = await api_instance.create_app(app)
        print("The response of AppsApi->create_app:\n")
        pprint(api_response)
    except ApiException as e:
        print("Exception when calling AppsApi->create_app: %s\n" % e)

```

## Documentation for API Endpoints

All URIs are relative to *https://app.koyeb.com*

Class | Method | HTTP request | Description
------------ | ------------- | ------------- | -------------
*AppsApi* | [**create_app**](koyeb/api_async/docs/AppsApi.md#create_app) | **POST** /v1/apps | Create App
*AppsApi* | [**delete_app**](koyeb/api_async/docs/AppsApi.md#delete_app) | **DELETE** /v1/apps/{id} | Delete App
*AppsApi* | [**get_app**](koyeb/api_async/docs/AppsApi.md#get_app) | **GET** /v1/apps/{id} | Get App
*AppsApi* | [**list_app_events**](koyeb/api_async/docs/AppsApi.md#list_app_events) | **GET** /v1/app_events | List App events
*AppsApi* | [**list_apps**](koyeb/api_async/docs/AppsApi.md#list_apps) | **GET** /v1/apps | List App
*AppsApi* | [**pause_app**](koyeb/api_async/docs/AppsApi.md#pause_app) | **POST** /v1/apps/{id}/pause | Pause App
*AppsApi* | [**resume_app**](koyeb/api_async/docs/AppsApi.md#resume_app) | **POST** /v1/apps/{id}/resume | Resume App
*AppsApi* | [**update_app**](koyeb/api_async/docs/AppsApi.md#update_app) | **PUT** /v1/apps/{id} | Update App
*AppsApi* | [**update_app2**](koyeb/api_async/docs/AppsApi.md#update_app2) | **PATCH** /v1/apps/{id} | Update App
*ArchivesApi* | [**create_archive**](koyeb/api_async/docs/ArchivesApi.md#create_archive) | **POST** /v1/archives | Create Archive
*ArchivesApi* | [**delete_archive**](koyeb/api_async/docs/ArchivesApi.md#delete_archive) | **DELETE** /v1/archives/{id} | Delete Archive
*ArchivesApi* | [**get_archive**](koyeb/api_async/docs/ArchivesApi.md#get_archive) | **GET** /v1/archives/{id} | Get Archive
*ArchivesApi* | [**list_archives**](koyeb/api_async/docs/ArchivesApi.md#list_archives) | **GET** /v1/archives | List Archives
*CatalogDatacentersApi* | [**list_datacenters**](koyeb/api_async/docs/CatalogDatacentersApi.md#list_datacenters) | **GET** /v1/catalog/datacenters | List datacenters
*CatalogInstanceUsageApi* | [**list_usage**](koyeb/api_async/docs/CatalogInstanceUsageApi.md#list_usage) | **GET** /v1/catalog/usage | 
*CatalogInstancesApi* | [**get_catalog_instance**](koyeb/api_async/docs/CatalogInstancesApi.md#get_catalog_instance) | **GET** /v1/catalog/instances/{id} | Get Instance
*CatalogInstancesApi* | [**list_catalog_instances**](koyeb/api_async/docs/CatalogInstancesApi.md#list_catalog_instances) | **GET** /v1/catalog/instances | List Instances
*CatalogRegionsApi* | [**get_region**](koyeb/api_async/docs/CatalogRegionsApi.md#get_region) | **GET** /v1/catalog/regions/{id} | Get Region
*CatalogRegionsApi* | [**list_regions**](koyeb/api_async/docs/CatalogRegionsApi.md#list_regions) | **GET** /v1/catalog/regions | List Region
*ComposeApi* | [**compose**](koyeb/api_async/docs/ComposeApi.md#compose) | **POST** /v1/compose | Create resources from compose.
*CouponsApi* | [**check_coupon**](koyeb/api_async/docs/CouponsApi.md#check_coupon) | **GET** /v1/coupons/{code} | Check Coupon
*CouponsApi* | [**redeem_coupon**](koyeb/api_async/docs/CouponsApi.md#redeem_coupon) | **POST** /v1/coupons | Redeem Coupon
*CredentialsApi* | [**create_credential**](koyeb/api_async/docs/CredentialsApi.md#create_credential) | **POST** /v1/credentials | Create credential
*CredentialsApi* | [**delete_credential**](koyeb/api_async/docs/CredentialsApi.md#delete_credential) | **DELETE** /v1/credentials/{id} | Delete credential
*CredentialsApi* | [**get_credential**](koyeb/api_async/docs/CredentialsApi.md#get_credential) | **GET** /v1/credentials/{id} | Get credential
*CredentialsApi* | [**list_credentials**](koyeb/api_async/docs/CredentialsApi.md#list_credentials) | **GET** /v1/credentials | List credentials
*CredentialsApi* | [**update_credential**](koyeb/api_async/docs/CredentialsApi.md#update_credential) | **PUT** /v1/credentials/{id} | Update credential
*CredentialsApi* | [**update_credential2**](koyeb/api_async/docs/CredentialsApi.md#update_credential2) | **PATCH** /v1/credentials/{id} | Update credential
*DeploymentsApi* | [**cancel_deployment**](koyeb/api_async/docs/DeploymentsApi.md#cancel_deployment) | **POST** /v1/deployments/{id}/cancel | Cancel Deployment
*DeploymentsApi* | [**get_deployment**](koyeb/api_async/docs/DeploymentsApi.md#get_deployment) | **GET** /v1/deployments/{id} | Get Deployment
*DeploymentsApi* | [**get_deployment_scaling**](koyeb/api_async/docs/DeploymentsApi.md#get_deployment_scaling) | **GET** /v1/deployment/{id}/scaling | Get Deployment Scaling
*DeploymentsApi* | [**list_deployment_events**](koyeb/api_async/docs/DeploymentsApi.md#list_deployment_events) | **GET** /v1/deployment_events | List Deployment events
*DeploymentsApi* | [**list_deployments**](koyeb/api_async/docs/DeploymentsApi.md#list_deployments) | **GET** /v1/deployments | List Deployments
*DockerHelperApi* | [**verify_docker_image**](koyeb/api_async/docs/DockerHelperApi.md#verify_docker_image) | **GET** /v1/docker-helper/verify | Verify Docker Image
*DomainsApi* | [**create_domain**](koyeb/api_async/docs/DomainsApi.md#create_domain) | **POST** /v1/domains | Create Domain
*DomainsApi* | [**delete_domain**](koyeb/api_async/docs/DomainsApi.md#delete_domain) | **DELETE** /v1/domains/{id} | Delete Domain
*DomainsApi* | [**get_domain**](koyeb/api_async/docs/DomainsApi.md#get_domain) | **GET** /v1/domains/{id} | Get Domain
*DomainsApi* | [**list_domains**](koyeb/api_async/docs/DomainsApi.md#list_domains) | **GET** /v1/domains | List Domains
*DomainsApi* | [**refresh_domain_status**](koyeb/api_async/docs/DomainsApi.md#refresh_domain_status) | **POST** /v1/domains/{id}/refresh | Refresh Domain Status
*DomainsApi* | [**update_domain**](koyeb/api_async/docs/DomainsApi.md#update_domain) | **PATCH** /v1/domains/{id} | Update Domain
*EndpointsApi* | [**create_endpoint**](koyeb/api_async/docs/EndpointsApi.md#create_endpoint) | **POST** /v0/endpoints | Create an inference endpoint
*EndpointsApi* | [**delete_endpoint**](koyeb/api_async/docs/EndpointsApi.md#delete_endpoint) | **DELETE** /v0/endpoints/{id} | Delete an inference endpoint
*EndpointsApi* | [**get_endpoint**](koyeb/api_async/docs/EndpointsApi.md#get_endpoint) | **GET** /v0/endpoints/{id} | Get an inference endpoint
*EndpointsApi* | [**list_endpoints**](koyeb/api_async/docs/EndpointsApi.md#list_endpoints) | **GET** /v0/endpoints | List inference endpoints
*InstanceSnapshotsApi* | [**create_instance_snapshot**](koyeb/api_async/docs/InstanceSnapshotsApi.md#create_instance_snapshot) | **POST** /v1/instance_snapshots | 
*InstanceSnapshotsApi* | [**delete_instance_snapshot**](koyeb/api_async/docs/InstanceSnapshotsApi.md#delete_instance_snapshot) | **DELETE** /v1/instance_snapshots/{id} | 
*InstanceSnapshotsApi* | [**get_instance_snapshot**](koyeb/api_async/docs/InstanceSnapshotsApi.md#get_instance_snapshot) | **GET** /v1/instance_snapshots/{id} | 
*InstanceSnapshotsApi* | [**list_instance_snapshot_events**](koyeb/api_async/docs/InstanceSnapshotsApi.md#list_instance_snapshot_events) | **GET** /v1/instance_snapshot_events | 
*InstanceSnapshotsApi* | [**list_instance_snapshots**](koyeb/api_async/docs/InstanceSnapshotsApi.md#list_instance_snapshots) | **GET** /v1/instance_snapshots | 
*InstancesApi* | [**exec_command**](koyeb/api_async/docs/InstancesApi.md#exec_command) | **GET** /v1/streams/instances/exec | Exec Command
*InstancesApi* | [**get_instance**](koyeb/api_async/docs/InstancesApi.md#get_instance) | **GET** /v1/instances/{id} | Get Instance
*InstancesApi* | [**list_instance_events**](koyeb/api_async/docs/InstancesApi.md#list_instance_events) | **GET** /v1/instance_events | List Instance events
*InstancesApi* | [**list_instances**](koyeb/api_async/docs/InstancesApi.md#list_instances) | **GET** /v1/instances | List Instances
*IntercomApi* | [**get_intercom_profile**](koyeb/api_async/docs/IntercomApi.md#get_intercom_profile) | **GET** /v1/intercom/profile | Get intercom profile
*LogsApi* | [**query_logs**](koyeb/api_async/docs/LogsApi.md#query_logs) | **GET** /v1/streams/logs/query | Query logs
*LogsApi* | [**tail_logs**](koyeb/api_async/docs/LogsApi.md#tail_logs) | **GET** /v1/streams/logs/tail | Tails logs
*MetricsApi* | [**get_metrics**](koyeb/api_async/docs/MetricsApi.md#get_metrics) | **GET** /v1/streams/metrics | Get Metrics
*ModelCatalogApi* | [**get_model**](koyeb/api_async/docs/ModelCatalogApi.md#get_model) | **GET** /v0/model_catalog/models/{id} | Get a model of the catalog (preview)
*ModelCatalogApi* | [**list_models**](koyeb/api_async/docs/ModelCatalogApi.md#list_models) | **GET** /v0/model_catalog/models | List the models of the catalog (preview)
*OrganizationConfirmationsApi* | [**confirm_organization_action**](koyeb/api_async/docs/OrganizationConfirmationsApi.md#confirm_organization_action) | **POST** /v1/organization_confirmations/{id} | Confirm organization action
*OrganizationInvitationsApi* | [**create_organization_invitation**](koyeb/api_async/docs/OrganizationInvitationsApi.md#create_organization_invitation) | **POST** /v1/organization_invitations | Create Organization Invitation
*OrganizationInvitationsApi* | [**delete_organization_invitation**](koyeb/api_async/docs/OrganizationInvitationsApi.md#delete_organization_invitation) | **DELETE** /v1/organization_invitations/{id} | Delete Organization Invitation
*OrganizationInvitationsApi* | [**get_organization_invitation**](koyeb/api_async/docs/OrganizationInvitationsApi.md#get_organization_invitation) | **GET** /v1/organization_invitations/{id} | Get Organization Invitation
*OrganizationInvitationsApi* | [**list_organization_invitations**](koyeb/api_async/docs/OrganizationInvitationsApi.md#list_organization_invitations) | **GET** /v1/organization_invitations | List Organization Invitations
*OrganizationInvitationsApi* | [**resend_organization_invitation**](koyeb/api_async/docs/OrganizationInvitationsApi.md#resend_organization_invitation) | **POST** /v1/organization_invitations/{id}/resend | Resend Organization Invitation
*OrganizationMembersApi* | [**list_organization_members**](koyeb/api_async/docs/OrganizationMembersApi.md#list_organization_members) | **GET** /v1/organization_members | List organization members
*OrganizationMembersApi* | [**remove_organization_member**](koyeb/api_async/docs/OrganizationMembersApi.md#remove_organization_member) | **DELETE** /v1/organization_members/{id} | Remove an organization member
*OrganizationQuotasApi* | [**get_quotas**](koyeb/api_async/docs/OrganizationQuotasApi.md#get_quotas) | **GET** /v1/organizations/{organization_id}/quotas | 
*PaymentMethodsApi* | [**confirm_payment_authorization**](koyeb/api_async/docs/PaymentMethodsApi.md#confirm_payment_authorization) | **POST** /v1/payment_methods/{id}/confirm | Confirm payment authorization
*PaymentMethodsApi* | [**create_payment_authorization**](koyeb/api_async/docs/PaymentMethodsApi.md#create_payment_authorization) | **POST** /v1/payment_methods | Create payment authorization
*PaymentMethodsApi* | [**delete_payment_method**](koyeb/api_async/docs/PaymentMethodsApi.md#delete_payment_method) | **DELETE** /v1/payment_methods/{id} | Delete payment method
*PaymentMethodsApi* | [**get_payment_method**](koyeb/api_async/docs/PaymentMethodsApi.md#get_payment_method) | **GET** /v1/payment_methods/{id} | Get payment method
*PaymentMethodsApi* | [**list_payment_methods**](koyeb/api_async/docs/PaymentMethodsApi.md#list_payment_methods) | **GET** /v1/payment_methods | List payment methods
*PersistentVolumesApi* | [**create_persistent_volume**](koyeb/api_async/docs/PersistentVolumesApi.md#create_persistent_volume) | **POST** /v1/volumes | Create a PersistentVolume
*PersistentVolumesApi* | [**delete_persistent_volume**](koyeb/api_async/docs/PersistentVolumesApi.md#delete_persistent_volume) | **DELETE** /v1/volumes/{id} | Delete a PersistentVolume
*PersistentVolumesApi* | [**get_persistent_volume**](koyeb/api_async/docs/PersistentVolumesApi.md#get_persistent_volume) | **GET** /v1/volumes/{id} | Get a PersistentVolume
*PersistentVolumesApi* | [**list_persistent_volume_events**](koyeb/api_async/docs/PersistentVolumesApi.md#list_persistent_volume_events) | **GET** /v1/volume_events | List Persistent Volume events
*PersistentVolumesApi* | [**list_persistent_volumes**](koyeb/api_async/docs/PersistentVolumesApi.md#list_persistent_volumes) | **GET** /v1/volumes | List all PersistentVolumes
*PersistentVolumesApi* | [**update_persistent_volume**](koyeb/api_async/docs/PersistentVolumesApi.md#update_persistent_volume) | **POST** /v1/volumes/{id} | Update a PersistentVolume
*PoolClaimsApi* | [**claim**](koyeb/api_async/docs/PoolClaimsApi.md#claim) | **POST** /v1/claim | Claim a sandbox from a service pool
*PoolClaimsApi* | [**get_claim**](koyeb/api_async/docs/PoolClaimsApi.md#get_claim) | **GET** /v1/claims/{claim_id} | Get a claim
*PoolClaimsApi* | [**list_claim**](koyeb/api_async/docs/PoolClaimsApi.md#list_claim) | **GET** /v1/service_pools/{pool_id}/claims | List claims of a service pool
*ProfileApi* | [**accept_organization_invitation**](koyeb/api_async/docs/ProfileApi.md#accept_organization_invitation) | **POST** /v1/account/organization_invitations/{id}/accept | Accept Organization Invitation DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**clear_idenfy_verification_result**](koyeb/api_async/docs/ProfileApi.md#clear_idenfy_verification_result) | **POST** /v1/account/idenfy | ClearIdenfyVerificationResult marks the current result for idenfy as superseded
*ProfileApi* | [**decline_organization_invitation**](koyeb/api_async/docs/ProfileApi.md#decline_organization_invitation) | **POST** /v1/account/organization_invitations/{id}/decline | Decline Organization Invitation DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**get_current_organization**](koyeb/api_async/docs/ProfileApi.md#get_current_organization) | **GET** /v1/account/organization | Get Current Organization
*ProfileApi* | [**get_current_user**](koyeb/api_async/docs/ProfileApi.md#get_current_user) | **GET** /v1/account/profile | Get Current User
*ProfileApi* | [**get_idenfy_token**](koyeb/api_async/docs/ProfileApi.md#get_idenfy_token) | **GET** /v1/account/idenfy | Begin a session with iDenfy, emit an authToken
*ProfileApi* | [**get_o_auth_options**](koyeb/api_async/docs/ProfileApi.md#get_o_auth_options) | **GET** /v1/account/oauth | Get OAuth Providers
*ProfileApi* | [**get_user_organization_invitation**](koyeb/api_async/docs/ProfileApi.md#get_user_organization_invitation) | **GET** /v1/account/organization_invitations/{id} | Get User Organization Invitation DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**get_user_settings**](koyeb/api_async/docs/ProfileApi.md#get_user_settings) | **GET** /v1/account/settings | 
*ProfileApi* | [**list_user_organization_invitations**](koyeb/api_async/docs/ProfileApi.md#list_user_organization_invitations) | **GET** /v1/account/organization_invitations | List User Organization Invitations DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**list_user_organizations**](koyeb/api_async/docs/ProfileApi.md#list_user_organizations) | **GET** /v1/account/organizations | List User Organizations
*ProfileApi* | [**login_method**](koyeb/api_async/docs/ProfileApi.md#login_method) | **GET** /v1/account/login_method | Get the login method for an email address DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**o_auth_callback**](koyeb/api_async/docs/ProfileApi.md#o_auth_callback) | **POST** /v1/account/oauth | Authenticate using OAuth
*ProfileApi* | [**resend_email_validation**](koyeb/api_async/docs/ProfileApi.md#resend_email_validation) | **POST** /v1/account/resend_validation | Resend Email Verification DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**reset_password**](koyeb/api_async/docs/ProfileApi.md#reset_password) | **POST** /v1/account/reset_password | Reset Password DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**signup**](koyeb/api_async/docs/ProfileApi.md#signup) | **POST** /v1/account/signup | Signup DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**update_password**](koyeb/api_async/docs/ProfileApi.md#update_password) | **POST** /v1/account/update_password | Update Password DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProfileApi* | [**update_user**](koyeb/api_async/docs/ProfileApi.md#update_user) | **PUT** /v1/account/profile | Update User
*ProfileApi* | [**update_user2**](koyeb/api_async/docs/ProfileApi.md#update_user2) | **PATCH** /v1/account/profile | Update User
*ProfileApi* | [**update_user_settings**](koyeb/api_async/docs/ProfileApi.md#update_user_settings) | **PATCH** /v1/account/settings | 
*ProfileApi* | [**update_user_v2**](koyeb/api_async/docs/ProfileApi.md#update_user_v2) | **PUT** /v2/account/profile | Update User V2
*ProfileApi* | [**update_user_v22**](koyeb/api_async/docs/ProfileApi.md#update_user_v22) | **PATCH** /v2/account/profile | Update User V2
*ProfileApi* | [**validate**](koyeb/api_async/docs/ProfileApi.md#validate) | **POST** /v1/account/validate/{id} | Validate DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*ProjectsApi* | [**create_project**](koyeb/api_async/docs/ProjectsApi.md#create_project) | **POST** /v1/projects | Create project
*ProjectsApi* | [**delete_project**](koyeb/api_async/docs/ProjectsApi.md#delete_project) | **DELETE** /v1/projects/{id} | Delete project
*ProjectsApi* | [**get_project**](koyeb/api_async/docs/ProjectsApi.md#get_project) | **GET** /v1/projects/{id} | Get project
*ProjectsApi* | [**list_projects**](koyeb/api_async/docs/ProjectsApi.md#list_projects) | **GET** /v1/projects | List projects
*ProjectsApi* | [**update_project**](koyeb/api_async/docs/ProjectsApi.md#update_project) | **PUT** /v1/projects/{id} | Update project
*ProjectsApi* | [**update_project2**](koyeb/api_async/docs/ProjectsApi.md#update_project2) | **PATCH** /v1/projects/{id} | Update project
*ProvisioningApi* | [**create_stage_attempt**](koyeb/api_async/docs/ProvisioningApi.md#create_stage_attempt) | **POST** /v1/provisioning/{deployment_id}/status/{stage}/{attempt} | Create an attempt for a stage
*ProvisioningApi* | [**declare_stage_progress**](koyeb/api_async/docs/ProvisioningApi.md#declare_stage_progress) | **PATCH** /v1/provisioning/{deployment_id}/status/{stage}/{attempt} | Declare stage progress
*ProvisioningApi* | [**declare_step_progress**](koyeb/api_async/docs/ProvisioningApi.md#declare_step_progress) | **PATCH** /v1/provisioning/{deployment_id}/status/{stage}/{attempt}/{step} | Declare step progress
*QuotasApi* | [**get_organization_quotas_usage**](koyeb/api_async/docs/QuotasApi.md#get_organization_quotas_usage) | **GET** /v1/quotas/organizations/{organization_id}/usage | Return the organization&#39;s current quota usage alongside the plan&#39;s limits. Response is cached in Redis for 60s. Accept text/plain (or ?format&#x3D;prometheus) to receive the response rendered as Prometheus text exposition format (\&quot;koyeb_quota_&lt;x&gt;\&quot; for usage, \&quot;koyeb_quota_&lt;x&gt;_limit\&quot; for the plan limit) suitable for scraping into an external Prometheus.
*QuotasApi* | [**get_organization_workspace_quotas**](koyeb/api_async/docs/QuotasApi.md#get_organization_workspace_quotas) | **GET** /v1/quotas/organizations/{organization_id}/{workspace_id}/quotas | 
*QuotasApi* | [**review_organization_capacity**](koyeb/api_async/docs/QuotasApi.md#review_organization_capacity) | **POST** /v1/quotas/capacity | DEPRECATED: Review Organization Capacity
*RegionalDeploymentsApi* | [**get_regional_deployment**](koyeb/api_async/docs/RegionalDeploymentsApi.md#get_regional_deployment) | **GET** /v1/regional_deployments/{id} | Get Regional Deployment
*RegionalDeploymentsApi* | [**list_regional_deployment_events**](koyeb/api_async/docs/RegionalDeploymentsApi.md#list_regional_deployment_events) | **GET** /v1/regional_deployment_events | List Regional Deployment events
*RegionalDeploymentsApi* | [**list_regional_deployments**](koyeb/api_async/docs/RegionalDeploymentsApi.md#list_regional_deployments) | **GET** /v1/regional_deployments | List Regional Deployments
*RepositoriesApi* | [**list_branches**](koyeb/api_async/docs/RepositoriesApi.md#list_branches) | **GET** /v1/git/branches | List Branches
*RepositoriesApi* | [**list_repositories**](koyeb/api_async/docs/RepositoriesApi.md#list_repositories) | **GET** /v1/git/repositories | List Repositories
*RepositoriesApi* | [**resync_organization**](koyeb/api_async/docs/RepositoriesApi.md#resync_organization) | **POST** /v1/git/sync/organization/{organization_id} | Resync Organization
*SearchApi* | [**search**](koyeb/api_async/docs/SearchApi.md#search) | **GET** /v1/search | Search
*SecretsApi* | [**create_secret**](koyeb/api_async/docs/SecretsApi.md#create_secret) | **POST** /v1/secrets | Create Secret
*SecretsApi* | [**delete_secret**](koyeb/api_async/docs/SecretsApi.md#delete_secret) | **DELETE** /v1/secrets/{id} | Delete Secret
*SecretsApi* | [**get_secret**](koyeb/api_async/docs/SecretsApi.md#get_secret) | **GET** /v1/secrets/{id} | Get Secret
*SecretsApi* | [**list_secrets**](koyeb/api_async/docs/SecretsApi.md#list_secrets) | **GET** /v1/secrets | List Secrets
*SecretsApi* | [**reveal_secret**](koyeb/api_async/docs/SecretsApi.md#reveal_secret) | **POST** /v1/secrets/{id}/reveal | Reveal Secret
*SecretsApi* | [**update_secret**](koyeb/api_async/docs/SecretsApi.md#update_secret) | **PUT** /v1/secrets/{id} | Update Secret
*SecretsApi* | [**update_secret2**](koyeb/api_async/docs/SecretsApi.md#update_secret2) | **PATCH** /v1/secrets/{id} | Update Secret
*ServicePoolsApi* | [**create_service_pool**](koyeb/api_async/docs/ServicePoolsApi.md#create_service_pool) | **POST** /v1/service_pools | Create a ServicePool
*ServicePoolsApi* | [**delete_service_pool**](koyeb/api_async/docs/ServicePoolsApi.md#delete_service_pool) | **DELETE** /v1/service_pools/{id} | Delete a ServicePool
*ServicePoolsApi* | [**get_service_pool**](koyeb/api_async/docs/ServicePoolsApi.md#get_service_pool) | **GET** /v1/service_pools/{id} | Get a ServicePool
*ServicePoolsApi* | [**list_service_pools**](koyeb/api_async/docs/ServicePoolsApi.md#list_service_pools) | **GET** /v1/service_pools | List ServicePools
*ServicePoolsApi* | [**update_service_pool**](koyeb/api_async/docs/ServicePoolsApi.md#update_service_pool) | **PUT** /v1/service_pools/{id} | 
*ServiceViewsApi* | [**query_services_view**](koyeb/api_async/docs/ServiceViewsApi.md#query_services_view) | **GET** /v1/views/services | Query the Services view
*ServicesApi* | [**autocomplete**](koyeb/api_async/docs/ServicesApi.md#autocomplete) | **POST** /v1/services-autocomplete | Autocomplete definition
*ServicesApi* | [**create_service**](koyeb/api_async/docs/ServicesApi.md#create_service) | **POST** /v1/services | Create Service
*ServicesApi* | [**delete_service**](koyeb/api_async/docs/ServicesApi.md#delete_service) | **DELETE** /v1/services/{id} | Delete Service
*ServicesApi* | [**delete_service_scaling**](koyeb/api_async/docs/ServicesApi.md#delete_service_scaling) | **DELETE** /v1/services/{id}/scale | Delete Service Scaling
*ServicesApi* | [**get_service**](koyeb/api_async/docs/ServicesApi.md#get_service) | **GET** /v1/services/{id} | Get Service
*ServicesApi* | [**get_service_scaling**](koyeb/api_async/docs/ServicesApi.md#get_service_scaling) | **GET** /v1/services/{id}/scale | Get Service Scaling
*ServicesApi* | [**list_service_events**](koyeb/api_async/docs/ServicesApi.md#list_service_events) | **GET** /v1/service_events | List Service events
*ServicesApi* | [**list_services**](koyeb/api_async/docs/ServicesApi.md#list_services) | **GET** /v1/services | List Services
*ServicesApi* | [**pause_service**](koyeb/api_async/docs/ServicesApi.md#pause_service) | **POST** /v1/services/{id}/pause | Pause Service
*ServicesApi* | [**re_deploy**](koyeb/api_async/docs/ServicesApi.md#re_deploy) | **POST** /v1/services/{id}/redeploy | ReDeploy Service
*ServicesApi* | [**resume_service**](koyeb/api_async/docs/ServicesApi.md#resume_service) | **POST** /v1/services/{id}/resume | Resume Service
*ServicesApi* | [**update_service**](koyeb/api_async/docs/ServicesApi.md#update_service) | **PUT** /v1/services/{id} | Update Service
*ServicesApi* | [**update_service2**](koyeb/api_async/docs/ServicesApi.md#update_service2) | **PATCH** /v1/services/{id} | Update Service
*ServicesApi* | [**update_service_scaling**](koyeb/api_async/docs/ServicesApi.md#update_service_scaling) | **PUT** /v1/services/{id}/scale | Update Service Scaling
*SessionsApi* | [**login**](koyeb/api_async/docs/SessionsApi.md#login) | **POST** /v1/account/login | Login user DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*SessionsApi* | [**logout**](koyeb/api_async/docs/SessionsApi.md#logout) | **DELETE** /v1/account/logout | Logout user DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*SessionsApi* | [**new_session**](koyeb/api_async/docs/SessionsApi.md#new_session) | **POST** /v1/account/session | New session
*SessionsApi* | [**refresh_token**](koyeb/api_async/docs/SessionsApi.md#refresh_token) | **PUT** /v1/account/refresh | Refresh token DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*SnapshotsApi* | [**create_snapshot**](koyeb/api_async/docs/SnapshotsApi.md#create_snapshot) | **POST** /v1/snapshots | Create a Snapshot
*SnapshotsApi* | [**delete_snapshot**](koyeb/api_async/docs/SnapshotsApi.md#delete_snapshot) | **DELETE** /v1/snapshots/{id} | Delete a Snapshot
*SnapshotsApi* | [**get_snapshot**](koyeb/api_async/docs/SnapshotsApi.md#get_snapshot) | **GET** /v1/snapshots/{id} | Get a Snapshot
*SnapshotsApi* | [**list_snapshots**](koyeb/api_async/docs/SnapshotsApi.md#list_snapshots) | **GET** /v1/snapshots | List all Snapshots
*SnapshotsApi* | [**update_snapshot**](koyeb/api_async/docs/SnapshotsApi.md#update_snapshot) | **POST** /v1/snapshots/{id} | Update a Snapshot
*SubscriptionsApi* | [**get_subscription**](koyeb/api_async/docs/SubscriptionsApi.md#get_subscription) | **GET** /v1/subscriptions/{id} | Get Subscription
*SummaryApi* | [**get_organization_summary**](koyeb/api_async/docs/SummaryApi.md#get_organization_summary) | **GET** /v1/organizations/{organization_id}/summary | Get organization usage summary
*UsagesApi* | [**get_organization_usage**](koyeb/api_async/docs/UsagesApi.md#get_organization_usage) | **GET** /v1/usages | Get organization usage
*UsagesApi* | [**get_organization_usage_details**](koyeb/api_async/docs/UsagesApi.md#get_organization_usage_details) | **GET** /v1/usages/details | Get organization usage details
*UsersApi* | [**delete_user**](koyeb/api_async/docs/UsersApi.md#delete_user) | **DELETE** /v1/users/{id} | Delete user
*UsersApi* | [**delete_user_v2**](koyeb/api_async/docs/UsersApi.md#delete_user_v2) | **DELETE** /v2/users/{id} | V2 Delete user
*ActivityApi* | [**get_account_activities**](koyeb/api_async/docs/ActivityApi.md#get_account_activities) | **GET** /v1/account/activities | 
*ActivityApi* | [**list_activities**](koyeb/api_async/docs/ActivityApi.md#list_activities) | **GET** /v1/activities | List Activities
*ActivityApi* | [**list_notifications**](koyeb/api_async/docs/ActivityApi.md#list_notifications) | **GET** /v1/notifications | List Notifications
*BillingApi* | [**has_unpaid_invoices**](koyeb/api_async/docs/BillingApi.md#has_unpaid_invoices) | **GET** /v1/billing/has_unpaid_invoices | Experimental: Has unpaid invoices
*BillingApi* | [**manage**](koyeb/api_async/docs/BillingApi.md#manage) | **GET** /v1/billing/manage | 
*BillingApi* | [**next_invoice**](koyeb/api_async/docs/BillingApi.md#next_invoice) | **GET** /v1/billing/next_invoice | Experimental: Fetch next invoice
*InviteApi* | [**create_invite**](koyeb/api_async/docs/InviteApi.md#create_invite) | **POST** /v1/account/invite | DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*OrganizationApi* | [**create_access_token**](koyeb/api_async/docs/OrganizationApi.md#create_access_token) | **POST** /v1/organizations/{id}/access_token | CreateAccessToken
*OrganizationApi* | [**create_budget**](koyeb/api_async/docs/OrganizationApi.md#create_budget) | **POST** /v1/organizations/{organization_id}/budget | Create Budget
*OrganizationApi* | [**create_organization**](koyeb/api_async/docs/OrganizationApi.md#create_organization) | **POST** /v1/organizations | Create Organization
*OrganizationApi* | [**deactivate_organization**](koyeb/api_async/docs/OrganizationApi.md#deactivate_organization) | **POST** /v1/organizations/{id}/deactivate | Deactivate an Organization
*OrganizationApi* | [**delete_budget**](koyeb/api_async/docs/OrganizationApi.md#delete_budget) | **DELETE** /v1/organizations/{organization_id}/budget | Delete Budget
*OrganizationApi* | [**delete_organization**](koyeb/api_async/docs/OrganizationApi.md#delete_organization) | **DELETE** /v1/organizations/{id} | Delete an Organization
*OrganizationApi* | [**get_budget**](koyeb/api_async/docs/OrganizationApi.md#get_budget) | **GET** /v1/organizations/{organization_id}/budget | Get Budget
*OrganizationApi* | [**get_github_installation**](koyeb/api_async/docs/OrganizationApi.md#get_github_installation) | **GET** /v1/github/installation | Fetch Github Installation configuration
*OrganizationApi* | [**get_organization**](koyeb/api_async/docs/OrganizationApi.md#get_organization) | **GET** /v1/organizations/{id} | Get Organization
*OrganizationApi* | [**github_installation**](koyeb/api_async/docs/OrganizationApi.md#github_installation) | **POST** /v1/github/installation | Start Github Installation
*OrganizationApi* | [**reactivate_organization**](koyeb/api_async/docs/OrganizationApi.md#reactivate_organization) | **POST** /v1/organizations/{id}/reactivate | Reactivate an Organization
*OrganizationApi* | [**switch_organization**](koyeb/api_async/docs/OrganizationApi.md#switch_organization) | **POST** /v1/organizations/{id}/switch | Switch Organization context DEPRECATED: this has been replaced by WorkOS and will be dropped soon.
*OrganizationApi* | [**unscope_organization_token**](koyeb/api_async/docs/OrganizationApi.md#unscope_organization_token) | **POST** /v1/unscope_organization_token | Unscope Organization Token
*OrganizationApi* | [**update_budget**](koyeb/api_async/docs/OrganizationApi.md#update_budget) | **PUT** /v1/organizations/{organization_id}/budget | Update Budget
*OrganizationApi* | [**update_organization**](koyeb/api_async/docs/OrganizationApi.md#update_organization) | **PUT** /v1/organizations/{id} | Update Organization
*OrganizationApi* | [**update_organization2**](koyeb/api_async/docs/OrganizationApi.md#update_organization2) | **PATCH** /v1/organizations/{id} | Update Organization
*OrganizationApi* | [**update_organization_default_project**](koyeb/api_async/docs/OrganizationApi.md#update_organization_default_project) | **PUT** /v1/organizations/{id}/default_project | Update Organization&#39;s default project
*OrganizationApi* | [**update_organization_name**](koyeb/api_async/docs/OrganizationApi.md#update_organization_name) | **PUT** /v1/organizations/{id}/name | Update Organization Name
*OrganizationApi* | [**update_organization_plan**](koyeb/api_async/docs/OrganizationApi.md#update_organization_plan) | **POST** /v1/organizations/{id}/plan | Update Organization plan
*OrganizationApi* | [**upsert_signup_qualification**](koyeb/api_async/docs/OrganizationApi.md#upsert_signup_qualification) | **POST** /v1/organizations/{id}/signup_qualification | Upsert Organization&#39;s signup qualification
*SsoApi* | [**canny_auth**](koyeb/api_async/docs/SsoApi.md#canny_auth) | **POST** /v1/sso/canny | 
*SsoApi* | [**discourse_auth**](koyeb/api_async/docs/SsoApi.md#discourse_auth) | **POST** /v1/sso/discourse | 


## Documentation For Models

 - [AcceptOrganizationInvitationReply](koyeb/api_async/docs/AcceptOrganizationInvitationReply.md)
 - [Action](koyeb/api_async/docs/Action.md)
 - [Activity](koyeb/api_async/docs/Activity.md)
 - [ActivityList](koyeb/api_async/docs/ActivityList.md)
 - [App](koyeb/api_async/docs/App.md)
 - [AppEvent](koyeb/api_async/docs/AppEvent.md)
 - [AppLifeCycle](koyeb/api_async/docs/AppLifeCycle.md)
 - [AppListItem](koyeb/api_async/docs/AppListItem.md)
 - [AppStatus](koyeb/api_async/docs/AppStatus.md)
 - [AppUsage](koyeb/api_async/docs/AppUsage.md)
 - [AppsSummary](koyeb/api_async/docs/AppsSummary.md)
 - [Archive](koyeb/api_async/docs/Archive.md)
 - [ArchiveDeploymentMetadata](koyeb/api_async/docs/ArchiveDeploymentMetadata.md)
 - [ArchiveSource](koyeb/api_async/docs/ArchiveSource.md)
 - [ArchiveStatus](koyeb/api_async/docs/ArchiveStatus.md)
 - [AutoRelease](koyeb/api_async/docs/AutoRelease.md)
 - [AutoReleaseGroup](koyeb/api_async/docs/AutoReleaseGroup.md)
 - [AutocompleteReply](koyeb/api_async/docs/AutocompleteReply.md)
 - [AutocompleteRequest](koyeb/api_async/docs/AutocompleteRequest.md)
 - [AvailabilityLevel](koyeb/api_async/docs/AvailabilityLevel.md)
 - [AzureContainerRegistryConfiguration](koyeb/api_async/docs/AzureContainerRegistryConfiguration.md)
 - [BasicAuthPolicy](koyeb/api_async/docs/BasicAuthPolicy.md)
 - [Budget](koyeb/api_async/docs/Budget.md)
 - [BuildpackBuilder](koyeb/api_async/docs/BuildpackBuilder.md)
 - [CannyAuthReply](koyeb/api_async/docs/CannyAuthReply.md)
 - [CatalogGPUDetails](koyeb/api_async/docs/CatalogGPUDetails.md)
 - [CatalogInstance](koyeb/api_async/docs/CatalogInstance.md)
 - [CatalogInstanceListItem](koyeb/api_async/docs/CatalogInstanceListItem.md)
 - [CatalogUsage](koyeb/api_async/docs/CatalogUsage.md)
 - [CheckCouponReply](koyeb/api_async/docs/CheckCouponReply.md)
 - [ClearIdenfyVerificationResultRequest](koyeb/api_async/docs/ClearIdenfyVerificationResultRequest.md)
 - [ComposeReply](koyeb/api_async/docs/ComposeReply.md)
 - [ConfigFile](koyeb/api_async/docs/ConfigFile.md)
 - [ConfirmPaymentAuthorizationReply](koyeb/api_async/docs/ConfirmPaymentAuthorizationReply.md)
 - [CreateAccessTokenReply](koyeb/api_async/docs/CreateAccessTokenReply.md)
 - [CreateAccessTokenRequest](koyeb/api_async/docs/CreateAccessTokenRequest.md)
 - [CreateAccountRequest](koyeb/api_async/docs/CreateAccountRequest.md)
 - [CreateApp](koyeb/api_async/docs/CreateApp.md)
 - [CreateAppReply](koyeb/api_async/docs/CreateAppReply.md)
 - [CreateArchive](koyeb/api_async/docs/CreateArchive.md)
 - [CreateArchiveReply](koyeb/api_async/docs/CreateArchiveReply.md)
 - [CreateBudgetReply](koyeb/api_async/docs/CreateBudgetReply.md)
 - [CreateCompose](koyeb/api_async/docs/CreateCompose.md)
 - [CreateCredential](koyeb/api_async/docs/CreateCredential.md)
 - [CreateCredentialReply](koyeb/api_async/docs/CreateCredentialReply.md)
 - [CreateDomain](koyeb/api_async/docs/CreateDomain.md)
 - [CreateDomainReply](koyeb/api_async/docs/CreateDomainReply.md)
 - [CreateEndpointReply](koyeb/api_async/docs/CreateEndpointReply.md)
 - [CreateEndpointRequest](koyeb/api_async/docs/CreateEndpointRequest.md)
 - [CreateInstanceSnapshotReply](koyeb/api_async/docs/CreateInstanceSnapshotReply.md)
 - [CreateInstanceSnapshotRequest](koyeb/api_async/docs/CreateInstanceSnapshotRequest.md)
 - [CreateOrganizationInvitationReply](koyeb/api_async/docs/CreateOrganizationInvitationReply.md)
 - [CreateOrganizationInvitationRequest](koyeb/api_async/docs/CreateOrganizationInvitationRequest.md)
 - [CreateOrganizationReply](koyeb/api_async/docs/CreateOrganizationReply.md)
 - [CreateOrganizationRequest](koyeb/api_async/docs/CreateOrganizationRequest.md)
 - [CreatePaymentAuthorizationReply](koyeb/api_async/docs/CreatePaymentAuthorizationReply.md)
 - [CreatePersistentVolumeReply](koyeb/api_async/docs/CreatePersistentVolumeReply.md)
 - [CreatePersistentVolumeRequest](koyeb/api_async/docs/CreatePersistentVolumeRequest.md)
 - [CreateProject](koyeb/api_async/docs/CreateProject.md)
 - [CreateProjectReply](koyeb/api_async/docs/CreateProjectReply.md)
 - [CreateSecret](koyeb/api_async/docs/CreateSecret.md)
 - [CreateSecretReply](koyeb/api_async/docs/CreateSecretReply.md)
 - [CreateService](koyeb/api_async/docs/CreateService.md)
 - [CreateServicePool](koyeb/api_async/docs/CreateServicePool.md)
 - [CreateServicePoolReply](koyeb/api_async/docs/CreateServicePoolReply.md)
 - [CreateServiceReply](koyeb/api_async/docs/CreateServiceReply.md)
 - [CreateSnapshotReply](koyeb/api_async/docs/CreateSnapshotReply.md)
 - [CreateSnapshotRequest](koyeb/api_async/docs/CreateSnapshotRequest.md)
 - [CreateStageAttemptRequest](koyeb/api_async/docs/CreateStageAttemptRequest.md)
 - [Credential](koyeb/api_async/docs/Credential.md)
 - [CredentialType](koyeb/api_async/docs/CredentialType.md)
 - [DatabaseDeploymentMetadata](koyeb/api_async/docs/DatabaseDeploymentMetadata.md)
 - [DatabaseRolePassword](koyeb/api_async/docs/DatabaseRolePassword.md)
 - [DatabaseSource](koyeb/api_async/docs/DatabaseSource.md)
 - [DatabaseUsage](koyeb/api_async/docs/DatabaseUsage.md)
 - [DatabaseUsageDetails](koyeb/api_async/docs/DatabaseUsageDetails.md)
 - [DatacenterListItem](koyeb/api_async/docs/DatacenterListItem.md)
 - [DeactivateOrganizationReply](koyeb/api_async/docs/DeactivateOrganizationReply.md)
 - [DeactivateOrganizationRequest](koyeb/api_async/docs/DeactivateOrganizationRequest.md)
 - [DeclareStageProgressRequest](koyeb/api_async/docs/DeclareStageProgressRequest.md)
 - [DeclareStepProgressRequest](koyeb/api_async/docs/DeclareStepProgressRequest.md)
 - [DeclineOrganizationInvitationReply](koyeb/api_async/docs/DeclineOrganizationInvitationReply.md)
 - [DeleteInstanceSnapshotReply](koyeb/api_async/docs/DeleteInstanceSnapshotReply.md)
 - [DeleteOrganizationReply](koyeb/api_async/docs/DeleteOrganizationReply.md)
 - [DeletePersistentVolumeReply](koyeb/api_async/docs/DeletePersistentVolumeReply.md)
 - [DeleteSnapshotReply](koyeb/api_async/docs/DeleteSnapshotReply.md)
 - [DeleteUserReply](koyeb/api_async/docs/DeleteUserReply.md)
 - [Deployment](koyeb/api_async/docs/Deployment.md)
 - [DeploymentDatabaseInfo](koyeb/api_async/docs/DeploymentDatabaseInfo.md)
 - [DeploymentDefinition](koyeb/api_async/docs/DeploymentDefinition.md)
 - [DeploymentDefinitionType](koyeb/api_async/docs/DeploymentDefinitionType.md)
 - [DeploymentEnv](koyeb/api_async/docs/DeploymentEnv.md)
 - [DeploymentEvent](koyeb/api_async/docs/DeploymentEvent.md)
 - [DeploymentHealthCheck](koyeb/api_async/docs/DeploymentHealthCheck.md)
 - [DeploymentImageVolume](koyeb/api_async/docs/DeploymentImageVolume.md)
 - [DeploymentInstanceType](koyeb/api_async/docs/DeploymentInstanceType.md)
 - [DeploymentListItem](koyeb/api_async/docs/DeploymentListItem.md)
 - [DeploymentMesh](koyeb/api_async/docs/DeploymentMesh.md)
 - [DeploymentMetadata](koyeb/api_async/docs/DeploymentMetadata.md)
 - [DeploymentNeonPostgresDatabaseInfo](koyeb/api_async/docs/DeploymentNeonPostgresDatabaseInfo.md)
 - [DeploymentNeonPostgresDatabaseInfoRole](koyeb/api_async/docs/DeploymentNeonPostgresDatabaseInfoRole.md)
 - [DeploymentPort](koyeb/api_async/docs/DeploymentPort.md)
 - [DeploymentProvisioningInfo](koyeb/api_async/docs/DeploymentProvisioningInfo.md)
 - [DeploymentProvisioningInfoStage](koyeb/api_async/docs/DeploymentProvisioningInfoStage.md)
 - [DeploymentProvisioningInfoStageBuildAttempt](koyeb/api_async/docs/DeploymentProvisioningInfoStageBuildAttempt.md)
 - [DeploymentProvisioningInfoStageBuildAttemptBuildStep](koyeb/api_async/docs/DeploymentProvisioningInfoStageBuildAttemptBuildStep.md)
 - [DeploymentProvisioningInfoStageStatus](koyeb/api_async/docs/DeploymentProvisioningInfoStageStatus.md)
 - [DeploymentProxyPort](koyeb/api_async/docs/DeploymentProxyPort.md)
 - [DeploymentProxyPortMetadata](koyeb/api_async/docs/DeploymentProxyPortMetadata.md)
 - [DeploymentRole](koyeb/api_async/docs/DeploymentRole.md)
 - [DeploymentRoute](koyeb/api_async/docs/DeploymentRoute.md)
 - [DeploymentScaling](koyeb/api_async/docs/DeploymentScaling.md)
 - [DeploymentScalingTarget](koyeb/api_async/docs/DeploymentScalingTarget.md)
 - [DeploymentScalingTargetAverageCPU](koyeb/api_async/docs/DeploymentScalingTargetAverageCPU.md)
 - [DeploymentScalingTargetAverageMem](koyeb/api_async/docs/DeploymentScalingTargetAverageMem.md)
 - [DeploymentScalingTargetConcurrentRequests](koyeb/api_async/docs/DeploymentScalingTargetConcurrentRequests.md)
 - [DeploymentScalingTargetRequestsPerSecond](koyeb/api_async/docs/DeploymentScalingTargetRequestsPerSecond.md)
 - [DeploymentScalingTargetRequestsResponseTime](koyeb/api_async/docs/DeploymentScalingTargetRequestsResponseTime.md)
 - [DeploymentScalingTargetSleepIdleDelay](koyeb/api_async/docs/DeploymentScalingTargetSleepIdleDelay.md)
 - [DeploymentStatus](koyeb/api_async/docs/DeploymentStatus.md)
 - [DeploymentStrategy](koyeb/api_async/docs/DeploymentStrategy.md)
 - [DeploymentStrategyType](koyeb/api_async/docs/DeploymentStrategyType.md)
 - [DeploymentVolume](koyeb/api_async/docs/DeploymentVolume.md)
 - [DesiredDeployment](koyeb/api_async/docs/DesiredDeployment.md)
 - [DesiredDeploymentGroup](koyeb/api_async/docs/DesiredDeploymentGroup.md)
 - [DigitalOceanRegistryConfiguration](koyeb/api_async/docs/DigitalOceanRegistryConfiguration.md)
 - [DiscourseAuthReply](koyeb/api_async/docs/DiscourseAuthReply.md)
 - [DiscourseAuthRequest](koyeb/api_async/docs/DiscourseAuthRequest.md)
 - [DockerBuilder](koyeb/api_async/docs/DockerBuilder.md)
 - [DockerDeploymentMetadata](koyeb/api_async/docs/DockerDeploymentMetadata.md)
 - [DockerHubRegistryConfiguration](koyeb/api_async/docs/DockerHubRegistryConfiguration.md)
 - [DockerSource](koyeb/api_async/docs/DockerSource.md)
 - [Domain](koyeb/api_async/docs/Domain.md)
 - [DomainLoadBalancerKoyeb](koyeb/api_async/docs/DomainLoadBalancerKoyeb.md)
 - [DomainLoadBalancerQuotas](koyeb/api_async/docs/DomainLoadBalancerQuotas.md)
 - [DomainStatus](koyeb/api_async/docs/DomainStatus.md)
 - [DomainType](koyeb/api_async/docs/DomainType.md)
 - [DomainsSummary](koyeb/api_async/docs/DomainsSummary.md)
 - [EgressPolicy](koyeb/api_async/docs/EgressPolicy.md)
 - [EgressPolicyMode](koyeb/api_async/docs/EgressPolicyMode.md)
 - [Endpoint](koyeb/api_async/docs/Endpoint.md)
 - [EndpointEnv](koyeb/api_async/docs/EndpointEnv.md)
 - [EndpointStatus](koyeb/api_async/docs/EndpointStatus.md)
 - [Env](koyeb/api_async/docs/Env.md)
 - [Error](koyeb/api_async/docs/Error.md)
 - [ErrorField](koyeb/api_async/docs/ErrorField.md)
 - [ErrorWithFields](koyeb/api_async/docs/ErrorWithFields.md)
 - [ExecCommandIO](koyeb/api_async/docs/ExecCommandIO.md)
 - [ExecCommandReply](koyeb/api_async/docs/ExecCommandReply.md)
 - [ExecCommandRequestBody](koyeb/api_async/docs/ExecCommandRequestBody.md)
 - [ExecCommandRequestIdType](koyeb/api_async/docs/ExecCommandRequestIdType.md)
 - [ExecCommandRequestTerminalSize](koyeb/api_async/docs/ExecCommandRequestTerminalSize.md)
 - [GCPContainerRegistryConfiguration](koyeb/api_async/docs/GCPContainerRegistryConfiguration.md)
 - [GRPCHealthCheck](koyeb/api_async/docs/GRPCHealthCheck.md)
 - [GetAppReply](koyeb/api_async/docs/GetAppReply.md)
 - [GetArchiveReply](koyeb/api_async/docs/GetArchiveReply.md)
 - [GetBudgetReply](koyeb/api_async/docs/GetBudgetReply.md)
 - [GetCatalogInstanceReply](koyeb/api_async/docs/GetCatalogInstanceReply.md)
 - [GetCredentialReply](koyeb/api_async/docs/GetCredentialReply.md)
 - [GetDeploymentReply](koyeb/api_async/docs/GetDeploymentReply.md)
 - [GetDeploymentScalingReply](koyeb/api_async/docs/GetDeploymentScalingReply.md)
 - [GetDeploymentScalingReplyItem](koyeb/api_async/docs/GetDeploymentScalingReplyItem.md)
 - [GetDomainReply](koyeb/api_async/docs/GetDomainReply.md)
 - [GetEndpointReply](koyeb/api_async/docs/GetEndpointReply.md)
 - [GetGithubInstallationReply](koyeb/api_async/docs/GetGithubInstallationReply.md)
 - [GetIdenfyTokenReply](koyeb/api_async/docs/GetIdenfyTokenReply.md)
 - [GetInstanceReply](koyeb/api_async/docs/GetInstanceReply.md)
 - [GetInstanceSnapshotReply](koyeb/api_async/docs/GetInstanceSnapshotReply.md)
 - [GetIntercomProfileReply](koyeb/api_async/docs/GetIntercomProfileReply.md)
 - [GetMetricsReply](koyeb/api_async/docs/GetMetricsReply.md)
 - [GetMetricsReplyMetric](koyeb/api_async/docs/GetMetricsReplyMetric.md)
 - [GetModelReply](koyeb/api_async/docs/GetModelReply.md)
 - [GetOAuthOptionsReply](koyeb/api_async/docs/GetOAuthOptionsReply.md)
 - [GetOrganizationInvitationReply](koyeb/api_async/docs/GetOrganizationInvitationReply.md)
 - [GetOrganizationQuotasUsageReply](koyeb/api_async/docs/GetOrganizationQuotasUsageReply.md)
 - [GetOrganizationReply](koyeb/api_async/docs/GetOrganizationReply.md)
 - [GetOrganizationSummaryReply](koyeb/api_async/docs/GetOrganizationSummaryReply.md)
 - [GetOrganizationUsageDetailsReply](koyeb/api_async/docs/GetOrganizationUsageDetailsReply.md)
 - [GetOrganizationUsageReply](koyeb/api_async/docs/GetOrganizationUsageReply.md)
 - [GetPaymentMethodReply](koyeb/api_async/docs/GetPaymentMethodReply.md)
 - [GetPersistentVolumeReply](koyeb/api_async/docs/GetPersistentVolumeReply.md)
 - [GetPoolClaimReply](koyeb/api_async/docs/GetPoolClaimReply.md)
 - [GetProjectReply](koyeb/api_async/docs/GetProjectReply.md)
 - [GetQuotasReply](koyeb/api_async/docs/GetQuotasReply.md)
 - [GetRegionReply](koyeb/api_async/docs/GetRegionReply.md)
 - [GetRegionalDeploymentReply](koyeb/api_async/docs/GetRegionalDeploymentReply.md)
 - [GetSecretReply](koyeb/api_async/docs/GetSecretReply.md)
 - [GetServicePoolReply](koyeb/api_async/docs/GetServicePoolReply.md)
 - [GetServiceReply](koyeb/api_async/docs/GetServiceReply.md)
 - [GetServiceScalingReply](koyeb/api_async/docs/GetServiceScalingReply.md)
 - [GetSnapshotReply](koyeb/api_async/docs/GetSnapshotReply.md)
 - [GetSubscriptionReply](koyeb/api_async/docs/GetSubscriptionReply.md)
 - [GetUserOrganizationInvitationReply](koyeb/api_async/docs/GetUserOrganizationInvitationReply.md)
 - [GetUserSettingsReply](koyeb/api_async/docs/GetUserSettingsReply.md)
 - [GitDeploymentMetadata](koyeb/api_async/docs/GitDeploymentMetadata.md)
 - [GitEnvDeploymentMetadata](koyeb/api_async/docs/GitEnvDeploymentMetadata.md)
 - [GitHubRegistryConfiguration](koyeb/api_async/docs/GitHubRegistryConfiguration.md)
 - [GitLabRegistryConfiguration](koyeb/api_async/docs/GitLabRegistryConfiguration.md)
 - [GitSource](koyeb/api_async/docs/GitSource.md)
 - [GithubInstallationReply](koyeb/api_async/docs/GithubInstallationReply.md)
 - [GithubInstallationRequest](koyeb/api_async/docs/GithubInstallationRequest.md)
 - [GoogleProtobufAny](koyeb/api_async/docs/GoogleProtobufAny.md)
 - [GoogleProtobufNullValue](koyeb/api_async/docs/GoogleProtobufNullValue.md)
 - [GoogleRpcStatus](koyeb/api_async/docs/GoogleRpcStatus.md)
 - [HTTPHeader](koyeb/api_async/docs/HTTPHeader.md)
 - [HTTPHealthCheck](koyeb/api_async/docs/HTTPHealthCheck.md)
 - [HasUnpaidInvoicesReply](koyeb/api_async/docs/HasUnpaidInvoicesReply.md)
 - [Instance](koyeb/api_async/docs/Instance.md)
 - [InstanceAvailability](koyeb/api_async/docs/InstanceAvailability.md)
 - [InstanceEvent](koyeb/api_async/docs/InstanceEvent.md)
 - [InstanceListItem](koyeb/api_async/docs/InstanceListItem.md)
 - [InstanceSnapshot](koyeb/api_async/docs/InstanceSnapshot.md)
 - [InstanceSnapshotEvent](koyeb/api_async/docs/InstanceSnapshotEvent.md)
 - [InstanceSnapshotQuotas](koyeb/api_async/docs/InstanceSnapshotQuotas.md)
 - [InstanceSnapshotStatus](koyeb/api_async/docs/InstanceSnapshotStatus.md)
 - [InstanceSnapshotType](koyeb/api_async/docs/InstanceSnapshotType.md)
 - [InstanceSnapshotTypeUsage](koyeb/api_async/docs/InstanceSnapshotTypeUsage.md)
 - [InstanceStatus](koyeb/api_async/docs/InstanceStatus.md)
 - [InstanceTypeUsage](koyeb/api_async/docs/InstanceTypeUsage.md)
 - [InstanceUsage](koyeb/api_async/docs/InstanceUsage.md)
 - [InstancesSummary](koyeb/api_async/docs/InstancesSummary.md)
 - [InviteUserRequest](koyeb/api_async/docs/InviteUserRequest.md)
 - [KgitproxyBranch](koyeb/api_async/docs/KgitproxyBranch.md)
 - [KgitproxyGitHubRepository](koyeb/api_async/docs/KgitproxyGitHubRepository.md)
 - [KgitproxyGithubInstallationStatus](koyeb/api_async/docs/KgitproxyGithubInstallationStatus.md)
 - [KgitproxyIndexingStatus](koyeb/api_async/docs/KgitproxyIndexingStatus.md)
 - [KgitproxyListBranchesReply](koyeb/api_async/docs/KgitproxyListBranchesReply.md)
 - [KgitproxyListRepositoriesReply](koyeb/api_async/docs/KgitproxyListRepositoriesReply.md)
 - [KgitproxyRepository](koyeb/api_async/docs/KgitproxyRepository.md)
 - [KgitproxyRepositoryProvider](koyeb/api_async/docs/KgitproxyRepositoryProvider.md)
 - [KmetaGetOrganizationWorkspaceQuotasReply](koyeb/api_async/docs/KmetaGetOrganizationWorkspaceQuotasReply.md)
 - [KsearchApp](koyeb/api_async/docs/KsearchApp.md)
 - [KsearchGlobalDeployment](koyeb/api_async/docs/KsearchGlobalDeployment.md)
 - [KsearchInstance](koyeb/api_async/docs/KsearchInstance.md)
 - [KsearchOrganization](koyeb/api_async/docs/KsearchOrganization.md)
 - [KsearchRegionalDeployment](koyeb/api_async/docs/KsearchRegionalDeployment.md)
 - [KsearchSearchReply](koyeb/api_async/docs/KsearchSearchReply.md)
 - [KsearchService](koyeb/api_async/docs/KsearchService.md)
 - [KsearchUser](koyeb/api_async/docs/KsearchUser.md)
 - [LifecycleQuotas](koyeb/api_async/docs/LifecycleQuotas.md)
 - [ListAppEventsReply](koyeb/api_async/docs/ListAppEventsReply.md)
 - [ListAppsReply](koyeb/api_async/docs/ListAppsReply.md)
 - [ListArchivesReply](koyeb/api_async/docs/ListArchivesReply.md)
 - [ListCatalogInstancesReply](koyeb/api_async/docs/ListCatalogInstancesReply.md)
 - [ListCredentialsReply](koyeb/api_async/docs/ListCredentialsReply.md)
 - [ListDatacentersReply](koyeb/api_async/docs/ListDatacentersReply.md)
 - [ListDeploymentEventsReply](koyeb/api_async/docs/ListDeploymentEventsReply.md)
 - [ListDeploymentsReply](koyeb/api_async/docs/ListDeploymentsReply.md)
 - [ListDomainsReply](koyeb/api_async/docs/ListDomainsReply.md)
 - [ListEndpointsReply](koyeb/api_async/docs/ListEndpointsReply.md)
 - [ListInstanceEventsReply](koyeb/api_async/docs/ListInstanceEventsReply.md)
 - [ListInstanceSnapshotEventsReply](koyeb/api_async/docs/ListInstanceSnapshotEventsReply.md)
 - [ListInstanceSnapshotsReply](koyeb/api_async/docs/ListInstanceSnapshotsReply.md)
 - [ListInstancesReply](koyeb/api_async/docs/ListInstancesReply.md)
 - [ListModelsReply](koyeb/api_async/docs/ListModelsReply.md)
 - [ListOrganizationInvitationsReply](koyeb/api_async/docs/ListOrganizationInvitationsReply.md)
 - [ListOrganizationMembersReply](koyeb/api_async/docs/ListOrganizationMembersReply.md)
 - [ListPaymentMethodsReply](koyeb/api_async/docs/ListPaymentMethodsReply.md)
 - [ListPersistentVolumeEventsReply](koyeb/api_async/docs/ListPersistentVolumeEventsReply.md)
 - [ListPersistentVolumesReply](koyeb/api_async/docs/ListPersistentVolumesReply.md)
 - [ListPoolClaimReply](koyeb/api_async/docs/ListPoolClaimReply.md)
 - [ListProjectsReply](koyeb/api_async/docs/ListProjectsReply.md)
 - [ListRegionalDeploymentEventsReply](koyeb/api_async/docs/ListRegionalDeploymentEventsReply.md)
 - [ListRegionalDeploymentsReply](koyeb/api_async/docs/ListRegionalDeploymentsReply.md)
 - [ListRegionsReply](koyeb/api_async/docs/ListRegionsReply.md)
 - [ListSecretsReply](koyeb/api_async/docs/ListSecretsReply.md)
 - [ListServiceEventsReply](koyeb/api_async/docs/ListServiceEventsReply.md)
 - [ListServicePoolsReply](koyeb/api_async/docs/ListServicePoolsReply.md)
 - [ListServicesReply](koyeb/api_async/docs/ListServicesReply.md)
 - [ListSnapshotsReply](koyeb/api_async/docs/ListSnapshotsReply.md)
 - [ListUsageReply](koyeb/api_async/docs/ListUsageReply.md)
 - [ListUserOrganizationInvitationsReply](koyeb/api_async/docs/ListUserOrganizationInvitationsReply.md)
 - [ListUserOrganizationsReply](koyeb/api_async/docs/ListUserOrganizationsReply.md)
 - [LogEntry](koyeb/api_async/docs/LogEntry.md)
 - [LoginMethodReply](koyeb/api_async/docs/LoginMethodReply.md)
 - [LoginMethodReplyMethod](koyeb/api_async/docs/LoginMethodReplyMethod.md)
 - [LoginReply](koyeb/api_async/docs/LoginReply.md)
 - [LoginRequest](koyeb/api_async/docs/LoginRequest.md)
 - [ManageReply](koyeb/api_async/docs/ManageReply.md)
 - [ManualServiceScaling](koyeb/api_async/docs/ManualServiceScaling.md)
 - [MembersSummary](koyeb/api_async/docs/MembersSummary.md)
 - [Mesh](koyeb/api_async/docs/Mesh.md)
 - [MeshScope](koyeb/api_async/docs/MeshScope.md)
 - [MetricName](koyeb/api_async/docs/MetricName.md)
 - [ModelCatalogFlavor](koyeb/api_async/docs/ModelCatalogFlavor.md)
 - [ModelCatalogModel](koyeb/api_async/docs/ModelCatalogModel.md)
 - [ModelSource](koyeb/api_async/docs/ModelSource.md)
 - [NeonPostgresDatabase](koyeb/api_async/docs/NeonPostgresDatabase.md)
 - [NeonPostgresDatabaseDeploymentMetadata](koyeb/api_async/docs/NeonPostgresDatabaseDeploymentMetadata.md)
 - [NeonPostgresDatabaseNeonDatabase](koyeb/api_async/docs/NeonPostgresDatabaseNeonDatabase.md)
 - [NeonPostgresDatabaseNeonRole](koyeb/api_async/docs/NeonPostgresDatabaseNeonRole.md)
 - [NeonPostgresSummary](koyeb/api_async/docs/NeonPostgresSummary.md)
 - [NetworkPolicy](koyeb/api_async/docs/NetworkPolicy.md)
 - [NetworkPolicyDestination](koyeb/api_async/docs/NetworkPolicyDestination.md)
 - [NextInvoiceReply](koyeb/api_async/docs/NextInvoiceReply.md)
 - [NextInvoiceReplyDiscount](koyeb/api_async/docs/NextInvoiceReplyDiscount.md)
 - [NextInvoiceReplyDiscountType](koyeb/api_async/docs/NextInvoiceReplyDiscountType.md)
 - [NextInvoiceReplyLine](koyeb/api_async/docs/NextInvoiceReplyLine.md)
 - [NextInvoiceReplyLinePeriod](koyeb/api_async/docs/NextInvoiceReplyLinePeriod.md)
 - [NextInvoiceReplyLinePrice](koyeb/api_async/docs/NextInvoiceReplyLinePrice.md)
 - [Notification](koyeb/api_async/docs/Notification.md)
 - [NotificationList](koyeb/api_async/docs/NotificationList.md)
 - [OAuthCallbackReply](koyeb/api_async/docs/OAuthCallbackReply.md)
 - [OAuthCallbackRequest](koyeb/api_async/docs/OAuthCallbackRequest.md)
 - [OAuthProvider](koyeb/api_async/docs/OAuthProvider.md)
 - [Object](koyeb/api_async/docs/Object.md)
 - [Organization](koyeb/api_async/docs/Organization.md)
 - [OrganizationDeactivationReason](koyeb/api_async/docs/OrganizationDeactivationReason.md)
 - [OrganizationDetailedStatus](koyeb/api_async/docs/OrganizationDetailedStatus.md)
 - [OrganizationInvitation](koyeb/api_async/docs/OrganizationInvitation.md)
 - [OrganizationInvitationStatus](koyeb/api_async/docs/OrganizationInvitationStatus.md)
 - [OrganizationMember](koyeb/api_async/docs/OrganizationMember.md)
 - [OrganizationMemberStatus](koyeb/api_async/docs/OrganizationMemberStatus.md)
 - [OrganizationStatus](koyeb/api_async/docs/OrganizationStatus.md)
 - [OrganizationSummary](koyeb/api_async/docs/OrganizationSummary.md)
 - [PaymentMethod](koyeb/api_async/docs/PaymentMethod.md)
 - [PaymentMethodStatus](koyeb/api_async/docs/PaymentMethodStatus.md)
 - [PeriodUsage](koyeb/api_async/docs/PeriodUsage.md)
 - [PersistentVolume](koyeb/api_async/docs/PersistentVolume.md)
 - [PersistentVolumeBackingStore](koyeb/api_async/docs/PersistentVolumeBackingStore.md)
 - [PersistentVolumeEvent](koyeb/api_async/docs/PersistentVolumeEvent.md)
 - [PersistentVolumeQuotas](koyeb/api_async/docs/PersistentVolumeQuotas.md)
 - [PersistentVolumeRegionUsage](koyeb/api_async/docs/PersistentVolumeRegionUsage.md)
 - [PersistentVolumeStatus](koyeb/api_async/docs/PersistentVolumeStatus.md)
 - [Plan](koyeb/api_async/docs/Plan.md)
 - [PoolClaim](koyeb/api_async/docs/PoolClaim.md)
 - [PoolClaimReply](koyeb/api_async/docs/PoolClaimReply.md)
 - [PoolClaimRequest](koyeb/api_async/docs/PoolClaimRequest.md)
 - [PoolClaimStatus](koyeb/api_async/docs/PoolClaimStatus.md)
 - [Port](koyeb/api_async/docs/Port.md)
 - [PrivateRegistryConfiguration](koyeb/api_async/docs/PrivateRegistryConfiguration.md)
 - [Project](koyeb/api_async/docs/Project.md)
 - [ProxyPortProtocol](koyeb/api_async/docs/ProxyPortProtocol.md)
 - [PublicOrganization](koyeb/api_async/docs/PublicOrganization.md)
 - [PublicUser](koyeb/api_async/docs/PublicUser.md)
 - [QueryLogsReply](koyeb/api_async/docs/QueryLogsReply.md)
 - [QueryLogsReplyPagination](koyeb/api_async/docs/QueryLogsReplyPagination.md)
 - [QueryServicesViewFilters](koyeb/api_async/docs/QueryServicesViewFilters.md)
 - [QueryServicesViewReply](koyeb/api_async/docs/QueryServicesViewReply.md)
 - [QueryServicesViewSort](koyeb/api_async/docs/QueryServicesViewSort.md)
 - [QueryServicesViewSortDirection](koyeb/api_async/docs/QueryServicesViewSortDirection.md)
 - [QueryServicesViewSortField](koyeb/api_async/docs/QueryServicesViewSortField.md)
 - [QuotaUsage](koyeb/api_async/docs/QuotaUsage.md)
 - [Quotas](koyeb/api_async/docs/Quotas.md)
 - [ReactivateOrganizationReply](koyeb/api_async/docs/ReactivateOrganizationReply.md)
 - [RedeemCouponRequest](koyeb/api_async/docs/RedeemCouponRequest.md)
 - [RedeployReply](koyeb/api_async/docs/RedeployReply.md)
 - [RedeployRequestInfo](koyeb/api_async/docs/RedeployRequestInfo.md)
 - [Region](koyeb/api_async/docs/Region.md)
 - [RegionAvailability](koyeb/api_async/docs/RegionAvailability.md)
 - [RegionListItem](koyeb/api_async/docs/RegionListItem.md)
 - [RegionUsage](koyeb/api_async/docs/RegionUsage.md)
 - [RegionalDeployment](koyeb/api_async/docs/RegionalDeployment.md)
 - [RegionalDeploymentDefinition](koyeb/api_async/docs/RegionalDeploymentDefinition.md)
 - [RegionalDeploymentDefinitionType](koyeb/api_async/docs/RegionalDeploymentDefinitionType.md)
 - [RegionalDeploymentEvent](koyeb/api_async/docs/RegionalDeploymentEvent.md)
 - [RegionalDeploymentListItem](koyeb/api_async/docs/RegionalDeploymentListItem.md)
 - [RegionalDeploymentMesh](koyeb/api_async/docs/RegionalDeploymentMesh.md)
 - [RegionalDeploymentMetadata](koyeb/api_async/docs/RegionalDeploymentMetadata.md)
 - [RegionalDeploymentRole](koyeb/api_async/docs/RegionalDeploymentRole.md)
 - [RegionalDeploymentStatus](koyeb/api_async/docs/RegionalDeploymentStatus.md)
 - [RegionalDeploymentVolume](koyeb/api_async/docs/RegionalDeploymentVolume.md)
 - [RemoveOrganizationMemberReply](koyeb/api_async/docs/RemoveOrganizationMemberReply.md)
 - [ResendOrganizationInvitationReply](koyeb/api_async/docs/ResendOrganizationInvitationReply.md)
 - [ResetPasswordRequest](koyeb/api_async/docs/ResetPasswordRequest.md)
 - [RevealSecretReply](koyeb/api_async/docs/RevealSecretReply.md)
 - [ReviewOrganizationCapacityReply](koyeb/api_async/docs/ReviewOrganizationCapacityReply.md)
 - [ReviewOrganizationCapacityRequest](koyeb/api_async/docs/ReviewOrganizationCapacityRequest.md)
 - [Route](koyeb/api_async/docs/Route.md)
 - [Sample](koyeb/api_async/docs/Sample.md)
 - [SandboxMetadata](koyeb/api_async/docs/SandboxMetadata.md)
 - [ScaleToZeroQuotas](koyeb/api_async/docs/ScaleToZeroQuotas.md)
 - [Scaling](koyeb/api_async/docs/Scaling.md)
 - [Secret](koyeb/api_async/docs/Secret.md)
 - [SecretType](koyeb/api_async/docs/SecretType.md)
 - [SecretsSummary](koyeb/api_async/docs/SecretsSummary.md)
 - [SecurityPolicies](koyeb/api_async/docs/SecurityPolicies.md)
 - [Service](koyeb/api_async/docs/Service.md)
 - [ServiceEvent](koyeb/api_async/docs/ServiceEvent.md)
 - [ServiceLifeCycle](koyeb/api_async/docs/ServiceLifeCycle.md)
 - [ServiceListItem](koyeb/api_async/docs/ServiceListItem.md)
 - [ServicePool](koyeb/api_async/docs/ServicePool.md)
 - [ServicePoolStatus](koyeb/api_async/docs/ServicePoolStatus.md)
 - [ServiceState](koyeb/api_async/docs/ServiceState.md)
 - [ServiceStatus](koyeb/api_async/docs/ServiceStatus.md)
 - [ServiceSummary](koyeb/api_async/docs/ServiceSummary.md)
 - [ServiceType](koyeb/api_async/docs/ServiceType.md)
 - [ServiceUsage](koyeb/api_async/docs/ServiceUsage.md)
 - [ServiceViewActiveDeployment](koyeb/api_async/docs/ServiceViewActiveDeployment.md)
 - [ServiceViewActiveDeploymentState](koyeb/api_async/docs/ServiceViewActiveDeploymentState.md)
 - [ServiceViewApp](koyeb/api_async/docs/ServiceViewApp.md)
 - [ServiceViewFacet](koyeb/api_async/docs/ServiceViewFacet.md)
 - [ServiceViewFacetKind](koyeb/api_async/docs/ServiceViewFacetKind.md)
 - [ServiceViewFacetValue](koyeb/api_async/docs/ServiceViewFacetValue.md)
 - [ServiceViewGroup](koyeb/api_async/docs/ServiceViewGroup.md)
 - [ServiceViewGroupBy](koyeb/api_async/docs/ServiceViewGroupBy.md)
 - [ServiceViewLatestDeployment](koyeb/api_async/docs/ServiceViewLatestDeployment.md)
 - [ServiceViewLatestDeploymentState](koyeb/api_async/docs/ServiceViewLatestDeploymentState.md)
 - [ServiceViewRow](koyeb/api_async/docs/ServiceViewRow.md)
 - [ServiceViewSource](koyeb/api_async/docs/ServiceViewSource.md)
 - [ServiceViewSourceType](koyeb/api_async/docs/ServiceViewSourceType.md)
 - [Snapshot](koyeb/api_async/docs/Snapshot.md)
 - [SnapshotStatus](koyeb/api_async/docs/SnapshotStatus.md)
 - [SnapshotType](koyeb/api_async/docs/SnapshotType.md)
 - [StreamResultOfExecCommandReply](koyeb/api_async/docs/StreamResultOfExecCommandReply.md)
 - [StreamResultOfLogEntry](koyeb/api_async/docs/StreamResultOfLogEntry.md)
 - [Subscription](koyeb/api_async/docs/Subscription.md)
 - [SubscriptionPaymentFailure](koyeb/api_async/docs/SubscriptionPaymentFailure.md)
 - [SubscriptionPaymentFailureStripeSDK](koyeb/api_async/docs/SubscriptionPaymentFailureStripeSDK.md)
 - [SubscriptionStatus](koyeb/api_async/docs/SubscriptionStatus.md)
 - [TCPHealthCheck](koyeb/api_async/docs/TCPHealthCheck.md)
 - [Token](koyeb/api_async/docs/Token.md)
 - [TriggerDeploymentMetadata](koyeb/api_async/docs/TriggerDeploymentMetadata.md)
 - [TriggerDeploymentMetadataActorType](koyeb/api_async/docs/TriggerDeploymentMetadataActorType.md)
 - [TriggerDeploymentMetadataTriggerType](koyeb/api_async/docs/TriggerDeploymentMetadataTriggerType.md)
 - [TriggerGitDeploymentMetadata](koyeb/api_async/docs/TriggerGitDeploymentMetadata.md)
 - [TriggerGitDeploymentMetadataProvider](koyeb/api_async/docs/TriggerGitDeploymentMetadataProvider.md)
 - [UpdateApp](koyeb/api_async/docs/UpdateApp.md)
 - [UpdateAppReply](koyeb/api_async/docs/UpdateAppReply.md)
 - [UpdateBudgetReply](koyeb/api_async/docs/UpdateBudgetReply.md)
 - [UpdateBudgetRequest](koyeb/api_async/docs/UpdateBudgetRequest.md)
 - [UpdateCredentialReply](koyeb/api_async/docs/UpdateCredentialReply.md)
 - [UpdateDomain](koyeb/api_async/docs/UpdateDomain.md)
 - [UpdateDomainReply](koyeb/api_async/docs/UpdateDomainReply.md)
 - [UpdateOrganizationDefaultProjectReply](koyeb/api_async/docs/UpdateOrganizationDefaultProjectReply.md)
 - [UpdateOrganizationDefaultProjectRequest](koyeb/api_async/docs/UpdateOrganizationDefaultProjectRequest.md)
 - [UpdateOrganizationNameReply](koyeb/api_async/docs/UpdateOrganizationNameReply.md)
 - [UpdateOrganizationNameRequest](koyeb/api_async/docs/UpdateOrganizationNameRequest.md)
 - [UpdateOrganizationPlanReply](koyeb/api_async/docs/UpdateOrganizationPlanReply.md)
 - [UpdateOrganizationPlanRequest](koyeb/api_async/docs/UpdateOrganizationPlanRequest.md)
 - [UpdateOrganizationReply](koyeb/api_async/docs/UpdateOrganizationReply.md)
 - [UpdatePasswordRequest](koyeb/api_async/docs/UpdatePasswordRequest.md)
 - [UpdatePersistentVolumeReply](koyeb/api_async/docs/UpdatePersistentVolumeReply.md)
 - [UpdatePersistentVolumeRequest](koyeb/api_async/docs/UpdatePersistentVolumeRequest.md)
 - [UpdateProjectReply](koyeb/api_async/docs/UpdateProjectReply.md)
 - [UpdateSecretReply](koyeb/api_async/docs/UpdateSecretReply.md)
 - [UpdateService](koyeb/api_async/docs/UpdateService.md)
 - [UpdateServicePool](koyeb/api_async/docs/UpdateServicePool.md)
 - [UpdateServicePoolReply](koyeb/api_async/docs/UpdateServicePoolReply.md)
 - [UpdateServiceReply](koyeb/api_async/docs/UpdateServiceReply.md)
 - [UpdateServiceScalingRequest](koyeb/api_async/docs/UpdateServiceScalingRequest.md)
 - [UpdateSnapshotReply](koyeb/api_async/docs/UpdateSnapshotReply.md)
 - [UpdateSnapshotRequest](koyeb/api_async/docs/UpdateSnapshotRequest.md)
 - [UpdateUserRequestUserUpdateBody](koyeb/api_async/docs/UpdateUserRequestUserUpdateBody.md)
 - [UpdateUserSettingsReply](koyeb/api_async/docs/UpdateUserSettingsReply.md)
 - [UpdateUserSettingsRequest](koyeb/api_async/docs/UpdateUserSettingsRequest.md)
 - [UpsertSignupQualificationReply](koyeb/api_async/docs/UpsertSignupQualificationReply.md)
 - [UpsertSignupQualificationRequest](koyeb/api_async/docs/UpsertSignupQualificationRequest.md)
 - [Usage](koyeb/api_async/docs/Usage.md)
 - [UsageDetails](koyeb/api_async/docs/UsageDetails.md)
 - [User](koyeb/api_async/docs/User.md)
 - [UserFlags](koyeb/api_async/docs/UserFlags.md)
 - [UserReply](koyeb/api_async/docs/UserReply.md)
 - [UserRoleRole](koyeb/api_async/docs/UserRoleRole.md)
 - [UserSettings](koyeb/api_async/docs/UserSettings.md)
 - [VerifyDockerImageReply](koyeb/api_async/docs/VerifyDockerImageReply.md)
 - [VerifyDockerImageReplyErrCode](koyeb/api_async/docs/VerifyDockerImageReplyErrCode.md)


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

