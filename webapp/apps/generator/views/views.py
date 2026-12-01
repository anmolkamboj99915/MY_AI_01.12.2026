from .v1.generate_view import generate as generate_handler
from .v1.status_view import job_status as job_status_handler


def generate(request):
    return generate_handler(request)


def job_status(request, job_id):
    return job_status_handler(request, job_id)