import datetime
import json
import os
import subprocess
import urllib.error
import urllib.request

from logger import logger


def request(method, url, token, payload=None):
    response = urllib.request.Request(url, data=json.dumps(payload).encode() if payload is not None else None, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "aggregator"}, method=method)
    with urllib.request.urlopen(response, timeout=30) as handle:
        return json.load(handle)


def collect(gist_token, gist_id):
    token = os.environ.get("BRINGYOUR_JWT", "").strip()
    if not token:
        logger.warning("BringYour is not configured")
        return []
    try:
        previous = []
        if gist_id and gist_token:
            files = request("GET", f"https://api.github.com/gists/{gist_id}", gist_token)["files"]
            if "bringyour.json" in files:
                previous = json.loads(files["bringyour.json"]["content"])["proxies"]
        nodes = []
        for node in previous:
            credentials = f'{node["username"]}:{node["password"]}'
            probe = subprocess.run(["curl", "--silent", "--fail", "--retry", "2", "--retry-all-errors", "--retry-delay", "5", "--proxy", f'socks5h://{node["server"]}:{node["port"]}', "--proxy-user", credentials, "--connect-timeout", "10", "--max-time", "25", "https://www.gstatic.com/generate_204"], capture_output=True, timeout=100)
            if probe.returncode == 0:
                nodes.append(node)
        if not nodes:
            if previous:
                logger.warning("BringYour cached node is currently unreachable; no additional device will be created")
                return []
            locations = request("GET", "https://api.bringyour.com/network/provider-locations", token)["locations"]
            locations = [location for location in locations if location.get("country_location_id") and location.get("country_code")]
            if not locations:
                logger.warning("BringYour returned no country locations")
                return []
            location = locations[datetime.date.today().toordinal() % len(locations)]
            response = request("POST", "https://api.bringyour.com/network/auth-client", token, {"description": "aggregator", "device_spec": "ur.io proxy https", "proxy_config": {"enable_wg": True, "initial_device_state": {"location": {"connect_location_id": {"location_id": location["country_location_id"]}}}}, "time_zone": "Asia/Shanghai", "locale": "en-US", "locales": ["en-US", "en"]})
            result = response.get("proxy_config_result")
            if not result or not all(result.get(field) for field in ("proxy_host", "socks_proxy_port", "auth_token")):
                logger.warning(f"BringYour response fields: {sorted(response)}; proxy fields: {sorted(result) if isinstance(result, dict) else []}")
                if isinstance(response.get("error"), dict):
                    logger.warning(f"BringYour error fields: {sorted(response['error'])}")
                    for field in ("client_limit_exceeded", "upgrade_required"):
                        if isinstance(response["error"].get(field), bool):
                            logger.warning(f"BringYour {field}: {response['error'][field]}")
                logger.warning("BringYour did not issue proxy credentials")
                return []
            node = {"name": f'BringYour-{location["country_code"].upper()}', "type": "socks5", "server": result["proxy_host"], "port": result["socks_proxy_port"], "username": result["auth_token"], "password": "x", "udp": False}
            if gist_id and gist_token:
                request("PATCH", f"https://api.github.com/gists/{gist_id}", gist_token, {"files": {"bringyour.json": {"content": json.dumps({"proxies": [node]}, ensure_ascii=False, indent=2)}}})
            probe = subprocess.run(["curl", "--silent", "--fail", "--retry", "2", "--retry-all-errors", "--retry-delay", "5", "--proxy", f'socks5h://{node["server"]}:{node["port"]}', "--proxy-user", f'{node["username"]}:x', "--connect-timeout", "10", "--max-time", "25", "https://www.gstatic.com/generate_204"], capture_output=True, timeout=100)
            if probe.returncode != 0:
                logger.warning(f"BringYour node failed connectivity check (curl exit {probe.returncode}); previous Gist data is preserved")
                return []
            nodes.append(node)
        if gist_id and gist_token:
            request("PATCH", f"https://api.github.com/gists/{gist_id}", gist_token, {"files": {"bringyour.json": {"content": json.dumps({"proxies": nodes}, ensure_ascii=False, indent=2)}}})
        logger.info(f"BringYour available nodes: {len(nodes)}")
        return nodes
    except urllib.error.HTTPError as error:
        logger.warning(f"BringYour request failed: HTTP {error.code}; no account recreation or proxy rotation will be attempted")
    except Exception as error:
        logger.warning(f"BringYour unavailable: {type(error).__name__}")
    return []
