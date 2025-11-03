from rest_framework.response import Response
from rest_framework import status

class ResponseMixin:
    def success_response(self, message=None, data=None, code=status.HTTP_200_OK):
        """Standard success response"""
        return Response({
            "status": True,
            "message": message or "Success",
            "data": data or {}
        }, status=code)

    def error_response(self, message=None, errors=None, code=status.HTTP_400_BAD_REQUEST):
        """Standard error response"""
        return Response({
            "status": False,
            "message": message or "Something went wrong",
            "errors": errors or {}
        }, status=code)
