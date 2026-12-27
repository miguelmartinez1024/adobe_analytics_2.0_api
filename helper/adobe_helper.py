# Author: Miguel Martinez 
# Site: https://analystadmin.com/

import requests

# URL Endpoints
discoveryUrl = 'https://analytics.adobe.io/discovery/me'
analyticsApiUrl = 'https://analytics.adobe.io/api'
accessTokenEndpoint = 'https://ims-na1.adobelogin.com/ims/token/v3'


def getToken(client_id, client_secret, scopes):
    post_payload = {
        'grant_type': 'client_credentials',
        'client_id': client_id,
        'client_secret': client_secret,
        'scope': scopes
    }

    r = requests.post(accessTokenEndpoint, data=post_payload)

    if r.status_code == 200:
        r_json = r.json()

        token = {
            'success': True,
            'access_token': r_json['access_token'],
            'expires_in': r_json['expires_in'],
            'token_type': r_json['token_type']
        }

        return token
    else:
        return {
            'success': False,
            'error_code': r.status_code,
            'error_description': r.json().get('error_description')
        }


def discoverMe(client_id, access_token):
    r = requests.get(
        discoveryUrl,
        headers={
            "Authorization": "Bearer {}".format(access_token),
            "x-api-key": client_id
        }
    )
    if r.status_code == 200:
        data = r.json()
        data['success'] = True
        return data
    else:
        return {
            'success': False,
            'error_code': r.status_code,
            'error_description': r.json().get('message')
        }


def get_all_calculated_metrics(client_id, access_token, global_company_id, report_suite, metric_name, include_type, owner, tag_names, filterByIds=''):
    data_content_array = []
    page = 0
    while True:
        overrides = {
            'rsids': report_suite,
            'name': metric_name,
            'includeType': include_type,
            'ownerId': owner,
            'tagNames': tag_names,
            'filterByIds': filterByIds,
            'page': page
        }

        payload = getCalculatedMetrics(
            client_id=client_id,
            access_token=access_token,
            global_company_id=global_company_id,
            overrides=overrides
        )

        if not payload['success']:
            raise Exception('Adobe error {}: {}'.format(payload['error_code'], payload['error_description']))

        content = payload['payload']['content']
        data_content_array.extend(content)

        # Adobe marks the last page with lastPage
        if payload['payload'].get('lastPage', True) or not content:
            return data_content_array
        page += 1


def getCalculatedMetrics(client_id, access_token, global_company_id, overrides=None):
    calculatedMetricsUrl = 'https://analytics.adobe.io/api/{}/calculatedmetrics'
    url = (calculatedMetricsUrl+'?').format(global_company_id)
    params = {
        'locale': 'en_US',
        'limit': '500',
        'page': '0',
        'sortDirection': 'ASC',
        'sortProperty': 'name',
        # 'rsids':'<rsid>',
        'includeType': 'shared',
        'expansion': 'reportSuiteName,ownerFullName,tags,definition,compatibility,categories'
    }

    # add additional args
    if overrides is not None:
        for k, v in overrides.items():
            if v:
                params[k] = v

    r = requests.get(
        url=url,
        params=params,
        headers={
            "Authorization": "Bearer {}".format(access_token),
            "x-api-key": client_id,
            "x-proxy-global-company-id": global_company_id,
            "accept": "application/json",
        }
    )
    if r.status_code == 200:
        data = {
            'success': True,
            'payload': r.json()
        }

        return data

    else:
        return {
            'success': False,
            'error_code': r.status_code,
            'error_description': r.json().get('message')
        }
