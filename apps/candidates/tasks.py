import logging

from celery import shared_task
from django.db import transaction

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    name="apps.candidates.process_resume",
    max_retries=3,
    default_retry_delay=60,
)
def process_resume(self, resume_id):
    """Process an uploaded resume."""

    from .models import Resume

    try:
        with transaction.atomic():
            resume = Resume.objects.select_for_update().get(
                pk=resume_id
            )

            if resume.status == Resume.Status.PROCESSED:
                return {
                    "success": True,
                    "message": "Resume already processed.",
                    "resume_id": resume_id,
                }

            resume.status = Resume.Status.PROCESSING
            resume.processing_error = ""

            resume.save(
                update_fields=["status", "processing_error"]
            )

        # Validate that the uploaded file still exists.
        resume.refresh_from_db()

        if not resume.file:
            raise ValueError("Resume file is missing.")

        if not resume.file.storage.exists(resume.file.name):
            raise FileNotFoundError("Resume file was not found.")

        # Extraction can be implemented using PyMuPDF or
        # python-docx in a separate processing service.
        resume.status = Resume.Status.PROCESSED
        resume.processing_error = ""

        resume.save(
            update_fields=["status", "processing_error"]
        )

        logger.info("Resume %s processed successfully.", resume_id)

        return {
            "success": True,
            "resume_id": resume_id,
        }

    except Resume.DoesNotExist:
        logger.warning("Resume %s does not exist.", resume_id)

        return {
            "success": False,
            "message": "Resume not found.",
            "resume_id": resume_id,
        }

    except Exception as exc:
        logger.exception("Resume processing failed: %s", resume_id)

        try:
            Resume.objects.filter(pk=resume_id).update(
                status=Resume.Status.FAILED,
                processing_error=str(exc)[:2000],
            )
        except Exception:
            logger.exception("Could not update resume failure status.")

        raise self.retry(exc=exc)


@shared_task(
    name="apps.candidates.cleanup_old_candidates"
)
def cleanup_old_candidates(days=365):
    """Find candidates that have not been updated recently."""

    from datetime import timedelta

    from django.utils import timezone

    from .models import Candidate

    cutoff = timezone.now() - timedelta(days=days)

    candidates = Candidate.objects.filter(
        updated_at__lt=cutoff
    )

    return {
        "inactive_candidates": candidates.count(),
    }