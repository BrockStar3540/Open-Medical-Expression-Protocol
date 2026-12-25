"""One request and one response per line, without logging request contents."""

import argparse, json, sys
from . import about, translate, verify, _hold, express, render, check_expression


def unique(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise ValueError("duplicate key")
    return d


def main():
    p = argparse.ArgumentParser(prog="omep-dictionary")
    p.add_argument(
        "operation",
        nargs="?",
        default="translate",
        choices=[
            "express",
            "render",
            "compare",
            "translate",
            "verify",
            "about",
            "serve",
        ],
    )
    p.add_argument("--language", default="en")
    args = p.parse_args()
    if args.operation == "serve":
        from .server import serve

        return serve()
    if args.operation == "about":
        print(json.dumps(about(args.language), ensure_ascii=False))
        return
    for row in sys.stdin:
        try:
            if len(row) > (
                1048576 if args.operation in {"render", "compare"} else 65536
            ):
                raise ValueError()
            request = json.loads(row, object_pairs_hook=unique)
            if args.operation == "express":
                r = express(request)
            elif args.operation == "render":
                r = render(request, args.language)
            elif args.operation == "compare":
                r = check_expression(**request)
            elif args.operation == "translate":
                r = translate(request)
            elif isinstance(request, dict) and set(request) == {"request", "proposed"}:
                r = verify(**request)
            else:
                r = _hold("invalid_request")
        except (ValueError, TypeError, RecursionError):
            r = _hold("invalid_request")
        print(json.dumps(r, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
