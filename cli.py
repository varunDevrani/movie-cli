import requests
from requests.exceptions import (
    MissingSchema,
    InvalidSchema,
    InvalidURL,
    HTTPError,
    ConnectionError,
    ConnectTimeout,
    InvalidHeader,
    SSLError,
    ReadTimeout,
    TooManyRedirects
)

import sys
import json
import tomllib
import argparse
from dataclasses import dataclass
from http import HTTPStatus
from typing import Union
from enum import Enum
from typing import Union

# def pretty_print(data: dict) -> None:
#     print(json.dumps(data, indent=4))

# API_READ_ACCESS_TOKEN = ""

# API_KEY = ""

# print(response)
# print(response.status_code)
# print(type(response.text))
# pretty_print(json.loads(response.text))



class CLIError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class BadInputError(CLIError):
    def __init__(self, message: str):
        super().__init__(message)


class NetworkError(CLIError):
    def __init__(self, message: str):
        super().__init__(message)


class APIError(CLIError):
    def __init__(self, message: str, status_code: Union[HTTPStatus, None] = None):
        self.status_code = status_code
        super().__init__(message)



# def validate_url_format(url: str):
#     if not isinstance(url, str) or not url.strip():
#         raise BadInputError("URL must be a non-empty string.")
    
#     parsed = urlparse(url)

#     if parsed.scheme not in ("http", "https"):
#         raise BadInputError(f"Unsupported schema {parsed.scheme}. Must be http or https.")
    
#     if not parsed.netloc:
#         raise BadInputError("URL has not hostname.")


def handle_http_error(exc: HTTPError) -> None:
    response = exc.response
    status_code = response.status_code

    if status_code == HTTPStatus.BAD_REQUEST:
        try:
            detail = response.json()
            raise APIError(f"Bad request:\n{json.dumps(detail, indent=4)}", HTTPStatus.BAD_REQUEST)
        except ValueError:
            detail = response.text
        raise APIError(f"Bad request: {detail}", HTTPStatus.BAD_REQUEST)
    elif status_code == HTTPStatus.UNAUTHORIZED:
        raise APIError("Unauthorized. Invalid creds.", HTTPStatus.UNAUTHORIZED)
    elif status_code == HTTPStatus.FORBIDDEN:
        raise APIError("Forbidden. Insufficient scope.", HTTPStatus.FORBIDDEN)
    elif status_code == HTTPStatus.NOT_FOUND:
        raise APIError(f"Resource not found: {response.url}", HTTPStatus.NOT_FOUND)
    elif status_code == HTTPStatus.UNPROCESSABLE_ENTITY:
        try:
            detail = response.json()
            raise APIError(f"Validation Error:\n{json.dumps(detail, indent=4)}", HTTPStatus.UNPROCESSABLE_ENTITY)
        except ValueError:
            detail = response.text
        raise APIError(f"Validation Error: {detail}", HTTPStatus.UNPROCESSABLE_ENTITY)
    elif status_code == HTTPStatus.INTERNAL_SERVER_ERROR:
        raise APIError("Server error. Not your fault.", HTTPStatus.INTERNAL_SERVER_ERROR)
    else:
        raise APIError(f"Unexcepted HTTP error: {status_code}")



def make_request(url: str, **kwargs) -> requests.Response:
    try:
        response = requests.get(url, timeout=(5, 30), **kwargs)
        print(response.status_code)
        # response.raise_for_status()
        return response

    except MissingSchema as exc:
        raise BadInputError(f"No schema in URL: {exc}")
    except InvalidSchema as exc:
        raise BadInputError(f"Invalid schema in URL: {exc}")
    except InvalidURL as exc:
        raise BadInputError(f"Invalid URL: {exc}")
    except InvalidHeader as exc:
        raise BadInputError(f"Invalid headers provided: {exc}")
    
    except SSLError as exc:
        raise NetworkError(f"TLS/SSL failure: {exc}")
    except ConnectTimeout as exc:
        raise NetworkError(f"Connection timed out (TCP layer): {exc}")
    except ReadTimeout as exc:
        raise NetworkError(f"Server accepted connection but didn't respond: {exc}")
    except ConnectionError as exc:
        raise NetworkError(f"Network error: {exc}")
    except TooManyRedirects as exc:
        raise NetworkError(f"Redirect loop detected: {exc}")

    except HTTPError as exc:
        handle_http_error(exc)
    
def str_to_bool(value: str) -> bool:
    if value.lower() in {"true", "1", "yes"}:
        return True
    elif value.lower() in {"false", "0", "no"}:
        return False
    else:
        raise BadInputError(f"Invalid boolean: {value}")



def get_movie_watchlist(
    account_id: str,
    token: str,
    language: str, 
    page: int, 
    sort_asc: bool
) -> None:
    url = f"https://api.themoviedb.org/3/account/me/watchlist/movies?language={language}&page={page}&sort_by="
    url = url + "created_at.asc" if sort_asc else url + "created_at.desc"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    response = make_request(url, headers=headers)

    watchlist = json.loads(response.text)
    if len(watchlist["results"]) == 0:
        print("You have no movies in your watchlist.")
        return
    
    print("[Success]: Your movie watchlist contains the following:")
    for movie in watchlist["results"]:
        print(f"Movie Id: {movie["id"]}\nMovie Title: {movie["title"]}\n")



