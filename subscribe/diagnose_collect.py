import json
import urllib.error
import urllib.request

import executable
import utils
import workflow
import yaml
from airport import AirPort


def fetch_text(self, url, retry):
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Clash.Meta"})
        with urllib.request.urlopen(request, timeout=30, context=utils.CTX) as response:
            content = response.read(15 * 1024 * 1024)
            text = content.decode("utf-8", errors="replace").strip()
            print("Subscription response:", json.dumps({"domain": self.ref, "status": response.status, "content_type": response.headers.get("Content-Type"), "encoding": response.headers.get("Content-Encoding"), "bytes": len(content), "json": text.startswith("{"), "html": text.startswith("<"), "yaml": "proxies:" in text}, ensure_ascii=False))
            if text.startswith("{"):
                try:
                    document = json.loads(text)
                    print("JSON top-level fields:", sorted(document) if isinstance(document, dict) else type(document).__name__)
                except ValueError:
                    pass
            if "proxies:" in text:
                try:
                    document = yaml.safe_load(text)
                    if isinstance(document, dict):
                        print("YAML node count:", len(document.get("proxies", [])), "top-level fields:", sorted(document))
                except yaml.YAMLError:
                    print("YAML parsing failed")
            return text
    except urllib.error.HTTPError as error:
        print("Subscription HTTP error:", error.code, "domain:", self.ref)
    except Exception as error:
        print("Subscription request failure:", type(error).__name__, "domain:", self.ref)
    return ""


AirPort._fetch_text = fetch_text
for domain in ("https://login.fugui.lol", "https://www.louwangzhiyu.org"):
    try:
        nodes = workflow.execute(workflow.TaskConfig(name="diagnose", domain=domain, bin_name=executable.which_bin()[1], skip_captcha=True))
        print("Parsed nodes:", len(nodes), "domain:", domain)
    except Exception as error:
        print("Task failure:", type(error).__name__, "domain:", domain)
