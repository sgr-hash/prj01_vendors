import os, time, requests
import logging

# errors
class RequestError(Exception):
    """Raised when an API request fails."""
    pass

# logging
logger = logging.getLogger(__name__)

# authentication
token = None

def init():
    global token
    token = os.environ.get("API_TOKEN")

# endpoints
class Endpoint:
    def __init__(self, url):
        self.url = url

    def query(self, query, page=1, page_size=1000, include_synthetic=False, retry=6):
        request_body = {
            "query": query,
            "page": {
                "pageNumber": page,
                "pageSize": page_size,
            },
            "includeSynthetic": include_synthetic,
        }

        backoff = 0.5
        while retry > 0:
            retry -= 1

            try:
                # try response
                response = requests.post(
                    self.url,
                    headers={
                        "X-App-Token": token,
                    },
                    json=request_body,
                )

                response.raise_for_status()

                # return response on success
                return request_body, response.json()
            except requests.Timeout as err:
                if retry == 0:
                    # fail if exceeds retries
                    logger.exception(f"Request timed out for page={page} with query='{query}'. Exceeded retry attempts.")
                    raise RequestError("Timed out")
                else:
                    # otherwise, backoff and try again
                    logger.info(f"Request timed out for page={page} with query='{query}'. Retrying in {backoff}s.")
                    time.sleep(backoff)
            except requests.HTTPError as err:
                if err.response.status_code not in (400, 429, 504):
                    # fail on non-transient errors
                    logger.exception(f"Request failed for page={page} with query='{query}'")
                    raise RequestError(*err.args)
                elif retry == 0:
                    # fail if exceeds retries
                    logger.exception(f"Request failed for page={page} with query='{query}'. Exceeded retry attempts.")
                    raise RequestError("Request failed")
                else:
                    # otherwise, backoff and try again
                    logger.info(f"Request failed ({err.response.status_code}) for page={page} with query='{query}'. Retrying in {backoff}s.")
                    time.sleep(backoff)
            except requests.ConnectionError as err:
                if retry == 0:
                    logger.exception(f"Connection failed for page={page} with query='{query}'. Exceeded retry attempts.")
                    raise RequestError("Could not connect")
                else:
                    logger.info(f"Connection failed for page={page} with query='{query}'. Retrying in {backoff}s.")
                    time.sleep(backoff)

            backoff *= 2

payments  = Endpoint("https://data.cityofchicago.org/api/v3/views/s4vu-giwb/query.json")
contracts = Endpoint("https://data.cityofchicago.org/api/v3/views/rsxa-ify5/query.json")