def get_tv_watchlist(
    account_id: str,
    token: str,
    language: str = "en-US", 
    page: int = 1, 
    sort_asc: bool = True   
) -> None:
    url = f"https://api.themoviedb.org/3/account/{account_id}/watchlist/tv?language={language}&page={page}&sort_by="
    url = url + "created_at.asc" if sort_asc else url + "created_at.desc"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    response = make_request(url, headers=headers)

    watchlist = json.loads(response.text)
    if len(watchlist["results"]) == 0:
        print("You have no tv shows in your watchlist.")
        return
    
    print("[Success]: Your tv watchlist contains the following:")
    for show in watchlist["results"]:
        print(f"Show Id: {show["id"]}\nShow Title: {show["name"]}\n")



def get_movie_favorite(
    account_id: str,
    token: str,
    language: str = "en-US", 
    page: int = 1, 
    sort_asc: bool = True
) -> None:
    url = f"https://api.themoviedb.org/3/account/{account_id}/favorite/movies?language={language}&page={page}&sort_by="
    url = url + "created_at.asc" if sort_asc else url + "created_at.desc"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    response = make_request(url, headers=headers)

    watchlist = json.loads(response.text)
    if len(watchlist["results"]) == 0:
        print("You have no favorite movies.")
        return
    
    print("[Success]: Your movie favorites contains the following:")
    for movie in watchlist["results"]:
        print(f"Movie Id: {movie["id"]}\nMovie Title: {movie["title"]}\n")



def get_tv_favorite(
    account_id: str,
    token: str,
    language: str = "en-US", 
    page: int = 1, 
    sort_asc: bool = True
) -> None:
    url = f"https://api.themoviedb.org/3/account/{account_id}/favorite/tv?language={language}&page={page}&sort_by="
    url = url + "created_at.asc" if sort_asc else url + "created_at.desc"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    response = make_request(url, headers=headers)

    watchlist = json.loads(response.text)
    if len(watchlist["results"]) == 0:
        print("You have no favorite tv shows.")
        return

    print("[Success]: Your tv favorites contains the following:")
    for show in watchlist["results"]:
        print(f"Show Id: {show["id"]}\nShow Title: {show["name"]}\n")


@dataclass
class Config:
    account_id: str
    token: str


# def read_config(filename: str) -> Config:
#     try:
#         with open(filename, "rb") as file:
#             data = tomllib.load(file)
#     except tomllib.TOMLDecodeError as exc:
#         raise BadInputError(f"Invalid TOML file: {exc}")
    
#     try:
#         return Config(
#             account_id=data["Account"]["account_id"],
#             token=data["Account"]["token"]
#         )
#     except KeyError as exc:
#         raise BadInputError(f"Missing config key: {exc}")


def add_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--account_id", type=str, required=True, help="Add account id")
    parser.add_argument("--token", type=str, required=True, help="Add read access api token")
    parser.add_argument("--language", type=str, default="en-US", help="Filter by language code")
    parser.add_argument("--page", type=int, default=1, help="Page number")
    parser.add_argument("--sort_asc", type=str_to_bool, default=True, help="Sort order")



def main():

    parser = argparse.ArgumentParser()

    subparsers = parser.add_subparsers(dest="command", required=True)


    movie_parser = subparsers.add_parser("movies", help="Commands related to movies")

    movie_subparsers = movie_parser.add_subparsers(dest="subcommand", required=True)

    movie_watchlist_parser = movie_subparsers.add_parser("watchlist",help="List movies in watchlist")
    add_arguments(movie_watchlist_parser)
    movie_watchlist_parser.set_defaults(func=get_movie_watchlist)

    movie_favorites_parser = movie_subparsers.add_parser("favorites", help="List favorite movies")
    add_arguments(movie_favorites_parser)
    movie_favorites_parser.set_defaults(func=get_movie_favorite)



    tv_parser = subparsers.add_parser("tv", help="Commands related to tv shows")

    tv_subparsers = tv_parser.add_subparsers(dest="subcommand", required=True)

    tv_watchlist_parser = tv_subparsers.add_parser("watchlist",help="List tv shows in watchlist")
    add_arguments(tv_watchlist_parser)
    tv_watchlist_parser.set_defaults(func=get_tv_watchlist)

    tv_favorites_parser = tv_subparsers.add_parser("favorites", help="List favorite tv shows")
    add_arguments(tv_favorites_parser)
    tv_favorites_parser.set_defaults(func=get_tv_favorite)

    try:
        args = parser.parse_args()
        args.func(
            account_id=args.account_id,
            token=args.token,
            language=args.language,
            page=args.page,
            sort_asc=args.sort_asc
        )
    except BadInputError as exc:
        print(f"[Bad Input Error]: {exc}")
    except NetworkError as exc:
        print(f"[Network Error]: {exc}")
    except APIError as exc:
        print(f"[API Error]: [{exc.status_code}] {exc}")

    sys.exit(0)

    
















main()






