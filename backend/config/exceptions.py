from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    """Consistent error envelope: {"error": {"status", "message", "details"}}"""
    response = exception_handler(exc, context)
    if response is None:
        return None
    data = response.data
    details = None
    if isinstance(data, dict) and "detail" in data:
        message = str(data["detail"])
    elif response.status_code == 400:
        message = "Validation failed."
        details = data
    else:
        message = "Request failed."
    response.data = {"error": {"status": response.status_code, "message": message, "details": details}}
    return response
