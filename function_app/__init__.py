import azure.functions as func

from .app import handler


def main(req: func.HttpRequest) -> func.HttpResponse:
    return handler.handle(req)
