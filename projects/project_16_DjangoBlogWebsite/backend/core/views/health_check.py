from django.http import JsonResponse
from django.views import View
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_GET
from django.views.decorators.csrf import csrf_exempt

@method_decorator(csrf_exempt, name='dispatch')
@method_decorator(require_GET, name='dispatch')
class HealthCheckView(View):
    """
    Health check endpoint to verify the service is running and accessible.
    Returns a simple JSON response with status information.
    """

    def get(self, request, *args, **kwargs):
        """
        Handle GET requests to the health check endpoint.
        """
        response_data = {
            'status': 'healthy',
            'service': 'fallback_project_backend',
            'timestamp': str(timezone.now()),
            'version': '1.0.0'
        }
        return JsonResponse(response_data, status=200)

def run_tests():
    """
    Unit tests for the health check view.
    """
    import unittest
    from django.test import Client
    from django.utils import timezone

    class HealthCheckViewTestCase(unittest.TestCase):
        def setUp(self):
            self.client = Client()

        def test_health_check_endpoint(self):
            response = self.client.get('/health/')
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertEqual(data['status'], 'healthy')
            self.assertEqual(data['service'], 'fallback_project_backend')
            self.assertIn('timestamp', data)
            self.assertIn('version', data)

        def test_health_check_method_validation(self):
            response = self.client.post('/health/')
            self.assertEqual(response.status_code, 405)

    return unittest.TestLoader().loadTestsFromTestCase(HealthCheckViewTestCase)

if __name__ == '__main__':
    import sys
    from django.utils import timezone
    sys.exit(unittest.main())